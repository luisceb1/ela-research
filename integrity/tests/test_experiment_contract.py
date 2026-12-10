"""Offline contract controls: negative science is not an execution failure."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

path=Path(__file__).resolve().parents[1]/"scripts/run_experiment.py"
spec=importlib.util.spec_from_file_location("experiment_contract",path)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def fixture(passes=False):
    rows=[]
    for i in range(24):
        group="plain" if i<8 else "rotation" if i<16 else "resize_jpeg"
        yes=i<(24 if passes else 16)
        rows.append({"case":str(i),"group":group,"expected":True,
                     "result":{"status":"candidate" if yes else "structural_review","transform_b_to_a":[[1,0,96],[0,1,48]]}})
    rows.extend({"case":"n"+str(i),"group":"negative","expected":False,"result":{"status":"no_candidate"}} for i in range(46))
    return {"gate":passes,"tp":24 if passes else 16,"fp":0,"bad_plain_shift":[]},rows

class ContractTests(unittest.TestCase):
    def test_completed_negative(self):
        r,p=fixture()
        s=m.validate("partial-v05",r,p,1)
        self.assertEqual((s["execution"],s["scientific_gate"]),("completed","failed"))

    def test_completed_positive(self):
        r,p=fixture(True)
        self.assertEqual(m.validate("partial-v05",r,p,0)["scientific_gate"],"passed")

    def test_incomplete_report_is_error(self):
        r,p=fixture()
        with self.assertRaisesRegex(ValueError,"roster"):
            m.validate("partial-v05",r,p[:-1],1)

    def test_wrong_gate_is_error(self):
        r,p=fixture();r["gate"]=True
        with self.assertRaisesRegex(ValueError,"gate disagreement"):
            m.validate("partial-v05",r,p,1)

    def test_unexpected_exit_is_error(self):
        r,p=fixture()
        with self.assertRaisesRegex(ValueError,"exit status"):
            m.validate("partial-v05",r,p,2)

    def test_duplicate_is_error(self):
        r,p=fixture();p[-1]=p[-2]
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            m.validate("partial-v05",r,p,1)

    def test_missing_report_is_error(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(FileNotFoundError):
                m.run("partial-v05",Path(td)/"summary.json",[sys.executable,"-c","raise SystemExit(1)"])

    def test_stale_report_is_error(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"summary.json";p.write_text("{}")
            with self.assertRaisesRegex(ValueError,"already exists"):
                m.run("partial-v05",p,[sys.executable,"-c","raise SystemExit(1)"])

    def test_actual_subprocess_negative(self):
        r,rows=fixture()
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"summary.json";q=p.parent/"pairs.json"
            code="from pathlib import Path; Path("+repr(str(p))+").write_text("+repr(json.dumps(r))+"); Path("+repr(str(q))+").write_text("+repr(json.dumps(rows))+"); raise SystemExit(1)"
            self.assertEqual(m.run("partial-v05",p,[sys.executable,"-c",code])["scientific_gate"],"failed")

if __name__=="__main__":
    unittest.main()
