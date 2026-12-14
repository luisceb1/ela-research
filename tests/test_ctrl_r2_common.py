"""Local controls for the distinction between historical receipts and new plans."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import ctrl_r2_common as common
import recover_ctrl_r2_clock as clock
import recover_ctrl_r2_final as final
import recover_ctrl_r2_ipv4 as ipv4
import recover_ctrl_r2_resume as resume


class IdentityTests(unittest.TestCase):
    def test_shared_module_is_bound_in_all_stages(self):
        for stage in (ipv4, final, resume, clock):
            current = stage.identity()
            untouched = copy.deepcopy(current)
            old = common.historical_identity(current)
            self.assertEqual(current, untouched)
            self.assertIn("ctrl_r2_common.py", current["code_sha256"])
            self.assertNotIn("ctrl_r2_common.py", old["code_sha256"])
            self.assertTrue(common.matches_receipt(old, current))
            self.assertTrue(common.matches_receipt(current, current))
            self.assertNotEqual(old, current)

    def test_modified_or_mixed_history_is_rejected(self):
        current = clock.identity()
        old = common.historical_identity(current)
        for key in ("recover_ctrl_read.py", "recover_ctrl_r2_resume.py"):
            changed = copy.deepcopy(old)
            changed["code_sha256"][key] = "0" * 64
            self.assertFalse(common.matches_receipt(changed, current))
        mixed = copy.deepcopy(old)
        mixed["code_sha256"]["recover_ctrl_r2_clock.py"] = current["code_sha256"]["recover_ctrl_r2_clock.py"]
        self.assertFalse(common.matches_receipt(mixed, current))
        old["python_sha256"] = "0" * 64
        self.assertFalse(common.matches_receipt(old, current))

    def test_audit_reference_is_not_rewritten(self):
        current = clock.identity()
        current["audit_files"] = {"reference": "kept", "scripts/unc13a_locus_audit.py": "new"}
        old = common.historical_identity(current)
        self.assertTrue(common.matches_receipt(old, current))
        old["audit_files"]["reference"] = "altered"
        self.assertFalse(common.matches_receipt(old, current))
