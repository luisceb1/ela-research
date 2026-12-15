"""Offline tests for worker.count_targets against synthetic SJ.out.tab tables.

No network and no STAR: the input is a hand-written SJ.out.tab whose target rows
reproduce the counts observed on the real pilot run 49572433497 (see
reports/private-three-pilot-run-20261215/), so a regression in the frozen coordinates
or the parser is caught offline.
"""

import json
import tempfile
import unittest
from pathlib import Path

import worker


def sj_file(rows):
    """rows: list of (chrom, start, end, strand, motif, annotated, uniq, multi, overhang)."""
    tmp = Path(tempfile.mkdtemp()) / "align.SJ.out.tab"
    tmp.write_text("".join("\t".join(str(c) for c in r) + "\n" for r in rows))
    return str(tmp)


class CountTargets(unittest.TestCase):
    def test_positive_library(self):
        # CGND-HRA-00027: STMN2 cryptic present, UNC13A canonical only.
        path = sj_file([
            ("chr8", 79611215, 79616821, 1, 1, 0, 79, 3, 61),   # STMN2 cryptic
            ("chr8", 79611215, 79636801, 1, 1, 1, 420, 10, 70),  # STMN2 canonical
            ("chr19", 17641557, 17642844, 2, 2, 1, 13, 1, 55),   # UNC13A canonical
            ("chr1", 1000, 2000, 1, 1, 0, 5, 0, 30),             # decoy, ignored
        ])
        out = worker.count_targets(path)
        self.assertEqual(out["STMN2"]["cryptic"]["uniq"], 79)
        self.assertEqual(out["STMN2"]["cryptic_uniq"], 79)
        self.assertEqual(out["STMN2"]["canonical"]["uniq"], 420)
        self.assertEqual(out["UNC13A"]["canonical"]["uniq"], 13)
        # UNC13A cryptic absent -> both flanks zero -> cryptic_uniq zero.
        self.assertEqual(out["UNC13A"]["cryptic_up"]["uniq"], 0)
        self.assertEqual(out["UNC13A"]["cryptic_down"]["uniq"], 0)
        self.assertEqual(out["UNC13A"]["cryptic_uniq"], 0)

    def test_negative_and_candidate(self):
        # No STMN2 cryptic; UNC13A canonical 23 (control) / 9 (candidate).
        for canon in (23, 9):
            path = sj_file([
                ("chr8", 79611215, 79636801, 1, 1, 1, 300, 5, 70),
                ("chr19", 17641557, 17642844, 2, 2, 1, canon, 0, 55),
            ])
            out = worker.count_targets(path)
            self.assertEqual(out["STMN2"]["cryptic_uniq"], 0)
            self.assertEqual(out["UNC13A"]["canonical"]["uniq"], canon)
            self.assertEqual(out["UNC13A"]["cryptic_uniq"], 0)

    def test_unc13a_cryptic_inclusion_is_min_of_flanks(self):
        path = sj_file([
            ("chr19", 17641557, 17642413, 2, 2, 0, 11, 1, 40),  # cryptic_up
            ("chr19", 17642542, 17642844, 2, 2, 0, 7, 0, 45),   # cryptic_down
            ("chr19", 17641557, 17642844, 2, 2, 1, 30, 2, 55),  # canonical
        ])
        out = worker.count_targets(path)
        self.assertEqual(out["UNC13A"]["cryptic_up"]["uniq"], 11)
        self.assertEqual(out["UNC13A"]["cryptic_down"]["uniq"], 7)
        self.assertEqual(out["UNC13A"]["cryptic_uniq"], 7)

    def test_no_targets_present(self):
        out = worker.count_targets(sj_file([("chr2", 5, 10, 1, 1, 0, 1, 0, 5)]))
        self.assertEqual(out["STMN2"]["cryptic_uniq"], 0)
        self.assertEqual(out["UNC13A"]["cryptic_uniq"], 0)
        self.assertIsNone(out["STMN2"]["cryptic"]["motif"])

    def test_malformed_lines_skipped(self):
        path = sj_file([
            ("chr8", "x", 79616821, 1, 1, 0, 9, 0, 61),          # bad start
            ("chr8", 79611215, 79616821, 1, 1, 0, 79, 3, 61),    # valid STMN2 cryptic
        ])
        out = worker.count_targets(path)
        self.assertEqual(out["STMN2"]["cryptic_uniq"], 79)


class FrozenCoordinates(unittest.TestCase):
    def test_worker_matches_frozen_junctions_json(self):
        """The worker's embedded table must not drift from the version-controlled freeze."""
        path = (Path(__file__).resolve().parents[2]
                / "research/plans/three-pilot-expansion/junctions.json")
        if not path.is_file():
            self.skipTest("junctions.json not present in this checkout")
        frozen = json.loads(path.read_text())["targets"]
        for gene, junctions in worker.TARGET_JUNCTIONS.items():
            for name, (chrom, start, end) in junctions.items():
                ref = frozen[gene][name]
                self.assertEqual((chrom, start, end),
                                 (ref["chrom"], ref["start"], ref["end"]),
                                 f"{gene}/{name} drifted from junctions.json")


if __name__ == "__main__":
    unittest.main()
