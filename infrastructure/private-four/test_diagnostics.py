"""The public status must expose stage names and error classes, never URLs or accessions."""
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import diagnostics
import launch

LOG = b"""log
Download STAR 1 https from 0
STAGE canary
CANARY https range 1048576
STAGE prefetch
Download mate1.gz 1 https from 0
Rejected Command '['curl', 'https://ftp.sra.ebi.ac.uk/vol1/fastq/SRR121/011/SRR12165711/SRR12165711_1.fastq.gz']'
Download mate1.gz 2 ftp from 3959033856
curl: (18) transfer closed with 758917001 bytes remaining to read
FAILURE CalledProcessError rc=18
"""


class Tests(unittest.TestCase):
    def test_keeps_only_whitelisted_lines(self):
        self.assertEqual(
            diagnostics.safe_lines(LOG),
            [
                "STAGE canary",
                "CANARY https range 1048576",
                "STAGE prefetch",
                "Download mate1.gz 1 https from 0",
                "Download mate1.gz 2 ftp from 3959033856",
                "FAILURE CalledProcessError rc=18",
            ],
        )

    def test_two_digit_attempt_numbers_are_kept_three_are_not(self):
        self.assertEqual(diagnostics.safe_lines("Download mate2.gz 15 ftp from 3017203712"), ["Download mate2.gz 15 ftp from 3017203712"])
        self.assertEqual(diagnostics.safe_lines("Download mate2.gz 150 ftp from 1"), [])

    def test_smuggled_text_is_dropped(self):
        for line in (
            "STAGE index https://ftp.sra.ebi.ac.uk/SRR12165711",
            "FAILURE ValueError SRR12165711",
            "FAILURE ValueError rc=7 extra",
            "Download SRR12165711_1.fastq.gz 1 https from 0",
            "Download mate1.gz 1 https from 0 /root/pilot",
            "CONTROLLER Error: token abc",
            "  STAGE index and more",
            "prefix STAGE index",
        ):
            with self.subTest(line=line):
                self.assertEqual(diagnostics.safe_lines(line), [])

    def test_limit_keeps_the_latest_lines(self):
        text = "\n".join(f"STAGE align {i}/99" for i in range(1, 80))
        lines = diagnostics.safe_lines(text, limit=5)
        self.assertEqual(lines[-1], "STAGE align 79/99")
        self.assertEqual(len(lines), 5)

    def test_accepts_bytes(self):
        self.assertEqual(diagnostics.safe_lines(b"STAGE index\n\xff\xfe"), ["STAGE index"])



class ControllerStatusTests(unittest.TestCase):
    def test_status_file_has_safe_lines_only_and_log_stays_private(self):
        private = (
            b"log\nRejected curl https://ftp.sra.ebi.ac.uk/SRR12165711_1.fastq.gz\n"
            b"==safe\nSTAGE canary\nFAILURE CalledProcessError rc=7\nFilesystem used\n"
        )
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "out"
            out.mkdir()
            launch.STATUS.clear()
            self.addCleanup(launch.STATUS.clear)
            with patch.object(launch, "execute", side_effect=RuntimeError("Worker stopped")), patch.object(
                launch.subprocess, "run", return_value=SimpleNamespace(stdout=private)
            ), self.assertRaises(RuntimeError):
                launch.workload(["ssh"], out, profile=None, rows=[], recipient=None)
            launch.STATUS.append("CONTROLLER RuntimeError")
            status = Path(d) / "safe-status.txt"
            launch.write_status(status)
            self.assertEqual(
                status.read_text().splitlines(),
                ["STAGE canary", "FAILURE CalledProcessError rc=7", "CONTROLLER RuntimeError"],
            )
            self.assertNotIn("SRR", status.read_text())
            self.assertIn(b"SRR12165711", (out / "worker.log").read_bytes())

    def test_unavailable_log_is_reported_by_class_only(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            launch.STATUS.clear()
            self.addCleanup(launch.STATUS.clear)
            with patch.object(launch, "execute"), patch.object(
                launch.subprocess, "run", side_effect=OSError("secret path")
            ):
                launch.workload(["ssh"], out, profile=None, rows=[], recipient=None)
            self.assertEqual(launch.STATUS, ["CONTROLLER LogUnavailable"])


if __name__ == "__main__":
    unittest.main()
