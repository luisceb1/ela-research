"""Fixed input contracts for the two historical pilot designs."""

import csv
import hashlib
import json
import re
from enum import Enum
from pathlib import Path


# SHA-256 of the canonical private batch-1 manifest (see paired.py); the manifest
# itself is a private secret and is never committed.
# SHA-256 of the canonical three-library manifest (positive, negative, candidate), built from
# public ENA metadata on 15 December 2026; see the pre-registration plan.
THREE_MANIFEST_SHA256 = "cb75b9e8417758e62c1c8c91f606c56ab58215cb4f73811aa138db52c5da4656"
THREE_MAX_FASTQ_BYTES = 6000000000
PAIRED_MANIFEST_SHA256 = "baf01afcbb395d6918089ddc7e409375f6c027b50c181975ab3a1672d99540f5"


class Profile(Enum):
    FOUR = ("four", 4, 14400)
    THREE = ("three", 3, 14400)
    EXPANSION = ("expand", 20, 14100)
    PAIRED = ("paired", 20, 14100)
    PAIRED_REMOTE = ("paired-remote", 20, 14100)

    def __init__(self, command, libraries, seconds):
        self.command = command
        self.libraries = libraries
        self.seconds = seconds

    @property
    def staged(self):
        """Profiles whose SRA archives are staged by the owner and sent to the host."""
        return self not in (Profile.FOUR, Profile.THREE)

    @property
    def remote(self):
        """The host downloads and checks the SRA archives itself (no staging)."""
        return self is Profile.PAIRED_REMOTE

    @property
    def paired(self):
        return self in (Profile.PAIRED, Profile.PAIRED_REMOTE)

    def rows(self):
        with open("pilot.csv", newline="") as stream:
            rows = list(csv.DictReader(stream))
        runs = [row["run_accession"] for row in rows]
        if len(rows) != self.libraries or len(set(runs)) != self.libraries:
            raise ValueError("Unexpected library count or duplicate run")
        for run, row in zip(runs, rows):
            if not re.fullmatch(r"SRR[0-9]{8}", run) or int(row["read_count"]) <= 0:
                raise ValueError("Invalid run or pair count")
            if self.staged:
                if (
                    not re.fullmatch("[a-f0-9]{32}", row["md5"])
                    or not 0 < int(row["size"]) < 6000000000
                ):
                    raise ValueError("Invalid archive metadata")
            elif len(row["fastq_ftp"].split(";")) != 2:
                raise ValueError("Expected paired ENA files")
        if self.paired:
            import paired

            paired.parse(paired.canonical_from_rows(
                [dict(run=r["run_accession"], pairs=r["read_count"], size=r["size"],
                      md5=r["md5"], id=r["id"], region=r["region"]) for r in rows]
            ), self.libraries)
        return rows


def verify_stage(rows):
    expected = {row["run_accession"]: row["md5"] for row in rows}
    if json.loads(Path("verified.json").read_text()) != expected:
        raise ValueError("Archive ledger differs from manifest")
    for row in rows:
        path = Path(row["run_accession"] + ".sra")
        if not path.is_file() or path.stat().st_size != int(row["size"]):
            raise ValueError("Archive missing or incomplete")
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "md5").hexdigest() != row["md5"]:
                raise ValueError("Archive changed after staging")
    result = json.loads(Path("output/conversion.json").read_text())
    pairs = int(rows[0]["read_count"])
    if (result["run"], result["md5"], result["pairs"], result["bases"]) != (
        rows[0]["run_accession"],
        rows[0]["md5"],
        pairs,
        pairs * 200,
    ):
        raise ValueError("Conversion does not match first archive")
