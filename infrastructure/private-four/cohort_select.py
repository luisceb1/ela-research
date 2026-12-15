"""Deterministic cohort-manifest builder for the powered expansion (owner-run, offline).

The owner compiles a private inventory of the chosen NYGC lumbar-cord libraries (public
NCBI SRA metadata) as a CSV with the columns

    run_accession,read_count,size,md5,read_length,role

where `role` is one of anchor_pos, anchor_neg, cohort (exactly one of each anchor). Any
extra columns the owner keeps for their own notes (disease, sample id, ...) are ignored.
Run:

    python3 cohort_select.py inventory.csv

It prints the canonical manifest and its SHA-256 and nothing else about the libraries to
disk. The owner pastes the manifest into the PRIVATE_MANIFEST secret and records the
SHA-256 as profiles.COHORT_SRA_MANIFEST_SHA256 (the pin reveals nothing and is safe to
commit). No accession ever enters the repository through this script, and it launches
nothing. The printed manifest is validated with the same contract the controller enforces
at launch (profiles.prepare_cohort_sra), so an out-of-bounds count, a missing anchor, a
malformed field or a non-canonical row ordering is caught here first.
"""

import csv
import hashlib
import os
import sys
import tempfile
from pathlib import Path

import profiles


def canonical_from_inventory(path):
    with open(path, newline="") as stream:
        rows = list(csv.DictReader(stream))
    missing = [k for k in profiles.COHORT_SRA_FIELDS
               if any(k not in r or r[k] in (None, "") for r in rows)]
    if missing:
        raise ValueError("Inventory is missing required columns/values: " + ",".join(missing))
    trimmed = [{k: str(r[k]).strip() for k in profiles.COHORT_SRA_FIELDS} for r in rows]
    return profiles.cohort_canonical(trimmed)


def review(canonical):
    """Run the launch-time contract on `canonical` in a throwaway directory."""
    pin = hashlib.sha256(canonical.encode()).hexdigest()
    cwd = Path.cwd()
    with tempfile.TemporaryDirectory() as tmp:
        try:
            os.chdir(tmp)
            rows = profiles.prepare_cohort_sra(canonical, pin)
        finally:
            os.chdir(cwd)
    return pin, rows


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        raise SystemExit("usage: python3 cohort_select.py inventory.csv")
    canonical = canonical_from_inventory(argv[0])
    pin, rows = review(canonical)
    roles = [r["role"] for r in rows]
    sys.stderr.write(
        f"OK: {len(rows)} libraries "
        f"({roles.count('anchor_pos')} positive anchor, "
        f"{roles.count('anchor_neg')} negative anchor, "
        f"{roles.count('cohort')} cohort).\n"
        "Paste the manifest below into the PRIVATE_MANIFEST secret and record the pin as\n"
        "profiles.COHORT_SRA_MANIFEST_SHA256.\n\n"
    )
    print("# SHA-256 (pin):", pin)
    print(canonical)


if __name__ == "__main__":
    main()
