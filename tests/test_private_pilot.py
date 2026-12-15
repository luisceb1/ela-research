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
            ["test_worker_download.py"],
            ["test_worker_chunked.py"],
            ["test_cloud_retry.py"],
            ["test_diagnostics.py"],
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


class ThreeWorkflowTests(unittest.TestCase):
    def test_guards(self):
        text = (PILOT.parents[1] / ".github" / "workflows" / "private-three.yml").read_text()
        for needle in ("workflow_dispatch", "github.ref == 'refs/heads/main'",
                       "github.actor == github.repository_owner", "github.run_attempt == '1'",
                       "inputs.confirm == 'RUN-THREE'", "launch.py three-sra", "launch.py cleanup",
                       "timeout-minutes: 265", "persist-credentials: false"):
            self.assertIn(needle, text)
        self.assertNotIn("schedule", text)
        self.assertNotIn("pull_request", text)
