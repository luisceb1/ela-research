"""Manifest contract for the paired cervical/lumbar batch (private, owner-staged).

A manifest line is `run pairs size md5 id region`. The canonical manifest (lines
sorted by donor then region, joined by newlines) is pinned by SHA-256 in
profiles.PAIRED_MANIFEST_SHA256, so the private accession list never enters the
repository while any change to it is detected.
"""

import csv
import hashlib
import re
from pathlib import Path

REGIONS = ("cervical", "lumbar")
FIELDS = ["run_accession", "read_count", "size", "md5", "id", "region"]


def canonical_from_rows(rows):
    ordered = sorted(rows, key=lambda r: (r["id"], r["region"]))
    return "\n".join(
        " ".join(str(r[k]) for k in ("run", "pairs", "size", "md5", "id", "region"))
        for r in ordered
    )


def canonical_from_inventory(path, batch):
    """Build the canonical manifest for one batch from the private inventory CSV."""
    with open(path, newline="") as stream:
        rows = [r for r in csv.DictReader(stream) if r["batch"] == str(batch)]
    if any(r["seen"] != "False" for r in rows):
        raise ValueError("Batch contains already processed libraries")
    return canonical_from_rows(rows)


def digest(canonical):
    return hashlib.sha256(canonical.encode()).hexdigest()


def parse(canonical, libraries=20):
    lines = [" ".join(x.split()) for x in canonical.strip().splitlines()]
    rows = []
    for line in lines:
        parts = line.split(" ")
        if len(parts) != 6:
            raise ValueError("Manifest line must have six fields")
        run, pairs, size, md5, donor, region = parts
        if (
            not re.fullmatch(r"SRR[0-9]{8}", run)
            or not re.fullmatch(r"[0-9]+", pairs)
            or not re.fullmatch(r"[0-9]+", size)
            or not re.fullmatch("[a-f0-9]{32}", md5)
            or not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", donor)
            or region not in REGIONS
            or not 0 < int(pairs)
            or not 0 < int(size) < 6000000000
        ):
            raise ValueError("Invalid manifest field")
        rows.append(
            dict(zip(FIELDS, (run, pairs, size, md5, donor, region)))
        )
    if len(rows) != libraries or len({r["run_accession"] for r in rows}) != libraries:
        raise ValueError("Unexpected library count or duplicate run")
    by_donor = {}
    for r in rows:
        by_donor.setdefault(r["id"], []).append(r["region"])
    if len(by_donor) != libraries // 2 or any(
        sorted(v) != list(REGIONS) for v in by_donor.values()
    ):
        raise ValueError("Each donor needs exactly one cervical and one lumbar library")
    if canonical != canonical_from_rows(
        [dict(run=r["run_accession"], pairs=r["read_count"], size=r["size"],
              md5=r["md5"], id=r["id"], region=r["region"]) for r in rows]
    ):
        raise ValueError("Manifest is not in canonical order")
    return rows


def prepare(canonical, expected_sha256, workdir=".", check_disk=True):
    """Validate the private manifest against the pinned hash and write pilot.csv."""
    import shutil

    if digest(canonical) != expected_sha256:
        raise ValueError("wrong manifest")
    rows = parse(canonical)
    if check_disk and shutil.disk_usage(workdir).free < sum(int(r["size"]) for r in rows) + 5000000000:
        raise RuntimeError("disk")
    with open(Path(workdir) / "pilot.csv", "w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return rows


if __name__ == "__main__":
    import sys

    text = canonical_from_inventory(sys.argv[1], sys.argv[2])
    parse(text)
    print(digest(text), file=sys.stderr)
    print(text)
