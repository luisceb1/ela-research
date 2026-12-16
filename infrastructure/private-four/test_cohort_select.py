"""Offline tests for the cohort-manifest builder. No network, no real accessions."""

import hashlib
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import cohort_select
import profiles


def inventory(path, n_cohort=4, extra_col=False):
    header = list(profiles.COHORT_SRA_FIELDS)
    if extra_col:
        header.append("note")
    lines = [",".join(header)]
    md5 = "a" * 32
    rows = [
        ("SRR12167460", 1, 6763193107, md5, 125, "anchor_pos"),
        ("SRR12165782", 1, 6710531366, md5, 125, "anchor_neg"),
    ]
    for i in range(n_cohort):
        rows.append((f"SRR{14000000 + i}", 1, 5_000_000_000, md5, 125, "cohort"))
    for r in rows:
        cells = [str(c) for c in r]
        if extra_col:
            cells.append("owner note")
        lines.append(",".join(cells))
    Path(path).write_text("\n".join(lines) + "\n")


class CohortSelect(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.csv = str(Path(self.dir) / "inventory.csv")

    def test_builds_canonical_and_pin(self):
        inventory(self.csv, extra_col=True)  # extra columns are ignored
        canonical = cohort_select.canonical_from_inventory(self.csv)
        pin, rows = cohort_select.review(canonical)
        self.assertEqual(len(rows), 6)
        self.assertEqual([r["role"] for r in rows[:2]], ["anchor_pos", "anchor_neg"])
        self.assertEqual(pin, hashlib.sha256(canonical.encode()).hexdigest())
        # the manifest reproduces exactly: feeding it back to the contract is a no-op
        self.assertEqual(cohort_select.review(canonical)[0], pin)

    def test_main_prints_manifest_and_pin(self):
        inventory(self.csv)
        buf = io.StringIO()
        with redirect_stdout(buf):
            cohort_select.main([self.csv])
        out = buf.getvalue()
        self.assertIn("# SHA-256 (pin):", out)
        self.assertIn("SRR12167460 1 6763193107", out)
        self.assertNotIn("owner note", out)

    def test_rejects_missing_anchor(self):
        inventory(self.csv)
        text = Path(self.csv).read_text().replace(" anchor_neg", " cohort").replace(
            ",anchor_neg", ",cohort")
        Path(self.csv).write_text(text)
        canonical = cohort_select.canonical_from_inventory(self.csv)
        with self.assertRaises(ValueError):
            cohort_select.review(canonical)

    def test_rejects_missing_column(self):
        Path(self.csv).write_text("run_accession,read_count,size,md5,read_length\n"
                                  "SRR12167460,1,1,%s,125\n" % ("a" * 32))
        with self.assertRaises(ValueError):
            cohort_select.canonical_from_inventory(self.csv)

    def test_launch_contract_matches_builder(self):
        inventory(self.csv)
        canonical = cohort_select.canonical_from_inventory(self.csv)
        pin = hashlib.sha256(canonical.encode()).hexdigest()
        # what the builder blesses is exactly what the controller would accept at launch
        import os
        cwd = os.getcwd()
        try:
            os.chdir(self.dir)
            rows = profiles.prepare_cohort_sra(canonical, pin)
        finally:
            os.chdir(cwd)
        self.assertEqual(len(rows), 6)


if __name__ == "__main__":
    unittest.main()
