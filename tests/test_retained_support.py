"""Regression tests for the published aggregate retention calculation."""

import contextlib
import csv
import importlib.util
import io
import itertools
import math
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports/emtab15433-thinning-20261209"
spec = importlib.util.spec_from_file_location("emtab_retention", REPORT / "analyze.py")
analysis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(analysis)
from retained_support import bounds, retained_rows, tail


class RetentionTests(unittest.TestCase):
    def test_exact_enumeration(self):
        for n in range(9):
            counts = [sum(bits) for bits in itertools.product((0, 1), repeat=n)]
            for k in range(1, n + 2):
                expected = sum(count >= k for count in counts) / len(counts)
                self.assertAlmostEqual(tail(n, 0.5, k)[0], expected, places=13)

    def test_extreme_counts(self):
        self.assertEqual(tail(20, 1, 20), (1, -math.inf))
        self.assertEqual(tail(20, 0, 20), (0, 0))
        self.assertLess(tail(1501, 0.5, 20)[1], -300)
        self.assertAlmostEqual(
            tail(4000, 0.0001, 1)[0], -math.expm1(4000 * math.log1p(-0.0001)), places=12
        )

    def test_tiny_tail_survives_intermediate_underflow(self):
        # Exact rational oracle for a case where 0.31**720 rounds to zero.
        numerator = sum(
            math.comb(1000, j) * 31**j * 69 ** (1000 - j) for j in range(720, 1001)
        )
        expected = numerator / 100**1000
        self.assertTrue(math.isclose(tail(1000, 0.31, 720)[0], expected, rel_tol=1e-12))

    def test_bounds_and_invalid_arguments(self):
        self.assertEqual(bounds(0.75, 0.5), (0.25, 0.5))
        for args in [
            (-1, 0.5, 1),
            (True, 0.5, 1),
            (1, float("nan"), 1),
            (1, 1.1, 1),
            (1, 0.5, 0),
        ]:
            with self.assertRaises(ValueError):
                tail(*args)
        with self.assertRaises(ValueError):
            bounds(0.5, 1.1)

    def test_independent_configuration(self):
        fields = dict(canonical=["ref"], left="l", right="r", single="s")
        row = dict(
            label="X", condition="synthetic", eligible_groups=5, l=1, r=3, s=2, ref=5
        )
        (result,) = retained_rows([row], fields, 2, [1.0])
        self.assertEqual((result["p_single"], result["p_both_upper"]), (1, 0))
        with self.assertRaises(ValueError):
            list(retained_rows([dict(row, s=6)], fields, 2, [1.0]))

    def test_config_and_input_integrity(self):
        config = analysis.read_config(analysis.CONFIG)
        raw = (ROOT / config["matrix"]).read_bytes()
        with tempfile.TemporaryDirectory() as tmp:
            changed = Path(tmp) / "changed.json"
            changed.write_bytes(
                analysis.CONFIG.read_bytes().replace(
                    b'"threshold": 20', b'"threshold": 19'
                )
            )
            with self.assertRaisesRegex(ValueError, "configuration"):
                analysis.read_config(changed)
        with self.assertRaisesRegex(ValueError, "matrix"):
            analysis.read_matrix(raw + b"\n", config)
        with self.assertRaisesRegex(ValueError, "Eligible"):
            analysis.read_matrix(raw, dict(config, eligible_groups=1))
        config["conditions"]["control"][0] = "X1"
        with self.assertRaisesRegex(ValueError, "roster"):
            analysis.read_matrix(raw, config)

    def test_all_published_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "probabilities.csv"
            with contextlib.redirect_stdout(io.StringIO()) as log:
                analysis.run(destination)
            self.assertIn("PREDICTION True", log.getvalue())
            expected = list(
                csv.DictReader((REPORT / "probabilities.csv").read_text().splitlines())
            )
            actual = list(csv.DictReader(destination.read_text().splitlines()))
        self.assertEqual(len(expected), 64)
        self.assertEqual(len(actual), 64)
        for before, after in zip(expected, actual):
            self.assertEqual(list(before), list(after))
            for key, value in before.items():
                if key.startswith(("p_", "log10_")):
                    self.assertTrue(
                        math.isclose(
                            float(after[key]), float(value), rel_tol=1e-12, abs_tol=0
                        ),
                        key,
                    )
                else:
                    self.assertEqual(after[key], value)
