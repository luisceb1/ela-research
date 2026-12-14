"""Fixed input contracts for the two historical pilot designs."""

import csv
import hashlib
import json
import re
from enum import Enum
from pathlib import Path


class Profile(Enum):
    FOUR = ("four", 4, 14400)
    EXPANSION = ("expand", 20, 14100)

    def __init__(self, command, libraries, seconds):
        self.command = command
        self.libraries = libraries
        self.seconds = seconds

    def rows(self):
        with open("pilot.csv", newline="") as stream:
            rows = list(csv.DictReader(stream))
        runs = [row["run_accession"] for row in rows]
        if len(rows) != self.libraries or len(set(runs)) != self.libraries:
            raise ValueError("Unexpected library count or duplicate run")
        for run, row in zip(runs, rows):
            if not re.fullmatch(r"SRR[0-9]{8}", run) or int(row["read_count"]) <= 0:
                raise ValueError("Invalid run or pair count")
            if self is Profile.EXPANSION:
                if (
                    not re.fullmatch("[a-f0-9]{32}", row["md5"])
                    or not 0 < int(row["size"]) < 6000000000
                ):
                    raise ValueError("Invalid archive metadata")
            elif len(row["fastq_ftp"].split(";")) != 2:
                raise ValueError("Expected paired ENA files")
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
