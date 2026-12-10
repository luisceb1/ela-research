"""Offline paired FASTQ selection and full/reduced alignment mask adapter.

This component does not acquire data, align reads, admit a scientific dataset,
or manage the resources needed for a real-data execution.
"""
import argparse
from contextlib import ExitStack, closing
from fractions import Fraction
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import sqlite3
import sys
import tempfile

SCHEMA = "ela-depth-pair-mask-v1"
DOMAIN = b"ELA-depth-mask-v1\0"


def sha256(path):
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def pair_key(header, mate):
    """Accept bare, /1-/2 and CASAVA mate labels without changing pair identity."""
    fields = header.rstrip(b"\r\n").split()
    if not fields or not fields[0].startswith(b"@"):
        raise ValueError("Invalid FASTQ identifier")
    key = fields[0][1:]
    if key.endswith((b"/1", b"/2")):
        if key[-1:] != str(mate).encode("ascii"):
            raise ValueError("Wrong FASTQ mate suffix")
        key = key[:-2]
    if len(fields) > 1 and re.match(rb"^[12]:", fields[1]):
        if fields[1][:1] != str(mate).encode("ascii"):
            raise ValueError("Wrong CASAVA mate label")
    if not key or any(c < 33 or c > 126 for c in key):
        raise ValueError("Pair identifier must be nonempty printable ASCII")
    return key.decode("ascii")


def selected(key, seed, fraction):
    fraction = Fraction(fraction)
    if not 0 <= fraction <= 1:
        raise ValueError("Retention fraction outside [0,1]")
    if type(seed) is not int or seed < 0:
        raise ValueError("Seed must be a nonnegative integer")
    payload = DOMAIN + str(seed).encode("ascii") + b"\0" + key.encode("ascii")
    value = int.from_bytes(hashlib.sha256(payload).digest(), "big")
    return value * fraction.denominator < fraction.numerator * (1 << 256)


class DigestReader(io.RawIOBase):
    """Hash the original bytes as the buffered decoder consumes the whole file."""
    def __init__(self, source):
        self.source = source
        self.digest = hashlib.sha256()
        self.bytes_read = 0

    def readable(self):
        return True

    def readinto(self, buffer):
        count = self.source.readinto(buffer)
        if count:
            self.digest.update(memoryview(buffer)[:count])
            self.bytes_read += count
        return count


def reader(stack, path):
    raw = stack.enter_context(Path(path).open("rb"))
    tracked = DigestReader(raw)
    buffered = stack.enter_context(io.BufferedReader(tracked))
    if buffered.peek(2)[:2] == b"\x1f\x8b":
        decoded = stack.enter_context(gzip.GzipFile(fileobj=buffered, mode="rb"))
    else:
        decoded = buffered
    return decoded, tracked


def record(handle, mate):
    header = handle.readline()
    if not header:
        return None
    sequence, plus, quality = (handle.readline() for _ in range(3))
    if not sequence or not plus or not quality:
        raise ValueError("Truncated four-line FASTQ record")
    if not plus.startswith(b"+"):
        raise ValueError("Invalid FASTQ plus line")
    key = pair_key(header, mate)
    # A repeated identifier on the plus line must be the same complete header.
    if plus.rstrip(b"\r\n")[1:] not in (b"", header.rstrip(b"\r\n")[1:]):
        raise ValueError("FASTQ plus identifier differs from header")
    seq, qual = sequence.rstrip(b"\r\n"), quality.rstrip(b"\r\n")
    if not seq or len(seq) != len(qual):
        raise ValueError("FASTQ sequence/quality length mismatch")
    if any(c not in b"ACGTNacgtn" for c in seq):
        raise ValueError("Unsupported FASTQ sequence alphabet")
    if any(c < 33 or c > 126 for c in qual):
        raise ValueError("Invalid Phred+33 quality bytes")
    return key, header + sequence + plus + quality


def validate_inputs(manifest):
    if manifest.get("schema") != "ela-depth-inputs-v1":
        raise ValueError("Unexpected input-manifest schema")
    if not isinstance(manifest.get("library"), str) or not manifest["library"]:
        raise ValueError("Missing library identifier")
    paths = []
    for label in ("read1", "read2"):
        item = manifest[label]
        path = Path(item["path"]).resolve(strict=True)
        if not path.is_file():
            raise ValueError("FASTQ input must be a regular file")
        if type(item["bytes"]) is not int or item["bytes"] <= 0:
            raise ValueError("Invalid complete-file size")
        if not re.fullmatch(r"[0-9a-f]{64}", item["sha256"]):
            raise ValueError("Invalid complete-file SHA-256")
        if path.stat().st_size != item["bytes"]:
            raise ValueError("Input byte count differs from manifest")
        paths.append(path)
    if paths[0].samefile(paths[1]):
        raise ValueError("Two distinct FASTQ mate files required")
    return paths


def build_mask(manifest_path, output, seed, fraction):
    """Create a new bundle or remove only that new directory on any failure."""
    manifest_path = Path(manifest_path).resolve(strict=True)
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    paths = validate_inputs(manifest)
    fraction = Fraction(fraction)
    selected("validation", seed, fraction)
    output = Path(output)
    output.mkdir(exist_ok=False)
    total = retained = 0
    name_digest = hashlib.sha256()
    try:
        with ExitStack() as stack:
            handles = [reader(stack, path) for path in paths]
            connection = sqlite3.connect(output / "mask.sqlite")
            stack.callback(connection.close)
            connection.execute("CREATE TABLE pairs (name TEXT PRIMARY KEY, kept INTEGER NOT NULL CHECK(kept IN (0,1)))")
            writers = []
            for mate in (1, 2):
                raw_out = stack.enter_context((output / f"selected_{mate}.fastq.gz").open("xb"))
                writers.append(stack.enter_context(gzip.GzipFile(filename="", mode="wb", fileobj=raw_out, mtime=0)))
            while True:
                left, right = record(handles[0][0], 1), record(handles[1][0], 2)
                if left is None and right is None:
                    break
                if left is None or right is None or left[0] != right[0]:
                    raise ValueError("FASTQ mates are desynchronized")
                key = left[0]
                keep = selected(key, seed, fraction)
                try:
                    connection.execute("INSERT INTO pairs VALUES (?,?)", (key, int(keep)))
                except sqlite3.IntegrityError as exc:
                    raise ValueError("Duplicate normalized pair identifier") from exc
                total += 1
                if keep:
                    retained += 1
                    name_digest.update(key.encode("ascii") + b"\n")
                    writers[0].write(left[1])
                    writers[1].write(right[1])
            if not total:
                raise ValueError("Empty paired FASTQ input")
            for label, (_, tracked) in zip(("read1", "read2"), handles):
                expected = manifest[label]
                if tracked.bytes_read != expected["bytes"] or tracked.digest.hexdigest() != expected["sha256"]:
                    raise ValueError("Complete input SHA-256/size mismatch")
            connection.commit()
        receipt = {
            "schema": SCHEMA,
            "library": manifest["library"],
            "input_manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
            "inputs": manifest,
            "fraction": str(fraction), "seed": seed,
            "input_pairs": total, "selected_pairs": retained,
            "selected_name_stream_sha256": name_digest.hexdigest(),
            "selector_sha256": sha256(__file__),
            "files": {name: {"bytes": (output / name).stat().st_size, "sha256": sha256(output / name)}
                      for name in ("mask.sqlite", "selected_1.fastq.gz", "selected_2.fastq.gz")},
            "status": "technical_selection_only_not_scientific_admission",
        }
        (output / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
        return receipt
    except BaseException:
        shutil.rmtree(output)
        raise


def verify_bundle(bundle):
    bundle = Path(bundle).resolve(strict=True)
    data = json.loads((bundle / "receipt.json").read_text())
    if data["schema"] != SCHEMA or data["selector_sha256"] != sha256(__file__):
        raise ValueError("Mask schema or selector code changed")
    if set(data["files"]) != {"mask.sqlite", "selected_1.fastq.gz", "selected_2.fastq.gz"}:
        raise ValueError("Unexpected mask-bundle files")
    for name, info in data["files"].items():
        path = bundle / name
        if path.stat().st_size != info["bytes"] or sha256(path) != info["sha256"]:
            raise ValueError("Mask bundle file size/SHA-256 mismatch")
    return data


def masked_records(records, database, stats, require_selected=False):
    """Filter whole contiguous query groups; reject unknown or recurring names.

    Missing raw names are allowed because trimming and --no-unal can remove pairs.
    A disk-backed seen-name index bounds RAM independently of the library size.
    """
    database = Path(database).resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="ela-mask-seen-") as temporary:
        with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as mask:
            with closing(sqlite3.connect(Path(temporary) / "seen.sqlite")) as seen:
                seen.execute("CREATE TABLE names (name TEXT PRIMARY KEY)")
                name = None
                group = []

                def consume():
                    if not name or any(ord(c) < 33 or ord(c) > 126 for c in name) or name.endswith(("/1", "/2")):
                        raise ValueError("Alignment QNAME must equal normalized pair identity")
                    try:
                        seen.execute("INSERT INTO names VALUES (?)", (name,))
                    except sqlite3.IntegrityError as exc:
                        raise ValueError("Noncontiguous repeated alignment group") from exc
                    row = mask.execute("SELECT kept FROM pairs WHERE name=?", (name,)).fetchone()
                    if row is None:
                        raise ValueError("Alignment name absent from raw-pair mask")
                    if require_selected and not row[0]:
                        raise ValueError("Reduced alignment contains an unselected pair")
                    stats["input_groups"] = stats.get("input_groups", 0) + 1
                    if row[0]:
                        stats["selected_groups"] = stats.get("selected_groups", 0) + 1
                        return group
                    return []

                for item in records:
                    if group and item.query_name != name:
                        yield from consume()
                        group = []
                    name = item.query_name
                    group.append(item)
                    if len(group) > 8:
                        raise ValueError("Unexpected query group >8 records; stop")
                if group:
                    yield from consume()


def count_alignment(alignment, bundle, kind, expected_counter_sha256):
    """Use the unmodified repository counter; dependencies are loaded only here."""
    root = Path(__file__).resolve().parents[1]
    counter_path = root / "infrastructure/hetzner/emtab15433_counter.py"
    if sha256(counter_path) != expected_counter_sha256:
        raise ValueError("Counter SHA-256 differs from execution manifest")
    if kind not in {"full", "reduced"}:
        raise ValueError("Alignment kind must be full or reduced")
    receipt = verify_bundle(bundle)
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    import pysam
    from infrastructure.hetzner.emtab15433_counter import count_records
    targets = {gene: json.loads((root / path).read_text())["junctions"] for gene, path in {
        "UNC13A": "research/references/unc13a_targets_sealed.json",
        "STMN2": "research/references/stmn2_targets_sealed.json",
    }.items()}
    target_hashes = {gene: sha256(root / "research/references" / f"{gene.lower()}_targets_sealed.json") for gene in targets}
    helper_hashes = {path: sha256(root / path) for path in (
        "scripts/run_gse252892_local.py", "scripts/stmn2_paired_control_counts.py")}
    alignment = Path(alignment).resolve(strict=True)
    before = sha256(alignment)
    stats = {"input_groups": 0, "selected_groups": 0}
    mode = "rb" if alignment.suffix.lower() == ".bam" else "r"
    with pysam.AlignmentFile(str(alignment), mode) as source:
        for chromosome, length in (("chr8", 145138636), ("chr19", 58617616)):
            if chromosome not in source.references or source.get_reference_length(chromosome) != length:
                raise ValueError("Alignment header does not match required hg38 chromosomes")
        iterator = masked_records(source.fetch(until_eof=True), Path(bundle) / "mask.sqlite", stats, kind == "reduced")
        try:
            result = count_records(iterator, targets)
        finally:
            iterator.close()
    if sha256(alignment) != before:
        raise ValueError("Alignment changed while counting")
    return {"schema": "ela-depth-masked-count-v1", "library": receipt["library"],
            "alignment_kind": kind, "alignment_sha256": before,
            "mask_receipt_sha256": sha256(Path(bundle) / "receipt.json"),
            "counter_sha256": expected_counter_sha256, "target_sha256": target_hashes,
            "counter_helper_sha256": helper_hashes, "selector_sha256": sha256(__file__),
            "pysam_version": pysam.__version__, "mask_qc": stats, "result": result,
            "interpretation": "Technical count; no biological inference or admission"}


def compare_counts(full, reduced):
    """Compare only counts with the same pair selection, targets and counter code."""
    for data, kind in ((full, "full"), (reduced, "reduced")):
        if data.get("schema") != "ela-depth-masked-count-v1" or data.get("alignment_kind") != kind:
            raise ValueError("Expected full and reduced masked-count records")
    shared = ("library", "mask_receipt_sha256", "counter_sha256", "target_sha256",
              "counter_helper_sha256", "selector_sha256", "pysam_version")
    for key in shared:
        if not full.get(key) or full[key] != reduced.get(key):
            raise ValueError("Incompatible comparison provenance: " + key)
    events = {"STMN2": ("canonical", "cryptic"),
              "UNC13A": ("canonical", "cryptic_left", "cryptic_right")}
    rows = []
    for data in (full, reduced):
        counts = data["result"]["counts"]
        if set(counts) != set(events):
            raise ValueError("Unexpected gene set")
        qc = data["result"]["qc"]
        if type(qc["eligible_groups"]) is not int or qc["eligible_groups"] < 0:
            raise ValueError("Invalid eligible-group count")
        for gene, labels in events.items():
            if set(counts[gene]) != set(labels):
                raise ValueError("Unexpected event set")
            for value in counts[gene].values():
                if type(value) is not int or not 0 <= value <= qc["eligible_groups"]:
                    raise ValueError("Invalid event support")
    for gene, labels in events.items():
        for event in labels:
            left = full["result"]["counts"][gene][event]
            right = reduced["result"]["counts"][gene][event]
            rows.append({"gene": gene, "event": event,
                         "masked_full": left, "reduced_pipeline": right,
                         "reduced_minus_masked_full": right - left,
                         "masked_full_at_least_20": left >= 20,
                         "reduced_at_least_20": right >= 20,
                         "threshold_discordant": (left >= 20) != (right >= 20)})
    equal = all(row["reduced_minus_masked_full"] == 0 for row in rows)
    return {"schema": "ela-depth-comparison-v1", "library": full["library"],
            "mask_receipt_sha256": full["mask_receipt_sha256"], "events": rows,
            "status": "exact_event_agreement" if equal else "event_discrepancy_requires_review",
            "interpretation": "Technical comparison only; canonical thresholds are coverage diagnostics, not cryptic detections"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sample = sub.add_parser("sample")
    sample.add_argument("--inputs", type=Path, required=True)
    sample.add_argument("--output", type=Path, required=True)
    sample.add_argument("--seed", type=int, choices=range(101, 106), required=True)
    # The pilot has only one reduced fraction; boundary fractions are test fixtures.
    count = sub.add_parser("count")
    count.add_argument("--alignment", type=Path, required=True)
    count.add_argument("--bundle", type=Path, required=True)
    count.add_argument("--kind", choices=("full", "reduced"), required=True)
    count.add_argument("--counter-sha256", required=True)
    count.add_argument("--output", type=Path, required=True)
    compare = sub.add_parser("compare")
    compare.add_argument("--full", type=Path, required=True)
    compare.add_argument("--reduced", type=Path, required=True)
    compare.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "sample":
        result = build_mask(args.inputs, args.output, args.seed, Fraction(1, 2))
        print(json.dumps({k: result[k] for k in ("status", "input_pairs", "selected_pairs")}))
    else:
        # Reserve a new output before expensive work; never replace an old result.
        output = args.output.open("x")
        try:
            with output:
                if args.command == "count":
                    result = count_alignment(args.alignment, args.bundle, args.kind, args.counter_sha256)
                else:
                    result = compare_counts(json.loads(args.full.read_text()), json.loads(args.reduced.read_text()))
                    result["input_sha256"] = {"full": sha256(args.full), "reduced": sha256(args.reduced)}
                output.write(json.dumps(result, indent=2) + "\n")
        except BaseException:
            args.output.unlink()
            raise
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
