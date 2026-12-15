import gzip
import hashlib
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path


def run(*a, timeout=3600):
    subprocess.run(list(map(str, a)), check=True, timeout=timeout)


def digest(path, alg="sha256"):
    h = hashlib.new(alg)
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(2**20), b""):
            h.update(b)
    return h.hexdigest()


def stage(name):
    """Print a stage marker; the controller republishes only these whitelisted lines."""
    print("STAGE", name, flush=True)


# Frozen hg38 target junctions, in STAR SJ.out.tab intron coordinates (column 2 is the
# first intronic base, column 3 the last). STMN2 cryptic polyadenylation junction and
# the full-length canonical junction; UNC13A cryptic-exon flanking junctions lifted from
# the hg19 cryptic exon chr19:17753223-17753350 (Brown et al., Acta Neuropathol 2023,
# doi:10.1007/s00401-023-02655-0). These coordinates are pinned and version-controlled in
# research/plans/three-pilot-expansion/junctions.json (see FREEZE_junctions.md); the copy
# here keeps the worker self-contained on the host. Validated against run 49572433497:
# STMN2 cryptic uniq 79/0/0, UNC13A canonical uniq 13/23/9, UNC13A cryptic uniq 0/0/0.
TARGET_JUNCTIONS = {
    "STMN2": {
        "cryptic": ("chr8", 79611215, 79616821),
        "canonical": ("chr8", 79611215, 79636801),
    },
    "UNC13A": {
        "cryptic_up": ("chr19", 17641557, 17642413),
        "cryptic_down": ("chr19", 17642542, 17642844),
        "canonical": ("chr19", 17641557, 17642844),
    },
}


def count_targets(sj_path="align.SJ.out.tab", targets=TARGET_JUNCTIONS):
    """Count the frozen target junctions in a STAR SJ.out.tab (uncompressed).

    Matches on (chrom, intron start, intron end) exactly. Returns, per gene, each named
    junction's uniquely- and multi-mapped read counts plus STAR's strand/motif/annotation
    flags, and a `cryptic_uniq` convenience field: the cryptic junction's uniquely-mapped
    count for STMN2, and for UNC13A the smaller of the two cryptic-exon flank counts (an
    inclusion event needs both the upstream and downstream splice to be observed).
    """
    want = {}
    for gene, junctions in targets.items():
        for name, key in junctions.items():
            want[key] = (gene, name)
    hits = {}
    with open(sj_path) as handle:
        for line in handle:
            field = line.rstrip("\n").split("\t")
            if len(field) < 9:
                continue
            try:
                key = (field[0], int(field[1]), int(field[2]))
            except ValueError:
                continue
            tag = want.get(key)
            if tag is not None:
                hits[tag] = {
                    "strand": int(field[3]),
                    "motif": int(field[4]),
                    "annotated": int(field[5]),
                    "uniq": int(field[6]),
                    "multi": int(field[7]),
                    "overhang": int(field[8]),
                }
    out = {}
    for gene, junctions in targets.items():
        counts = {}
        for name in junctions:
            counts[name] = hits.get(
                (gene, name),
                {"strand": None, "motif": None, "annotated": None,
                 "uniq": 0, "multi": 0, "overhang": 0},
            )
        if "cryptic" in counts:
            counts["cryptic_uniq"] = counts["cryptic"]["uniq"]
        elif "cryptic_up" in counts and "cryptic_down" in counts:
            counts["cryptic_uniq"] = min(
                counts["cryptic_up"]["uniq"], counts["cryptic_down"]["uniq"]
            )
        out[gene] = counts
    return out


def sources_for(url):
    sources = [url]
    if url.startswith("https://ftp.sra.ebi.ac.uk/vol1/fastq/"):
        sources.append(url.replace("https://", "ftp://", 1))
    return sources


CANARY_BYTES = 2**20


def canary(url, size, rounds=3):
    """Probe one ENA file with a 1 MiB range request on every source; no file is kept.

    The host and the network path are the ones the real transfer will use. A source
    passes if it returns exactly 1 MiB and, over HTTPS, a Content-Range whose total
    equals the manifest size (right file, ranges honoured so resume can work).
    Returns the scheme that worked; raises if no source works in any round.
    """
    part, head = Path("canary.part"), Path("canary.hdr")
    try:
        for rnd in range(rounds):
            for source in sources_for(url):
                scheme = source.split(":")[0]
                part.unlink(missing_ok=True)
                head.unlink(missing_ok=True)
                try:
                    run("curl", "-fsS", "--proto", "=https,ftp", "--connect-timeout", "20",
                        "--max-time", "90", "-r", f"0-{CANARY_BYTES - 1}", "-D", head,
                        source, "-o", part, timeout=100)
                    if part.stat().st_size != CANARY_BYTES:
                        raise ValueError("short range")
                    if scheme == "https":
                        text = head.read_text("iso-8859-1") if head.is_file() else ""
                        found = re.search(r"(?im)^content-range: bytes 0-(\d+)/(\d+)\s*$", text)
                        if not found or int(found.group(1)) != CANARY_BYTES - 1 or (
                            size and int(found.group(2)) != int(size)
                        ):
                            raise ValueError("range or size mismatch")
                    print("CANARY", scheme, "range", CANARY_BYTES, flush=True)
                    return scheme
                except (subprocess.SubprocessError, ValueError, OSError) as exc:
                    print("Canary rejected", scheme, type(exc).__name__, flush=True)
            if rnd < rounds - 1:
                time.sleep(10 * (rnd + 1))
        raise RuntimeError("Canary failed")
    finally:
        part.unlink(missing_ok=True)
        head.unlink(missing_ok=True)


# curl exit codes after which a partial file cannot be continued: 22 is an HTTP error
# (for example 416 on a complete file) and 33 means the server ignored the range.
RESTART_CODES = (22, 33)


# Large ENA files are fetched in fixed-size ranges. A dropped connection then costs at
# most one chunk, whatever the server does with long transfers (curl exit 18 twice on
# 4.7 GB mates in the first two pilot runs).
CHUNK_BYTES = 2**26
CHUNK_MIN_FILE = 4 * CHUNK_BYTES
CHUNK_ATTEMPTS = 8
FILE_BUDGET_S = 3000


def chunk_ranges(size, chunk=None):
    chunk = chunk or CHUNK_BYTES
    return [(a, min(a + chunk, size) - 1) for a in range(0, size, chunk)]


def download_chunked(url, p, md, size, alg="md5"):
    """Fetch url in CHUNK_BYTES ranges appended to p.partial, then verify size and digest.

    Progress is kept only in whole chunks: a chunk is downloaded to its own file, its
    length is checked, and only then appended. A resumed run truncates the partial file
    back to a chunk boundary. Each chunk is tried on both sources (HTTPS then FTP)
    up to CHUNK_ATTEMPTS times; the whole file has a time budget.
    """
    size = int(size)
    tmp, piece = Path(p + ".partial"), Path(p + ".chunk")
    ranges = chunk_ranges(size)
    sources = sources_for(url)
    have = (tmp.stat().st_size // CHUNK_BYTES) * CHUNK_BYTES if tmp.is_file() else 0
    if have > size:
        have = 0
    with open(tmp, "ab") as f:
        f.truncate(have)
    begin, src = time.monotonic(), 0
    print("Chunked", p, "chunks", len(ranges), "resume at", have // CHUNK_BYTES, flush=True)
    try:
        for i in range(have // CHUNK_BYTES, len(ranges)):
            a, b = ranges[i]
            for attempt in range(CHUNK_ATTEMPTS):
                if time.monotonic() - begin > FILE_BUDGET_S:
                    raise RuntimeError("download budget")
                piece.unlink(missing_ok=True)
                try:
                    # --max-filesize only on HTTPS: over FTP curl compares it with the
                    # size of the whole file, not the range, and fails with 63.
                    cap = ("--max-filesize", b - a + 1) if sources[src].startswith("https:") else ()
                    run("curl", "-fsSL", "--proto", "=https,ftp", "--connect-timeout", "20",
                        "--max-time", "300", "--speed-limit", "10000", "--speed-time", "60",
                        *cap, "-r", f"{a}-{b}", sources[src], "-o", piece,
                        timeout=320)
                    if piece.stat().st_size != b - a + 1:
                        raise ValueError(("chunk bytes", i, piece.stat().st_size, b - a + 1))
                    break
                except (subprocess.SubprocessError, ValueError, OSError) as exc:
                    print("Chunk rejected", i, attempt + 1, sources[src].split(":")[0],
                          type(exc).__name__, getattr(exc, "returncode", ""), flush=True)
                    src = (src + 1) % len(sources)
                    if attempt == CHUNK_ATTEMPTS - 1:
                        raise
                    time.sleep(min(5 * 2**attempt, 60))
            with open(tmp, "ab") as f, open(piece, "rb") as g:
                shutil.copyfileobj(g, f, 2**20)
                f.flush()
                os.fsync(f.fileno())
            if i % 10 == 0 or i == len(ranges) - 1:
                print("Chunk done", i + 1, "of", len(ranges), flush=True)
    finally:
        piece.unlink(missing_ok=True)
    actual = tmp.stat().st_size
    if actual != size:
        raise ValueError(("bytes", actual, size))
    found = digest(tmp, alg)
    if found != md:
        tmp.unlink()
        raise ValueError(("digest", found, md))
    tmp.replace(p)


def download(url, p, md, size=None, alg="md5"):
    """Fetch url to p, keeping partial bytes between attempts and verifying the digest."""
    dest = Path(p)
    tmp = Path(p + ".partial")
    if dest.is_file():
        if digest(dest, alg) == md:
            return
        dest.unlink()
    if size and int(size) >= CHUNK_MIN_FILE and len(sources_for(url)) > 1:
        return download_chunked(url, p, md, size, alg)
    sources = sources_for(url)
    for attempt in range(5):
        source = sources[attempt % len(sources)]
        have = tmp.stat().st_size if tmp.is_file() else 0
        if size and have > int(size):
            tmp.unlink()
            have = 0
        print("Download", p, attempt + 1, source.split(":")[0], "from", have, flush=True)
        try:
            if not (size and have == int(size)):
                run(
                    "curl",
                    "-fsSL",
                    "--proto",
                    "=https,ftp",
                    *(("-C", "-") if have else ()),
                    "--connect-timeout",
                    "20",
                    "--max-time",
                    "1200",
                    "--speed-limit",
                    "10000",
                    "--speed-time",
                    "60",
                    source,
                    "-o",
                    tmp,
                    timeout=1220,
                )
            actual = tmp.stat().st_size
            if size and actual != int(size):
                raise ValueError(("bytes", actual, size))
            found = digest(tmp, alg)
            if found != md:
                raise ValueError(("digest", found, md))
            tmp.replace(dest)
            return
        except (subprocess.SubprocessError, ValueError, OSError) as exc:
            print("Rejected", str(exc), flush=True)
            # Transport failures keep the partial file for the next attempt; a wrong
            # size or digest, or a server that cannot resume, restarts from zero.
            if isinstance(exc, ValueError) or (
                isinstance(exc, subprocess.CalledProcessError)
                and exc.returncode in RESTART_CODES
            ):
                tmp.unlink(missing_ok=True)
            if attempt == 4:
                raise
            time.sleep(5 * 2**attempt)


import sys
from concurrent.futures import ThreadPoolExecutor

from profiles import Profile


def prepare_archive(row, remote=False):
    import sra_stage

    k = row["run_accession"]
    if remote and not Path(k + ".sra").is_file():
        sra_stage.acquire(row)  # size and MD5 are checked against the pinned manifest
    deadline = time.monotonic() + 13800
    while not Path(k + ".sra").is_file():
        if time.monotonic() >= deadline:
            raise TimeoutError("Archive transfer")
        time.sleep(5)
    if sra_stage.md5(k + ".sra") != row["md5"]:
        raise ValueError("SRA transfer verification failed")
    return sra_stage.convert(row, True, k + "_")


def mate_specs(r):
    """Validated (file name, url, size, md5) for both mates of an ENA library."""
    k = r["run_accession"]
    for i, name in enumerate(("mate1.gz", "mate2.gz")):
        url, size, md = [
            r[x].split(";")[i] for x in ("fastq_ftp", "fastq_bytes", "fastq_md5")
        ]
        if not (
            url.startswith("ftp.sra.ebi.ac.uk/vol1/fastq/")
            and url.endswith(k + "_" + str(i + 1) + ".fastq.gz")
        ):
            raise ValueError("Unexpected ENA path")
        yield name, "https://" + url, size, md


def prepare_pair(r):
    files = []
    for name, url, size, md in mate_specs(r):
        download(url, name, md, size)
        files.append(name)
    return files


def main(profile):
    if shutil.disk_usage(".").free <= 120 * 10**9:
        raise RuntimeError("Insufficient disk space")
    rows = profile.rows()
    if profile.remote:
        import sra_stage

        # Probe S3 and fetch the first archive before the index build, so a transfer
        # failure costs minutes of lease rather than the whole index time.
        stage("canary")
        sra_stage.canary(rows[0])
        stage("prefetch")
        sra_stage.acquire(rows[0])
    with ThreadPoolExecutor(max_workers=1) as pool:
        first = (
            pool.submit(prepare_archive, rows[0], profile.remote)
            if profile.staged
            else None
        )
        align(rows, pool, first, profile.remote)


def align(rows, pool, first, remote=False):
    prefetch_s = {}
    if first is None:
        # Probe the real network path in a minute before any large transfer.
        stage("canary")
        for _, url, size, _ in mate_specs(rows[0]):
            canary(url, size)
        stage("prefetch")
        # Fetch and verify the first library before the 25-minute index build, so a
        # transfer failure costs minutes of lease rather than the whole index time.
        begin = time.monotonic()
        prepare_pair(rows[0])
        prefetch_s[rows[0]["run_accession"]] = time.monotonic() - begin
    start = time.monotonic()
    index_start = time.monotonic()
    download(
        "https://raw.githubusercontent.com/alexdobin/STAR/2.7.11b/bin/Linux_x86_64_static/STAR",
        "STAR",
        "36e94b899a56b0ea5de5d65e722f55bc552b6713bd2d1e83a5c2abbd06c9881a",
        alg="sha256",
    )
    os.chmod("STAR", 0o700)
    download(
        "https://hgdownload.soe.ucsc.edu/goldenPath/hg38/bigZips/hg38.fa.gz",
        "hg38.fa.gz",
        "1c9dcaddfa41027f17cd8f7a82c7293b",
    )
    run("gzip", "-d", "hg38.fa.gz")
    Path("index").mkdir()
    stage("index")
    print("Indexing", flush=True)
    run(
        "./STAR",
        "--runMode",
        "genomeGenerate",
        "--runThreadN",
        14,
        "--genomeDir",
        "index",
        "--genomeFastaFiles",
        "hg38.fa",
        "--limitGenomeGenerateRAM",
        56000000000,
        timeout=7200,
    )
    print("Index ready", round(time.monotonic() - start), flush=True)
    for i, r in enumerate(rows):
        k = r["run_accession"]
        begin = time.monotonic()

        if first is None:
            files = prepare_pair(r)
            options = ["--readFilesCommand", "zcat"]
            extra = {}
        else:
            files = [k + "_mate1.fq", k + "_mate2.fq"]
            options = []
            extra = {"conversion": first.result()}
            if i + 1 < len(rows):
                first = pool.submit(prepare_archive, rows[i + 1], remote)
        ready = time.monotonic()
        stage(f"align {i + 1}/{len(rows)}")
        print("Aligning", flush=True)
        run(
            "./STAR",
            "--runThreadN",
            14,
            "--genomeDir",
            "index",
            "--readFilesIn",
            *files,
            *options,
            "--outSAMtype",
            "None",
            "--outSJfilterReads",
            "All",
            "--outFileNamePrefix",
            "align.",
        )
        info = Path("align.Log.final.out").read_text()
        n = int(
            next(
                s.split("|")[1]
                for s in info.splitlines()
                if "Number of input reads" in s
            )
        )
        if n != int(float(r["read_count"])):
            raise ValueError("input count mismatch")
        data = count_targets("align.SJ.out.tab")
        tmp = Path(k + ".part")
        tmp.mkdir()
        with (
            open("align.SJ.out.tab", "rb") as src,
            gzip.open(tmp / "SJ.out.tab.gz", "wb") as dst,
        ):
            shutil.copyfileobj(src, dst)
        (tmp / "Log.final.out").write_text(info)
        (tmp / "summary.json").write_text(
            json.dumps(
                dict(
                    run=k,
                    pairs=n,
                    **extra,
                    download_s=None if extra else ready - begin,
                    **({"wait_s": ready - begin} if extra else {}),
                    **({"prefetch_s": prefetch_s[k]} if k in prefetch_s else {}),
                    alignment_s=time.monotonic() - ready,
                    index_s=begin - index_start if r == rows[0] else None,
                    targets=data,
                    sha256=digest(tmp / "SJ.out.tab.gz"),
                ),
                indent=2,
            )
        )
        tmp.rename(k)
        for p in files:
            os.remove(p)
        print("Verified", flush=True)


def run_profile(profile):
    """Run main(); on failure print one whitelisted FAILURE line, then re-raise."""
    try:
        main(profile)
    except BaseException as exc:
        code = getattr(exc, "returncode", None)
        extra = [f"rc={code}"] if isinstance(code, int) else []
        print("FAILURE", type(exc).__name__, *extra, flush=True)
        raise


if __name__ == "__main__":
    run_profile({p.command: p for p in Profile}[sys.argv[1]])
