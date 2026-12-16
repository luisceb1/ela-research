"""Cross-script contracts and synthetic baseline from commit 867c8fe."""

import sys
import unittest
from pathlib import Path
from dataclasses import FrozenInstanceError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import stmn2_composition_gate as composition
import stmn2_rin_sensitivity as rin
import stmn2_within_region as region
from stmn2_paired_design import DESIGN


def synthetic_rows():
    return [
        dict(
            neuronal=((i * 7) % 11) / 10,
            ratio=((i * i + 3 * i) % 23) / 30,
            rin=6 + ((i * 3) % 17) / 10,
            total=25 + (i * 19) % 47,
            prep="Automated KAPA Total" if i % 3 else "Manual KAPA Total",
        )
        for i in range(45)
    ]


class PairedDesignTests(unittest.TestCase):
    def test_locked_design(self):
        for module in (composition, rin, region):
            self.assertIs(module.DESIGN, DESIGN)
        self.assertIs(rin.qc_pass, region.qc_pass)
        self.assertEqual(
            (DESIGN.baseline_pairs, DESIGN.minimum_support, DESIGN.rin_thresholds),
            (45, 20, (6, 7)),
        )
        with self.assertRaises(FrozenInstanceError):
            DESIGN.minimum_support = 10

    def test_frozen_synthetic_summary(self):
        result = region.summary(synthetic_rows())
        self.assertEqual(result["partial_status"], "ok")
        self.assertAlmostEqual(result["spearman"], -0.07098059615015166, delta=1e-10)
        self.assertAlmostEqual(
            result["partial_rank_correlation"], -0.01137892101757931, delta=1e-10
        )
        loo = result["leave_one_out"]
        self.assertEqual(
            (loo["valid_estimates"], loo["failed_estimates"], loo["same_sign_as_full"]),
            (45, 0, 35),
        )
        self.assertAlmostEqual(loo["min"], -0.0673793534437025, delta=1e-10)
        self.assertAlmostEqual(loo["max"], 0.04024538085440234, delta=1e-10)
