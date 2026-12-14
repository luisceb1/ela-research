import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import paired_region_contrast as pc
import paired_region_power as pw


def inventory(n_donors=10):
    rows = []
    for i in range(n_donors):
        for r in pc.REGIONS:
            rows.append(dict(id=f"D{i}", region=r, run=f"SRR{i:03d}{r[0]}", batch=1))
    return pd.DataFrame(rows)


def counts(inv, **kw):
    x = inv[pc.KEYS].copy()
    for c, v in kw.items():
        x[c] = v
    return x


class PairedRegionTests(unittest.TestCase):
    def test_power_matches_plan(self):
        self.assertAlmostEqual(pw.power(38, 0.7, 0.4, 0.8), 0.39421, places=4)
        self.assertAlmostEqual(pw.power(38, 0.7, 0.4, 0.9), 0.71916, places=4)

    def test_qc_gate(self):
        inv = inventory()
        ok = counts(inv, SB=50, AB=200)
        self.assertTrue(pc.qc(ok, inv)["proceed"])
        bad = ok.copy()
        bad.loc[bad.id.isin([f"D{i}" for i in range(4)]) & (bad.region == "lumbar"), "SB"] = 5
        r = pc.qc(bad, inv)
        self.assertEqual((r["evaluable"], r["proceed"]), (6, False))

    def test_qc_rejects_hidden_columns_and_missing(self):
        inv = inventory()
        with self.assertRaises(ValueError):
            pc.qc(counts(inv, SB=50, AB=200, S0=0), inv)
        with self.assertRaises(ValueError):
            pc.qc(counts(inv, SB=50, AB=200).iloc[:-1], inv)
        x = counts(inv, SB=50, AB=200)
        x.loc[0, "SB"] = float("nan")
        with self.assertRaises(ValueError):
            pc.qc(x, inv)

    def test_final_contrast(self):
        inv = inventory(8)
        inv["batch"] = 1
        x = counts(inv, SB=50, AB=200, S0=0, AL=0, AR=0)
        for i in range(6):  # six donors positive only in lumbar
            x.loc[(x.id == f"D{i}") & (x.region == "lumbar"), ["S0", "AL", "AR"]] = 1
        res = pc.final(x, inv)
        p = res["primary"]
        self.assertEqual((p["only_lumbar"], p["only_cervical"], p["neither"]), (6, 0, 2))
        self.assertAlmostEqual(p["p_exact"], 2 * 0.5**6)
        # sensitivity with threshold 2 finds no positives
        self.assertEqual(res["sensitivity"][0]["only_lumbar"], 0)
        self.assertIsNone(res["sensitivity"][0]["p_exact"])

    def test_unevaluable_pairs_dropped_whole(self):
        inv = inventory(8)
        x = counts(inv, SB=50, AB=200, S0=1, AL=1, AR=1)
        x.loc[(x.id == "D0") & (x.region == "cervical"), "AB"] = 1
        res = pc.final(x, inv)
        self.assertEqual((res["evaluable"], res["primary"]["n"]), (7, 7))

    def test_incomplete_pair_rejected(self):
        inv = inventory(8)
        inv.loc[2, "id"] = "D0"  # D0 now has two cervical libraries, D1 only lumbar
        x = counts(inv, SB=50, AB=200, S0=1, AL=1, AR=1)
        with self.assertRaises(ValueError):
            pc.final(x, inv)


if __name__ == "__main__":
    unittest.main()
