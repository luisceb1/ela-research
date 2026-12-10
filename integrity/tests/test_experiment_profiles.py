"""Offline adapter contract checks across remaining profiles, not new experiments."""
import importlib.util
import json
from pathlib import Path
import unittest

root=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("experiment_profiles",root/"scripts/run_experiment.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def load(path):
    return json.loads((root/path).read_text(encoding="utf-8"))

def synthetic(p,n,exact,tp,fp,key=None,label="expected_duplicate"):
    rows=[]
    for i in range(p+n):
        pos=i<p
        status="candidate" if (pos and i<tp) or (not pos and i-p<fp) else "no_candidate"
        r={"case":str(i),"group":"exact" if i<exact else "other",label:pos}
        if key is None:
            r["status"]=status
        else:
            r[key]={"status":status}
            r["v01"]={"status":status}
        rows.append(r)
    return rows

class ProfileTests(unittest.TestCase):
    def test_synthetic_v01_negative(self):
        rows=synthetic(96,80,12,96,6)
        r=m.validate("synthetic-v01",{"passes_gate":False,"tp":96,"fn":0,"fp":6},rows,1)
        self.assertEqual(r["scientific_gate"],"failed")

    def test_synthetic_v02_positive(self):
        rows=synthetic(160,170,16,157,0,key="v02")
        for r in rows[160:176]:
            r["v01"]["status"]="candidate"
        report={"passes_gate":True,"v01":{"fp":16},"v02":{"tp":157,"fp":0}}
        self.assertEqual(m.validate("synthetic-v02",report,rows,0)["scientific_gate"],"passed")

    def test_bbbc007_negative_and_incomplete(self):
        rows=[]
        for i in range(816):
            pos=i<320
            status="candidate" if i<159 else "abstain" if i<318 else "no_candidate"
            rows.append({"a":str(i),"b":"x","group":"exact" if i<32 else "transformed" if pos else "distinct_file_proxy","expected":pos,"v01":{"status":"candidate" if pos else "no_candidate"},"v02":{"status":status}})
        report={"status":"completed","gate":False,"v02":{"exact":{"candidate":32},"transformed":{"candidate":127},"distinct_file_proxy":{"candidate":0}}}
        self.assertEqual(m.validate("bbbc007",report,rows,1)["scientific_gate"],"failed")
        report["status"]="unresolved"
        with self.assertRaisesRegex(ValueError,"not complete"):
            m.validate("bbbc007",report,rows,1)

    def test_bbbc001_archived_negative(self):
        r=load("image_scanner/v04/BBBC001_RESULTS_FROM_LOG.json")
        self.assertEqual(m.validate("bbbc001",r["summary"],r["pairs"],1)["scientific_gate"],"failed")

    def test_copymove_archived_positive(self):
        r=load("image_scanner/v06/RESULTS_FROM_LOG.json")
        self.assertEqual(m.validate("copymove-v06",r["summary"],r["cases"],0)["localized_positives"],36)

if __name__=="__main__":
    unittest.main()
