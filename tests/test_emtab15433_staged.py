"""Offline regression for pre-lease staging and original integrity contract."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"infrastructure/hetzner"))
import emtab15433_stage as s
import emtab15433_staged as controller
import emtab15433_recovery_budget as budget

class Tests(unittest.TestCase):
    def test_exact_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"mate";p.write_bytes(b"abc")
            m={"bytes":3,"md5":hashlib.md5(b"abc").hexdigest()}
            self.assertEqual(s.verify(p,m)["sha256"],hashlib.sha256(b"abc").hexdigest())
            p.write_bytes(b"abd")
            with self.assertRaises(ValueError):s.verify(p,m)
            p.write_bytes(b"abcd")
            with self.assertRaises(ValueError):s.verify(p,m)
    def test_stage_two_exact_inputs(self):
        run=s.RUNS[0]; row={"run":run,"mates":[{"mate":i,"bytes":3,"md5":hashlib.md5(b"abc").hexdigest(),"url":f"https://example.invalid/{i}"} for i in (1,2)]}
        def transfer(url,p,size):p.write_bytes(b"abc")
        with tempfile.TemporaryDirectory() as d,patch.object(s.contract,"select",return_value=row),patch.object(s.shutil,"disk_usage",return_value=type("Disk",(),{"free":2**40})()):
            p=Path(d)/"stage"; e=s.acquire(run,p,transfer)
            self.assertEqual(e,json.loads((p/"stage.json").read_text()))
            self.assertEqual(len(e["mates"]),2)
    def test_disk_gate_and_roster(self):
        with tempfile.TemporaryDirectory() as d,patch.object(s.shutil,"disk_usage",return_value=type("Disk",(),{"free":0})()):
            with self.assertRaises(RuntimeError):s.acquire(s.RUNS[0],Path(d)/"stage")
            with self.assertRaises(ValueError):s.acquire("ERR15368327",Path(d)/"other")
    def test_no_cloud_on_bad_stage(self):
        with tempfile.TemporaryDirectory() as d,patch.object(controller.smoke,"Cloud") as cloud:
            stage=Path(d)/"stage";stage.mkdir()
            (stage/"stage.json").write_text(json.dumps({"run":"wrong","manifest_sha256":"wrong","mates":[]}))
            with patch.object(sys,"argv",["controller","ela-smoke-1-1",s.RUNS[0],str(Path(d)/"result"),"5.658807",str(stage)]):
                with self.assertRaises(ValueError):controller.main()
            cloud.assert_not_called()
    def test_budget_not_relaxed(self):
        self.assertEqual(set(s.RUNS),{"ERR15368338","ERR15368340","ERR15368341","ERR15368342"})
        spent="5.658807"
        for _ in range(3):spent=budget.charge(spent,"0.269467",6500)["cumulative_estimate_eur"]
        self.assertEqual(spent,"7.275609")
        with self.assertRaises(ValueError):budget.admit(spent,"0.269467")
        self.assertEqual(budget.charge("7.006142","0.269467",3000)["cumulative_estimate_eur"],"7.275609")
if __name__=="__main__":unittest.main()
