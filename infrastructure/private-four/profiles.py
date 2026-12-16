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
# The same three libraries as SRA archives on the NCBI AWS open-data bucket (run, pairs,
# archive bytes, archive MD5, read length), from public NCBI SRA metadata fetched on
# 15 December 2026. Committed in three-sra-manifest.txt; no secret is needed.
THREE_SRA_MANIFEST_SHA256 = "9b4d388daad7437c46fbc0df5a7ce095674924bc817f6f51dd69e8a1f519fe84"
# Two of the three archives are 6.7 GB; earlier profiles used a 6 GB bound.
MAX_SRA_BYTES = 7000000000

# Powered-cohort expansion (AGENTS.md "powered cohort expansion" amendment). The expanded
# NYGC lumbar-cord manifest is a private secret selected by the owner after the amendment
# merges; its accessions never enter the repository. Its SHA-256 pin is set here only once
# the owner freezes the selection (cohort_select.py prints the canonical manifest and its
# hash for the owner to paste); until then it is supplied per launch as the secret
# COHORT_MANIFEST_SHA256 and this constant stays None. Each run re-confirms the recovery
# gate on two anchors (one known STMN2-cryptic-positive library, one non-neurological
# control) carried in every manifest, so a batch effect or index error is caught before
# any cohort library is interpreted.
COHORT_SRA_MANIFEST_SHA256 = None
COHORT_MIN_LIBRARIES = 4   # >= 2 anchors + 2 cohort libraries
COHORT_MAX_LIBRARIES = 12  # bounds the 4-hour lease and the EUR 15 envelope
COHORT_SRA_FIELDS = ["run_accession", "read_count", "size", "md5", "read_length", "role"]
COHORT_ROLES = ("anchor_pos", "anchor_neg", "cohort")


class Profile(Enum):
    FOUR = ("four", 4, 14400)
    THREE = ("three", 3, 14400)
    EXPANSION = ("expand", 20, 14100)
    PAIRED = ("paired", 20, 14100)
    PAIRED_REMOTE = ("paired-remote", 20, 14100)
    THREE_SRA = ("three-sra", 3, 14400)
    # libraries is None: the exact count is fixed by the owner's pinned manifest and only
    # bounded here (COHORT_MIN_LIBRARIES..COHORT_MAX_LIBRARIES).
    COHORT_SRA = ("cohort-sra", None, 14400)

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
        return self in (Profile.PAIRED_REMOTE, Profile.THREE_SRA, Profile.COHORT_SRA)

    @property
    def paired(self):
        return self in (Profile.PAIRED, Profile.PAIRED_REMOTE)

    def rows(self):
        with open("pilot.csv", newline="") as stream:
            rows = list(csv.DictReader(stream))
        runs = [row["run_accession"] for row in rows]
        if self.libraries is None:
            if not COHORT_MIN_LIBRARIES <= len(rows) <= COHORT_MAX_LIBRARIES:
                raise ValueError("Cohort library count out of bounds")
        elif len(rows) != self.libraries:
            raise ValueError("Unexpected library count")
        if len(set(runs)) != len(rows):
            raise ValueError("Duplicate run")
        for run, row in zip(runs, rows):
            if not re.fullmatch(r"SRR[0-9]{8}", run) or int(row["read_count"]) <= 0:
                raise ValueError("Invalid run or pair count")
            if self.staged:
                if (
                    not re.fullmatch("[a-f0-9]{32}", row["md5"])
                    or not 0 < int(row["size"]) < MAX_SRA_BYTES
                    or not 50 <= int(row.get("read_length") or 100) <= 300
                ):
                    raise ValueError("Invalid archive metadata")
            elif len(row["fastq_ftp"].split(";")) != 2:
                raise ValueError("Expected paired ENA files")
        if self is Profile.COHORT_SRA:
            roles = [row.get("role") for row in rows]
            if any(r not in COHORT_ROLES for r in roles):
                raise ValueError("Invalid cohort role")
            if roles.count("anchor_pos") != 1 or roles.count("anchor_neg") != 1:
                raise ValueError("Cohort needs exactly one positive and one negative anchor")
        if self.paired:
            import paired

            paired.parse(paired.canonical_from_rows(
                [dict(run=r["run_accession"], pairs=r["read_count"], size=r["size"],
                      md5=r["md5"], id=r["id"], region=r["region"]) for r in rows]
            ), self.libraries)
        return rows


THREE_SRA_FIELDS = ["run_accession", "read_count", "size", "md5", "read_length"]


def prepare_three_sra(path="three-sra-manifest.txt", pin=None):
    """Check the committed SRA manifest against its pin and write pilot.csv."""
    text = "\n".join(" ".join(x.split()) for x in Path(path).read_text().strip().splitlines())
    if hashlib.sha256(text.encode()).hexdigest() != (pin or THREE_SRA_MANIFEST_SHA256):
        raise ValueError("SRA manifest differs from the pinned manifest")
    rows = []
    for line in text.splitlines():
        if not re.fullmatch(r"SRR[0-9]{8} [0-9]{1,9} [0-9]{1,10} [a-f0-9]{32} [0-9]{2,3}", line):
            raise ValueError("SRA manifest format")
        rows.append(dict(zip(THREE_SRA_FIELDS, line.split())))
    with open("pilot.csv", "w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=THREE_SRA_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return Profile.THREE_SRA.rows()


def cohort_canonical(rows):
    """Deterministic manifest order: positive anchor, negative anchor, then cohort rows
    by run accession. A dict of the six fields per row; the pinned SHA-256 is taken over
    this text, so the owner's selection reproduces exactly from cohort_select.py."""
    order = {"anchor_pos": 0, "anchor_neg": 1, "cohort": 2}
    ordered = sorted(rows, key=lambda r: (order[r["role"]], r["run_accession"]))
    return "\n".join(" ".join(str(r[k]) for k in COHORT_SRA_FIELDS) for r in ordered)


def prepare_cohort_sra(manifest, pin):
    """Validate the private cohort manifest against its pin and write pilot.csv.

    `manifest` is the canonical text (owner-staged secret PRIVATE_MANIFEST); `pin` is its
    SHA-256 (COHORT_SRA_MANIFEST_SHA256 once frozen, else the per-launch secret). No
    accession is ever committed; this only reconstructs pilot.csv on the controller.
    """
    text = "\n".join(" ".join(x.split()) for x in manifest.strip().splitlines())
    if not re.fullmatch("[a-f0-9]{64}", pin or ""):
        raise ValueError("Cohort manifest pin missing or malformed")
    if hashlib.sha256(text.encode()).hexdigest() != pin:
        raise ValueError("Cohort manifest differs from the pinned manifest")
    rows = []
    for line in text.splitlines():
        parts = line.split(" ")
        if len(parts) != len(COHORT_SRA_FIELDS):
            raise ValueError("Cohort manifest format")
        run, pairs, size, md5, length, role = parts
        if (
            not re.fullmatch(r"SRR[0-9]{8}", run)
            or not re.fullmatch(r"[0-9]{1,9}", pairs)
            or not re.fullmatch(r"[0-9]{1,10}", size)
            or not re.fullmatch("[a-f0-9]{32}", md5)
            or not re.fullmatch(r"[0-9]{2,3}", length)
            or role not in COHORT_ROLES
        ):
            raise ValueError("Invalid cohort manifest field")
        rows.append(dict(zip(COHORT_SRA_FIELDS, parts)))
    if text != cohort_canonical(rows):
        raise ValueError("Cohort manifest is not in canonical order")
    with open("pilot.csv", "w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=COHORT_SRA_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return Profile.COHORT_SRA.rows()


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
