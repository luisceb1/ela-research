import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import paired_region_contrast as pc
import paired_region_power as pw


def inventory(n_donors=10):
    return [
        dict(id=f"D{i}", region=r, run=f"SRR{i:03d}{r[0]}", batch="1")
        for i in range(n_donors)
        for r in pc.REGIONS
    ]


def counts(inv, **kw):
    return [{**{k: r[k] for k in pc.KEYS}, **kw} for r in inv]


def setv(rows, donor, region, **kw):
    for r in rows:
        if r["id"] == donor and r["region"] == region:
            r.update(kw)


class PairedRegionTests(unittest.TestCase):
    def test_power_matches_plan(self):
        self.assertAlmostEqual(pw.power(38, 0.7, 0.4, 0.8), 0.39421, places=4)
        self.assertAlmostEqual(pw.power(38, 0.7, 0.4, 0.9), 0.71916, places=4)

    def test_exact_statistics(self):
        self.assertAlmostEqual(pc.exact_p(6, 6), 2 * 0.5**6)
        self.assertEqual(pc.exact_p(3, 6), 1.0)
        self.assertGreater(pc.exact_p(5, 5), 0.05)  # five unanimous discordants: p = 0.0625
        lo, hi = pc.clopper_pearson(6, 6)
        self.assertAlmostEqual(lo, 0.025 ** (1 / 6), places=6)
        self.assertEqual(hi, 1.0)
        lo, hi = pc.clopper_pearson(3, 10)  # reference Clopper-Pearson interval
        self.assertAlmostEqual(lo, 0.0667395, places=5)
        self.assertAlmostEqual(hi, 0.6524529, places=5)

    def test_qc_gate(self):
        inv = inventory()
        ok = counts(inv, SB=50, AB=200)
        self.assertTrue(pc.qc(ok, inv)["proceed"])
        bad = counts(inv, SB=50, AB=200)
        for i in range(4):
            setv(bad, f"D{i}", "lumbar", SB=5)
        r = pc.qc(bad, inv)
        self.assertEqual((r["evaluable"], r["proceed"]), (6, False))

    def test_qc_rejects_hidden_columns_and_missing(self):
        inv = inventory()
        with self.assertRaises(ValueError):
            pc.qc(counts(inv, SB=50, AB=200, S0=0), inv)
        with self.assertRaises(ValueError):
            pc.qc(counts(inv, SB=50, AB=200)[:-1], inv)
        for bad in ("", "nan", "-1", "1.5", "x"):
            x = counts(inv, SB=50, AB=200)
            x[0]["SB"] = bad
            with self.assertRaises(ValueError):
                pc.qc(x, inv)

    def test_final_contrast(self):
        inv = inventory(8)
        x = counts(inv, SB=50, AB=200, S0=0, AL=0, AR=0)
        for i in range(6):  # six donors positive only in lumbar
            setv(x, f"D{i}", "lumbar", S0=1, AL=1, AR=1)
        res = pc.final(x, inv)
        p = res["primary"]
        self.assertEqual((p["only_lumbar"], p["only_cervical"], p["neither"]), (6, 0, 2))
        self.assertAlmostEqual(p["p_exact"], 2 * 0.5**6)
        self.assertEqual(res["sensitivity"][0]["only_lumbar"], 0)  # S0 >= 2 finds none
        self.assertIsNone(res["sensitivity"][0]["p_exact"])
        self.assertEqual(res["median_canonical_depth_by_region"]["lumbar"]["SB"], 50)

    def test_unevaluable_pairs_dropped_whole(self):
        inv = inventory(8)
        x = counts(inv, SB=50, AB=200, S0=1, AL=1, AR=1)
        setv(x, "D0", "cervical", AB=1)
        res = pc.final(x, inv)
        self.assertEqual((res["evaluable"], res["primary"]["n"]), (7, 7))

    def test_incomplete_pair_rejected(self):
        inv = inventory(8)
        inv[2]["id"] = "D0"  # D0 has two cervical libraries, D1 only lumbar
        x = counts(inv, SB=50, AB=200, S0=1, AL=1, AR=1)
        with self.assertRaises(ValueError):
            pc.final(x, inv)


if __name__ == "__main__":
    unittest.main()
