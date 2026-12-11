"""Metadata-only controls for the frozen image pilot, without OpenCV."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

here = Path(__file__).resolve().parents[1] / "image_scanner/v03"
spec = importlib.util.spec_from_file_location("sia05_v03", here / "evaluate.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class AdmissionTests(unittest.TestCase):
    def setUp(self):
        self.pairs = json.loads((here / "pairs.json").read_text())

    def test_frozen_roster(self):
        self.assertEqual(len(module.panel_keys(self.pairs)), 36)

    def test_missing_pair_rejected(self):
        with self.assertRaises(ValueError):
            module.panel_keys(self.pairs[:-1])

    def test_path_escape_rejected(self):
        self.pairs[0]["panel_a"] = "../outside.png"
        with self.assertRaises(ValueError):
            module.panel_keys(self.pairs)

    def test_missing_receipts_rejected(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaisesRegex(ValueError, "Receipt roster"):
                module.admit(Path(root), self.pairs, {})

    def test_unreviewed_rights_rejected(self):
        receipts = {key: {} for key in module.panel_keys(self.pairs)}
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaisesRegex(ValueError, "Admission review"):
                module.admit(Path(root), self.pairs, receipts)

if __name__ == "__main__":
    unittest.main()
