"""Screen a fixed, bounded paired FASTQ prefix for exact high-quality junction matches."""

import argparse
import csv
import gzip
import hashlib
import json
import re
import sys
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from pathlib import Path


RUNS = ("SRR33375004", "SRR33374948", "SRR33374959", "SRR33375008")
PAIRS = 1_000_000
MAX_BYTES = 128 * 1024**2
ANCHOR = 20
Q20 = 33 + 20
ROOT = Path(__file__).resolve().parents[2]


class BoundedPrefix:
    def __init__(self, response):
        self.response = response
        self.bytes_read = 0
        self.digest = hashlib.sha256()

    def read(self, length):
        remaining = MAX_BYTES - self.bytes_read
        raw = self.response.read(min(length, remaining))
        self.bytes_read += len(raw)
        self.digest.update(raw)
        return raw


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reverse_complement(sequence):
    return sequence.translate(bytes.maketrans(b"ACGT", b"TGCA"))[::-1]


def targets(stmn2_window):
    sources = (
        ("UNC13A", "chr19", ROOT / "reports/unc13a-reference-strand-20261102/sources/sequence.json"),
        ("STMN2", "chr8", stmn2_window),
    )
    patterns = {}
    provenance = {}
    for gene, chromosome, window in sources:
        ref = json.loads(window.read_text())
        contract = ROOT / "research/references" / f"{gene.lower()}_targets_sealed.json"
        sealed = json.loads(contract.read_text())
        if (ref["genome"], ref["chrom"], sealed["chromosome"]) != ("hg38", chromosome, chromosome):
            raise ValueError(f"Reference identity mismatch for {gene}")
        dna = ref["dna"].upper().encode("ascii")
        if len(dna) != ref["end"] - ref["start"]:
            raise ValueError(f"Incorrect reference length for {gene}")
        for event, (start, end) in sealed["junctions"].items():
            left = start - ref["start"]
            right = end - ref["start"]
            if not (ANCHOR <= left < right <= len(dna) - ANCHOR):
                raise ValueError(f"Target outside window: {gene} {event}")
            motif = dna[left - ANCHOR:left] + dna[right:right + ANCHOR]
            reverse = reverse_complement(motif)
            if set(motif) - set(b"ACGT") or motif in dna or reverse in dna:
                raise ValueError(f"Ambiguous or contiguous reference motif: {gene} {event}")
            patterns[f"{gene}_{event}"] = (motif, reverse)
        provenance[gene] = {"window_sha256": sha256(window), "sealed_targets_sha256": sha256(contract)}
    if len({s for pair in patterns.values() for s in pair}) != 2 * len(patterns):
        raise ValueError("An exact motif matches multiple target definitions")
    return patterns, provenance


def read_record(stream, accession):
    header = stream.readline(2049).rstrip()
    seq = stream.readline(2049).rstrip()
    separator = stream.readline(2049)
    qual = stream.readline(2049).rstrip()
    if not header.startswith(b"@" + accession + b".") or not separator.startswith(b"+") or len(seq) != len(qual) or not seq:
        raise ValueError("Malformed or unexpected FASTQ record in prefix")
    return header.split(maxsplit=1)[0].removesuffix(b"/1").removesuffix(b"/2"), seq, qual


def support(seq, qual, motifs):
    for motif in motifs:
        start = seq.find(motif)
        while start >= 0:
            if min(qual[start:start + len(motif)]) >= Q20:
                return True
            start = seq.find(motif, start + 1)
    return False


def screen(run, urls, patterns):
    counts = Counter(dict.fromkeys(patterns, 0))
    ends = []
    complete = 0
    error = None
    try:
        with ExitStack() as stack:
            streams = []
            for mate, url in enumerate(urls, 1):
                if not re.fullmatch(rf"ftp\.sra\.ebi\.ac\.uk/vol1/fastq/[0-9A-Za-z/]+/{run}_{mate}\.fastq\.gz", url):
                    raise ValueError(f"Invalid ENA URL for {run} mate {mate}")
                request = urllib.request.Request("https://" + url + f"?junction_prefix={MAX_BYTES}", headers={"Range": f"bytes=0-{MAX_BYTES - 1}"})
                response = stack.enter_context(urllib.request.urlopen(request, timeout=30))
                content_range = response.headers.get("Content-Range", "")
                if response.status != 206 or not re.fullmatch(rf"bytes 0-{MAX_BYTES - 1}/[1-9][0-9]*", content_range):
                    raise ValueError(f"Unexpected HTTP {response.status} range for mate {mate}: {content_range}")
                prefix = BoundedPrefix(response)
                ends.append(prefix)
                streams.append(stack.enter_context(gzip.GzipFile(fileobj=prefix)))
            accession = run.encode("ascii")
            for _ in range(PAIRS):
                first, seq1, qual1 = read_record(streams[0], accession)
                second, seq2, qual2 = read_record(streams[1], accession)
                if first != second:
                    raise ValueError("FASTQ pair identifiers diverged")
                for event, motifs in patterns.items():
                    if support(seq1, qual1, motifs) or support(seq2, qual2, motifs):
                        counts[event] += 1
                complete += 1
    except (OSError, EOFError, ValueError) as exc:
        error = f"{type(exc).__name__}: {exc}"
    return {"run": run, "pairs": complete, "complete": complete == PAIRS and error is None,
            "target_counts": dict(counts) if complete == PAIRS and error is None else None,
            "compressed_prefixes_consumed": [{"bytes": p.bytes_read, "sha256": p.digest.hexdigest()} for p in ends],
            "error": error}


def main(args):
    patterns, provenance = targets(args.stmn2_window)
    local_checks = [support(motif, b"I" * len(motif), motifs) and
                    not support(motif, b"!" * len(motif), motifs) and
                    not support(motif[1:], b"I" * (len(motif) - 1), motifs)
                    for motifs in patterns.values() for motif in motifs]
    if not all(local_checks):
        raise ValueError("Exact, short or low-quality synthetic controls failed")
    with (Path(__file__).parent / "fastq_urls.tsv").open(newline="") as handle:
        urls = {run: (first, second) for run, first, second in csv.reader(handle, delimiter="\t")}
    result = {"reference": provenance, "target_string_sha256": {
        event: hashlib.sha256(motifs[0]).hexdigest() for event, motifs in patterns.items()},
        "planned_pairs_per_library": PAIRS, "max_bytes_per_mate": MAX_BYTES, "anchor": ANCHOR,
        "min_qual": Q20 - 33, "synthetic_checks_passed": len(local_checks), "libraries": []}
    if not args.references_only:
        runs = (args.retry_run,) if args.retry_run else RUNS
        with ThreadPoolExecutor(max_workers=len(runs)) as pool:
            requests = {run: pool.submit(screen, run, urls[run], patterns) for run in runs}
            for run in runs:
                info = requests[run].result()
                result["libraries"].append(info)
                print(json.dumps(info), file=sys.stderr, flush=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stmn2_window", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--references-only", action="store_true")
    parser.add_argument("--retry-run", choices=RUNS, help="Repeat only a fixed library that failed transport")
    main(parser.parse_args())
