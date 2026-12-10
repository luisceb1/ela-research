import importlib.util
import unittest
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "scripts" / "check_sources.py"
spec = importlib.util.spec_from_file_location("check_sources", path)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class Tests(unittest.TestCase):
    def setUp(self):
        self.original = {"DOI": "10.1234/original", "author": [{"family": "Brown"}]}
        self.notice = {"DOI": "10.1234/notice"}
    def check(self):
        return m.control(self.original, self.notice, "10.1234/original", "10.1234/notice", "correction")
    def test_identity(self):
        self.assertTrue(m.identity(self.original, "10.1234/ORIGINAL", "brown"))
        self.assertFalse(m.identity(self.original, "10.1234/original", "Ma"))
    def test_forward(self):
        self.original["updated-by"] = [{"DOI": "10.1234/notice", "type": "correction"}]
        self.assertEqual(self.check(), "metadata_link_detected")
    def test_reverse(self):
        self.notice["update-to"] = [{"DOI": "10.1234/original", "type": "correction"}]
        self.assertEqual(self.check(), "metadata_link_detected")
    def test_missing(self):
        self.assertEqual(self.check(), "known_link_not_detected")
        self.notice = None
        self.assertEqual(self.check(), "unresolved_retrieval")
    def test_wrong_type(self):
        self.notice["update-to"] = [{"DOI": "10.1234/original", "type": "retraction"}]
        self.assertEqual(self.check(), "known_link_not_detected")
    def test_wrong_identity(self):
        self.notice["DOI"] = "10.1234/other"
        self.assertEqual(self.check(), "identity_mismatch")
    def test_no_clearance(self):
        self.assertEqual(m.triage(self.original, "10.1234/original", "Brown")["status"], "manual_review_required")
    def test_bad_schema(self):
        self.original["updated-by"] = {}
        with self.assertRaises(ValueError):
            self.check()
    def test_registry(self):
        pubs = m.rows("publications.csv")
        notices = m.rows("corrections.csv")
        ids = {p["id"] for p in pubs}
        self.assertEqual(len(ids), 10)
        self.assertEqual(len(notices), 2)
        self.assertEqual(len({m.norm(p["doi"]) for p in pubs} | {m.norm(n["notice_doi"]) for n in notices}), 12)
        for n in notices:
            self.assertIn(n["publication_id"], ids)
        for claim in m.rows("claims.csv"):
            self.assertTrue(set(claim["publication_ids"].split(";")) <= ids)
        for dataset in m.rows("datasets.csv"):
            self.assertIn(dataset["publication_id"], ids)
        for row in pubs + m.rows("claims.csv") + m.rows("datasets.csv"):
            self.assertTrue((m.ROOT.parent / row["project_source"]).is_file(), row["project_source"])
    def test_bad_doi(self):
        with self.assertRaises(ValueError):
            m.validate_doi("https://example.org")
