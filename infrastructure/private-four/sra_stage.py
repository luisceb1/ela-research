import hashlib
import json
import os
import subprocess
import sys
import time
import traceback
from pathlib import Path


def md5(p):
    with open(p, "rb") as f:
        return hashlib.file_digest(f, "md5").hexdigest()


def archive_url(k):
    return f"https://sra-pub-run-odp.s3.amazonaws.com/sra/{k}/{k}"


def canary(row):
    """Fetch the first MiB of the first archive with a checked Content-Range; keep nothing."""
    import archive

    archive.fetch(archive_url(row["run_accession"]), 0, 2**20 - 1, int(row["size"]))
    print("CANARY sra range", 2**20, flush=True)


def acquire(row):
    import archive

    k = row["run_accession"]
    from profiles import MAX_SRA_BYTES

    url = archive_url(k)
    size = int(row["size"])
    if not 0 < size < MAX_SRA_BYTES:
        raise ValueError("size")
    path = Path(k + ".sra")
    step = 32 * 1024**2
    with path.open("wb") as f:
        for start in range(0, size, step):
            f.write(archive.fetch(url, start, min(start + step, size) - 1, size))
    expected = md5(path)
    if path.stat().st_size != size or expected != row["md5"]:
        raise ValueError("archive integrity")
    return expected


def split(stream, outputs, pairs, length=100):
    n = bases = 0
    read = stream.readline
    while True:
        h = read()
        if not h:
            break
        for i, out in enumerate(outputs):
            if i:
                h = read()
            seq, plus, quality = read(), read(), read()
            if (
                h[:1] != b"@"
                or plus[:1] != b"+"
                or len(seq) != length + 1
                or len(quality) != length + 1
                or not quality.endswith(b"\n")
            ):
                raise ValueError(("invalid FASTQ", n, i))
            ident = h.split(None, 1)[0].removesuffix(b"/1").removesuffix(b"/2")
            if not i:
                first = ident
            elif ident != first:
                raise ValueError(("pair mismatch", n))
            bases += len(seq) - 1
            if out:
                out.write(h + seq + plus + quality)
        n += 1
    if n != pairs or bases != pairs * 2 * length:
        raise ValueError(("counts", n, bases, pairs))
    return n, bases


def convert(row, save=False, prefix=""):
    import contextlib

    k = row["run_accession"]
    start = time.monotonic()
    with contextlib.ExitStack() as stack:
        outputs = [
            stack.enter_context(open(prefix + f"mate{i}.fq", "wb", buffering=1048576))
            if save
            else None
            for i in [1, 2]
        ]
        cmd = [
            "fastq-dump",
            "--split-spot",
            "--skip-technical",
            "--defline-seq",
            "@$ac.$si/$ri",
            "-Z",
            "./" + k + ".sra",
        ]
        with subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=1048576) as p:
            try:
                n, b = split(p.stdout, outputs, int(row["read_count"]),
                             int(row.get("read_length") or 100))
            except BaseException:
                p.kill()
                raise
            if p.wait() != 0:
                raise ValueError("fastq-dump failed")
    return dict(pairs=n, bases=b, seconds=round(time.monotonic() - start, 2))


def main():
    import package

    stage = sys.argv[1:]
    if stage not in (["download"], ["convert"], ["download", "paired"], ["convert", "paired"]):
        raise ValueError("Invalid stage")
    from profiles import PAIRED_MANIFEST_SHA256, Profile

    profile = Profile.PAIRED if stage[1:] == ["paired"] else Profile.EXPANSION
    os.chdir(Path(__file__).resolve().parent)
    os.umask(0o077)
    out = Path("output")
    out.mkdir(exist_ok=True)
    key = package.X25519PublicKey.from_public_bytes(
        bytes.fromhex(os.environ["RECIPIENT"])
    )
    try:
        if stage[0] == "download":
            raw = os.environ.pop("PRIVATE_MANIFEST")
            canonical = "\n".join(
                " ".join(line.split()) for line in raw.strip().splitlines()
            )
            if profile is Profile.PAIRED:
                import paired

                paired.prepare(canonical, PAIRED_MANIFEST_SHA256)
            else:
                if (
                    hashlib.sha256(canonical.encode()).hexdigest()
                    != "7224d0e27766ceed9e0e91b71f733631edf1986f8e9a9abee6aff40b62f0661f"
                ):
                    raise ValueError("wrong manifest")
                import expand

                expand.prepare(canonical)
            rows = profile.rows()
            from concurrent.futures import ThreadPoolExecutor

            with ThreadPoolExecutor(max_workers=4) as pool:
                hashes = dict(
                    zip([r["run_accession"] for r in rows], pool.map(acquire, rows))
                )
            Path("verified.json").write_text(json.dumps(hashes))
        else:
            row = profile.rows()[0]
            if md5(row["run_accession"] + ".sra") != row["md5"]:
                raise ValueError("Archive changed")
            result = convert(row)
            result.update(run=row["run_accession"], md5=row["md5"])
            result["tool"] = subprocess.check_output(
                ["dpkg-query", "-W", "sra-toolkit"], text=True
            )
            (out / "conversion.json").write_text(json.dumps(result))
    except Exception:
        (out / "stage-error.txt").write_text(traceback.format_exc())
        raise
    finally:
        package.save(out, key)
        Path("sealed.bin").replace("checkpoint.bin")


if __name__ == "__main__":
    main()
