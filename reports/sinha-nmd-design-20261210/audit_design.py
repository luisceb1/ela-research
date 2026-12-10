"""Audit the four Sinha factorial designs using the deposited sample metadata."""

import argparse
import csv
import gzip
import hashlib
import io
from fractions import Fraction
from pathlib import Path


METADATA_SHA256 = "9ecfe4771b2941ab384fa832108768767a3d22e8a792e83fb38d2c117eaf7952"
REGIMENS = (("CX", "TX"), ("CXU", "TXU"), ("CXS", "TXS"), ("CUS", "TUS"))


def matrix_rank(matrix):
    rows = [list(map(Fraction, row)) for row in matrix]
    rank = 0
    for column in range(len(rows[0])):
        pivot = next((i for i in range(rank, len(rows)) if rows[i][column]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        for i in range(rank + 1, len(rows)):
            multiplier = rows[i][column] / rows[rank][column]
            rows[i] = [value - multiplier * base for value, base in zip(rows[i], rows[rank])]
        rank += 1
    return rank


def audit(compressed_metadata):
    if hashlib.sha256(compressed_metadata).hexdigest() != METADATA_SHA256:
        raise ValueError("Sample metadata SHA-256 differs from the audited source")
    metadata = gzip.decompress(compressed_metadata).decode("utf-8-sig")
    samples = list(csv.DictReader(io.StringIO(metadata)))
    if len(samples) != 22 or len({row["sample"] for row in samples}) != 22:
        raise ValueError("Expected 22 distinct sample labels")

    # The guide controls share batch2 with TDPKD but lack a matched NMD-only arm there.
    guide_controls = [row for row in samples if row["Treatment"] == "SgC"]
    if len(guide_controls) != 2 or any(
        (row["tdp"], row["NMDi"], row["seqDate"]) != ("WT", "WT", "batch2")
        for row in guide_controls
    ):
        raise ValueError("Unexpected batch2 guide controls")
    if any((row["tdp"], row["NMDi"], row["seqDate"]) == ("WT", "KD", "batch2") for row in samples):
        raise ValueError("Unexpected NMD-only arm in batch2")

    print("NMD-only\tCombined\tLibraries by arm (00, 01, 10, 11)\tRank\tRank with SgC")
    for nmd_only, combined in REGIMENS:
        matrix = []
        counts = []
        for treatment, expected in (
            ("CON", (0, 0, 0)),
            (nmd_only, (0, 1, 0)),
            ("TDPKD", (1, 0, 1)),
            (combined, (1, 1, 1)),
        ):
            arm = [row for row in samples if row["Treatment"] == treatment]
            counts.append(len(arm))
            for row in arm:
                tdp = {"WT": 0, "KD": 1}[row["tdp"]]
                nmd = {"WT": 0, "KD": 1}[row["NMDi"]]
                batch = {"batch1": 0, "batch2": 1}[row["seqDate"]]
                if (tdp, nmd, batch) != expected:
                    raise ValueError(f"Unexpected design for {row['sample']}")
                matrix.append((1, tdp, nmd, tdp * nmd, batch, batch * nmd))

        columns = list(zip(*matrix))
        rank = matrix_rank(matrix)
        if counts != [2, 2, 2, 2] or rank != 4:
            raise ValueError(f"Unexpected arm counts or design rank for {combined}")
        if columns[1] != columns[4] or columns[3] != columns[5]:
            raise ValueError(f"Expected batch aliases are absent for {combined}")
        augmented = matrix + [(1, 0, 0, 0, 1, 0)] * len(guide_controls)
        augmented_columns = list(zip(*augmented))
        augmented_rank = matrix_rank(augmented)
        if augmented_rank != 5 or augmented_columns[3] != augmented_columns[5]:
            raise ValueError(f"Unexpected design with SgC added for {combined}")
        print(f"{nmd_only}\t{combined}\t2,2,2,2\t{rank}/6\t{augmented_rank}/6")

    print("Guide controls: 2 in batch2; NMD-only libraries in batch2: 0")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path, help="Deposited GSE307054_meta.csv.gz")
    args = parser.parse_args()
    audit(args.metadata.read_bytes())
