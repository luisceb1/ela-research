"""Offline checks of the worker's resumable, digest-verified download. No network."""
import hashlib
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import worker

DATA = bytes(range(256)) * 40
MD5 = hashlib.md5(DATA).hexdigest()
SIZE = len(DATA)


class Curl:
    """Scripted stand-in for worker.run(curl ...): each step is (bytes written, exit code)."""

    def __init__(self, steps):
        self.steps = list(steps)
        self.calls = []

    def __call__(self, *args, **kw):
        out = Path(args[args.index("-o") + 1])
        resume = "-C" in args
        self.calls.append(dict(resume=resume, source=args[args.index("-o") - 1], had=out.stat().st_size if out.exists() else 0))
        chunk, code = self.steps.pop(0)
        if chunk:
            with open(out, "ab" if resume else "wb") as f:
                f.write(chunk)
        if code:
            raise subprocess.CalledProcessError(code, "curl")


class DownloadTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dest = os.path.join(self.tmp.name, "mate1.gz")
        patcher = patch.object(worker.time, "sleep")
        patcher.start()
        self.addCleanup(patcher.stop)

    def fetch(self, steps, **kw):
        curl = Curl(steps)
        with patch.object(worker, "run", curl):
            worker.download("https://ftp.sra.ebi.ac.uk/vol1/fastq/x_1.fastq.gz", self.dest, MD5, SIZE, **kw)
        return curl

    def test_resumes_after_dropped_transfer_without_refetching(self):
        cut = SIZE * 84 // 100
        curl = self.fetch([(DATA[:cut], 18), (DATA[cut:], 0)])
        self.assertEqual(Path(self.dest).read_bytes(), DATA)
        self.assertEqual([c["resume"] for c in curl.calls], [False, True])
        self.assertEqual(curl.calls[1]["had"], cut)
        self.assertFalse(Path(self.dest + ".partial").exists())

    def test_connection_refused_keeps_partial_and_alternates_source(self):
        curl = self.fetch([(DATA[:1000], 28), (b"", 7), (DATA[1000:], 0)])
        self.assertEqual(Path(self.dest).read_bytes(), DATA)
        schemes = [c["source"].split(":")[0] for c in curl.calls]
        self.assertEqual(schemes, ["https", "ftp", "https"])
        self.assertEqual([c["had"] for c in curl.calls], [0, 1000, 1000])

    def test_unresumable_server_restarts_from_zero(self):
        for code in worker.RESTART_CODES:
            with self.subTest(code=code):
                curl = self.fetch([(DATA[:500], code), (DATA, 0)])
                self.assertEqual([c["resume"] for c in curl.calls], [False, False])
                self.assertEqual(Path(self.dest).read_bytes(), DATA)
                Path(self.dest).unlink()

    def test_digest_mismatch_restarts_and_gives_up_after_five(self):
        bad = bytes(SIZE)
        curl = Curl([(bad, 0)] * 5)
        with patch.object(worker, "run", curl), self.assertRaises(ValueError):
            worker.download("https://ftp.sra.ebi.ac.uk/vol1/fastq/x_1.fastq.gz", self.dest, MD5, SIZE)
        self.assertEqual(len(curl.calls), 5)
        self.assertTrue(all(not c["resume"] for c in curl.calls))
        self.assertFalse(Path(self.dest).exists())
        self.assertFalse(Path(self.dest + ".partial").exists())

    def test_persistent_transport_failure_raises_after_five(self):
        curl = Curl([(b"", 7)] * 5)
        with patch.object(worker, "run", curl), self.assertRaises(subprocess.CalledProcessError):
            worker.download("https://ftp.sra.ebi.ac.uk/vol1/fastq/x_1.fastq.gz", self.dest, MD5, SIZE)
        self.assertEqual(len(curl.calls), 5)
        self.assertFalse(Path(self.dest).exists())

    def test_verified_existing_file_is_not_fetched_again(self):
        Path(self.dest).write_bytes(DATA)
        self.assertEqual(self.fetch([]).calls, [])

    def test_wrong_existing_file_is_replaced(self):
        Path(self.dest).write_bytes(b"stale")
        self.fetch([(DATA, 0)])
        self.assertEqual(Path(self.dest).read_bytes(), DATA)

    def test_complete_partial_is_verified_without_a_request(self):
        Path(self.dest + ".partial").write_bytes(DATA)
        self.assertEqual(self.fetch([]).calls, [])
        self.assertEqual(Path(self.dest).read_bytes(), DATA)

    def test_oversize_partial_is_discarded(self):
        Path(self.dest + ".partial").write_bytes(DATA + b"extra")
        curl = self.fetch([(DATA, 0)])
        self.assertFalse(curl.calls[0]["resume"])
        self.assertEqual(Path(self.dest).read_bytes(), DATA)

    def test_other_hosts_have_no_ftp_fallback(self):
        curl = Curl([(b"", 7), (DATA, 0)])
        with patch.object(worker, "run", curl):
            worker.download("https://example.invalid/x", self.dest, MD5, SIZE)
        self.assertEqual({c["source"].split(":")[0] for c in curl.calls}, {"https"})


if __name__ == "__main__":
    unittest.main()
