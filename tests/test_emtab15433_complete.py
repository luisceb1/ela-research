"""Offline completion admission and budget regression."""
import json,sys,tempfile,unittest
from pathlib import Path
from decimal import Decimal
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"infrastructure/hetzner"))
import emtab15433_complete_contract as c
import emtab15433_complete_budget as b
class Tests(unittest.TestCase):
    def test_roster(self):
        self.assertEqual(len(c.ROSTER),12)
        self.assertEqual(sum(m["bytes"] for run in c.ROSTER for m in c.select(run)["mates"]),98118898277)
        for run in ("ERR15368327","ERR15368331","ERR15368335","ERR15368339"):
            with self.assertRaises(ValueError):c.select(run)
    def test_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"manifest.json";p.write_bytes(c.MANIFEST.read_bytes()+b" ")
            with self.assertRaises(ValueError):c.select(next(iter(c.ROSTER)),p)
    def test_budget(self):
        s="0";r="0.269467"
        for _ in range(12):
            s=b.charge(s,r,6500)["cumulative_estimate_eur"]
        self.assertEqual(Decimal(s),Decimal("6.467208"))
        with self.assertRaises(ValueError):b.admit(s,r)
        with self.assertRaises(ValueError):b.admit("6.8",r)
        with self.assertRaises(ValueError):b.admit("0","0.33")
    def test_margin_and_lease(self):
        self.assertEqual(b.charge("0","0.27",7200)["estimated_rounded_hours_with_margin"],3)
        with self.assertRaises(ValueError):b.charge("0","0.27",10800)
        with self.assertRaises(ValueError):b.admit("NaN","0.27")
if __name__=="__main__":unittest.main()
