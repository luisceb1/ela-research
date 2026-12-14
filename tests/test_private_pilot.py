"""Run private pilot offline checks with the same interpreter as the owner workflow."""

import subprocess
import sys
import unittest
from pathlib import Path

PILOT = Path(__file__).resolve().parents[1] / "infrastructure" / "private-four"


class PrivatePilotTests(unittest.TestCase):
    def test_contracts(self):
        python = (
            "/usr/bin/python3"
            if sys.platform == "linux" and Path("/usr/bin/python3").exists()
            else sys.executable
        )
        for args in (
            ["check.py"],
            ["test_sra.py"],
            ["test_profiles.py"],
            ["-O", "test_profiles.py"],
        ):
            with self.subTest(args=args):
                result = subprocess.run(
                    [python, *args],
                    cwd=PILOT,
                    capture_output=True,
                    timeout=60,
                    text=True,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
