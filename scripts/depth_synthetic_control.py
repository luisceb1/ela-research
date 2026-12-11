"""Build artificial positive splice fixtures and run the real depth-pilot tools.

Chromosome labels and lengths exercise the fixed counter; sequence is artificial,
mostly N, and is not hg38 or experimental evidence.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import depth_pair_mask as pairs
from scripts import depth_pipeline as pipeline

LENGTHS = {"chr8": 145138636, "chr19": 58617616}


def create(directory, fastp, hisat2, builder):
    directory = Path(directory).resolve()
    directory.mkdir(exist_ok=False)
    events = []
    for gene in ("STMN2", "UNC13A"):
        target = json.loads((ROOT / "research/references" / f"{gene.lower()}_targets_sealed.json").read_text())
        for label, (start, end) in target["junctions"].items():
            events.append((gene, label, target["chromosome"], start, end, target["strand"]))
    bases = {chromosome: {} for chromosome in LENGTHS}
    for _, _, chromosome, start, end, _ in events:
        for lower, upper in ((start - 200, start + 2), (end - 2, end + 300)):
            for position in range(lower, upper):
                value = hashlib.sha256(f"ela-artificial-v1:{chromosome}:{position}".encode()).digest()[0]
                bases[chromosome][position] = b"ACGT"[value % 4]
    for _, _, chromosome, start, end, strand in events:
        donor, acceptor = (b"GT", b"AG") if strand == "+" else (b"CT", b"AC")
        for position, base in zip((start, start + 1, end - 2, end - 1), donor + acceptor):
            bases[chromosome][position] = base
    fasta = directory / "artificial.fa"
    with fasta.open("wb") as handle:
        for chromosome, length in LENGTHS.items():
            handle.write(f">{chromosome} artificial_sequence_not_hg38\n".encode())
            for lower in range(0, length, 1_000_000):
                chunk = bytearray(b"N" * min(1_000_000, length - lower))
                for position, base in bases[chromosome].items():
                    if lower <= position < lower + len(chunk):
                        chunk[position - lower] = base
                handle.write(chunk + b"\n")
    raw = [bytearray(), bytearray()]
    complement = bytes.maketrans(b"ACGT", b"TGCA")
    for event_id, (_, _, chromosome, start, end, _) in enumerate(events):
        for copy in range(60):
            anchor = 45 + copy % 10
            fragment = bytes(bases[chromosome][p] for p in range(start - anchor, start)) + bytes(bases[chromosome][p] for p in range(end, end + 120))
            sequence = (fragment[:100], fragment[-100:].translate(complement)[::-1])
            for mate in (1, 2):
                raw[mate - 1].extend(f"@fixture_{event_id}_{copy}/{mate}\n".encode() + sequence[mate - 1] + b"\n+\n" + b"I" * 100 + b"\n")
    manifest = {"schema": "ela-depth-inputs-v1", "library": "synthetic_only"}
    for mate in (1, 2):
        path = directory / f"fixture_{mate}.fastq.gz"
        path.write_bytes(gzip.compress(raw[mate - 1], mtime=0))
        manifest[f"read{mate}"] = pipeline.binding(path)
    inputs = directory / "inputs.json"
    pipeline.save(inputs, manifest)
    limits = {"cpus": 2, "wall_seconds": 180, "rss_bytes": 2 * pipeline.GIB,
              "address_space_bytes": 4 * pipeline.GIB, "output_bytes": pipeline.GIB,
              "reserve_bytes": 256 * 1024 ** 2}
    prefix = directory / "artificial"
    build = [str(Path(builder).resolve()), "-p", "2", str(fasta), str(prefix)]
    built = pipeline.supervise(build, directory, limits)
    if built["status"] != "completed":
        raise ValueError("Artificial index construction failed; see supervision and worker.log")
    expected = {"counts": {gene: {event: 60 for g, event, *_ in events if g == gene} for gene in ("STMN2", "UNC13A")},
                "qc": {"sam_records": 600, "alignment_groups": 300, "eligible_groups": 300,
                       "marked_duplicate_records": 0, "rejected_groups": 0}}
    request = {"schema": "ela-depth-request-v1", "mode": "synthetic", "inputs": str(inputs),
               "fastp": str(Path(fastp).resolve()), "hisat2": str(Path(hisat2).resolve()),
               "index_prefix": str(prefix), "index_files": [pipeline.binding(str(prefix) + f".{i}.ht2") for i in range(1, 9)],
               "expected_baseline": expected, "limits": limits,
               "run_root": str(directory.parent / (directory.name + "-execution"))}
    request_path = directory / "request.json"
    pipeline.save(request_path, request)
    pipeline.save(directory / "fixture-provenance.json", {
        "scope": "Artificial software-control data, not experimental or human reference sequence",
        "generator_sha256": pairs.sha256(__file__), "fasta": pipeline.binding(fasta),
        "builder": pipeline.binding(builder), "builder_native": pipeline.binding(Path(builder).parent / "hisat2-build-s"),
        "build_command": build, "expected_baseline": expected})
    return request_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--fastp", type=Path, required=True)
    parser.add_argument("--hisat2", type=Path, required=True)
    parser.add_argument("--builder", type=Path, required=True)
    args = parser.parse_args()
    request = create(args.directory, args.fastp, args.hisat2, args.builder)
    plan = args.directory / "plan.json"
    prepared = pipeline.prepare(request, plan)
    result = pipeline.execute(plan, prepared["plan_sha256"])
    print(json.dumps({"scope": "synthetic software control", "request": str(request), "supervision": result}))
    return int(result["status"] != "completed")


if __name__ == "__main__":
    raise SystemExit(main())
