"""Offline routing controls and archived-result reconciliation."""
import importlib.util
import json
from pathlib import Path
import unittest
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]/"image_scanner"
spec=importlib.util.spec_from_file_location("triage",ROOT/"triage.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def result(status,method,**extra):
    return {"status":status,"method":method,**extra}

class TriageTests(unittest.TestCase):
    def test_exact_and_partial_negative_preserved(self):
        r=m.summarize({"whole_panel":result("candidate","exact_bytes"),
                       "partial_overlap":result("no_candidate","overlap_gate")})
        self.assertEqual(r["priority"],"A")
        self.assertEqual(r["modules"]["partial_overlap"]["tier"],"E")
        self.assertTrue(r["mixed_module_outcomes"])
        self.assertTrue(r["human_review_required"])
        self.assertFalse(r["scientific_misconduct_inference"])

    def test_structural_not_candidate(self):
        r=m.summarize({"whole_panel":result("structural_review","unverified_structure"),
                       "partial_overlap":result("no_candidate","geometry_gate")})
        self.assertEqual(r["priority"],"C")

    def test_abstention_not_negative_clearance(self):
        r=m.summarize({"whole_panel":result("abstain","low_information"),
                       "partial_overlap":result("no_candidate","insufficient_features")})
        self.assertEqual(r["priority"],"D")
        self.assertFalse(r["negative_is_clearance"])

    def test_rejection_not_silently_overwritten(self):
        r=m.summarize({"whole_panel":result("no_candidate","residual_rejected"),
                       "partial_overlap":result("candidate","partial_local_geometry_residual")})
        self.assertEqual(r["priority"],"B")
        self.assertEqual(r["modules"]["whole_panel"]["result"]["method"],"residual_rejected")
        self.assertTrue(r["mixed_module_outcomes"])

    def test_no_candidate_is_not_clearance(self):
        r=m.summarize({"within_panel":result("no_candidate","translated_grid")})
        self.assertEqual(r["priority"],"E")
        self.assertFalse(r["negative_is_clearance"])

    def test_unknown_candidate_fails(self):
        with self.assertRaises(ValueError):
            m.classify("whole_panel",result("candidate","unknown"))

    def test_missing_localization_fails(self):
        with self.assertRaises(ValueError):
            m.classify("within_panel",result("candidate","translated_grid",candidates=[]))

    def test_missing_module_fails(self):
        with self.assertRaises(ValueError):
            m.summarize({"whole_panel":result("candidate","exact_bytes")})

    def test_archived_bbbc001(self):
        r=json.loads((ROOT/"v04/BBBC001_RESULTS_FROM_LOG.json").read_text())
        c=Counter((x["expected"],m.classify("whole_panel",x["v04"])) for x in r["pairs"])
        self.assertEqual(sum(c.values()),75)
        self.assertEqual(c[(True,"A")]+c[(True,"B")],38)
        self.assertEqual(c[(True,"C")],20)
        self.assertEqual(c[(True,"E")],2)
        self.assertEqual(c[(False,"E")],15)

    def test_archived_partial(self):
        r=json.loads((ROOT/"v05/RESULTS_FROM_LOG.json").read_text())
        c=Counter((x["expected"],m.classify("partial_overlap",x["result"])) for x in r["pairs"])
        self.assertEqual(c,Counter({(True,"B"):16,(True,"C"):8,(False,"C"):7,(False,"E"):37,(False,"D"):2}))

    def test_archived_copymove(self):
        r=json.loads((ROOT/"v06/RESULTS_FROM_LOG.json").read_text())
        c=Counter((x["expected"],m.classify("within_panel",x["result"])) for x in r["cases"])
        self.assertEqual(c,Counter({(True,"B"):36,(False,"E"):28,(False,"D"):2}))

if __name__=="__main__":
    unittest.main()
