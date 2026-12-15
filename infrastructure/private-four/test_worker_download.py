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


class DownloadFixture(unittest.TestCase):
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


class DownloadTests(DownloadFixture):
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



class AttemptBudgetTests(DownloadFixture):
    """More attempts, a per-file deadline and a capped backoff."""

    def test_default_is_still_five_attempts(self):
        curl = Curl([(b"", 7)] * 5)
        with patch.object(worker, "run", curl), self.assertRaises(subprocess.CalledProcessError):
            worker.download("https://ftp.sra.ebi.ac.uk/vol1/fastq/x_1.fastq.gz", self.dest, MD5, SIZE)
        self.assertEqual(len(curl.calls), 5)

    def test_many_dropped_transfers_complete_when_progress_accumulates(self):
        step = SIZE // 13
        steps = [(DATA[i * step:(i + 1) * step], 18) for i in range(12)] + [(DATA[12 * step:], 0)]
        curl = Curl(steps)
        with patch.object(worker, "run", curl):
            worker.download("https://ftp.sra.ebi.ac.uk/vol1/fastq/x_1.fastq.gz", self.dest, MD5, SIZE, attempts=15)
        self.assertEqual(Path(self.dest).read_bytes(), DATA)
        self.assertEqual(len(curl.calls), 13)
        self.assertTrue(all(c["resume"] for c in curl.calls[1:]))

    def test_backoff_is_capped_at_sixty_seconds(self):
        curl = Curl([(b"", 7)] * 9)
        with patch.object(worker, "run", curl), patch.object(worker.time, "sleep") as sleep, self.assertRaises(
            subprocess.CalledProcessError
        ):
            worker.download("https://ftp.sra.ebi.ac.uk/vol1/fastq/x_1.fastq.gz", self.dest, MD5, SIZE, attempts=9)
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [5, 10, 20, 40, 60, 60, 60, 60])

    def test_deadline_stops_new_attempts(self):
        clock = iter([0, 10, 5000, 5001, 5002, 5003])
        curl = Curl([(b"", 7)] * 15)
        with patch.object(worker, "run", curl), patch.object(worker.time, "monotonic", lambda: next(clock)), self.assertRaises(
            subprocess.CalledProcessError
        ):
            worker.download("https://ftp.sra.ebi.ac.uk/vol1/fastq/x_1.fastq.gz", self.dest, MD5, SIZE, attempts=15, deadline_s=2700)
        self.assertEqual(len(curl.calls), 2)

    def test_mates_use_the_larger_budget(self):
        row = {
            "run_accession": "SRR12165711",
            "fastq_ftp": "ftp.sra.ebi.ac.uk/vol1/fastq/SRR121/011/SRR12165711/SRR12165711_1.fastq.gz;ftp.sra.ebi.ac.uk/vol1/fastq/SRR121/011/SRR12165711/SRR12165711_2.fastq.gz",
            "fastq_bytes": "10;10",
            "fastq_md5": "a" * 32 + ";" + "b" * 32,
        }
        with patch.object(worker, "download") as fake:
            self.assertEqual(worker.prepare_pair(row), ["mate1.gz", "mate2.gz"])
        for call in fake.call_args_list:
            self.assertEqual(call.kwargs, {"attempts": 15, "deadline_s": 2700})


class CanaryTests(unittest.TestCase):
    URL = "https://ftp.sra.ebi.ac.uk/vol1/fastq/x_1.fastq.gz"
    TOTAL = 4_700_000_000

    def setUp(self):
        self._cwd = os.getcwd()
        self.tmp = tempfile.TemporaryDirectory()
        os.chdir(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(os.chdir, self._cwd)
        patcher = patch.object(worker.time, "sleep")
        self.sleeps = patcher.start()
        self.addCleanup(patcher.stop)

    def probe(self, outcomes):
        """outcomes: per call, 'ok', 'ok-badsize', 'short', 'norange' or an int curl exit code."""
        calls = []
        outcomes = list(outcomes)

        def fake(*args, **kw):
            source = args[args.index("-o") - 1]
            calls.append(source.split(":")[0])
            outcome = outcomes.pop(0)
            if isinstance(outcome, int):
                raise subprocess.CalledProcessError(outcome, "curl")
            n = worker.CANARY_BYTES - (1 if outcome == "short" else 0)
            Path(args[args.index("-o") + 1]).write_bytes(b"x" * n)
            total = self.TOTAL + (1 if outcome == "ok-badsize" else 0)
            if outcome != "norange":
                Path(args[args.index("-D") + 1]).write_text(
                    f"HTTP/1.1 206 Partial Content\r\nContent-Range: bytes 0-{worker.CANARY_BYTES - 1}/{total}\r\n\r\n"
                )
            else:
                Path(args[args.index("-D") + 1]).write_text("HTTP/1.1 200 OK\r\n\r\n")

        with patch.object(worker, "run", fake):
            try:
                result = worker.canary(self.URL, self.TOTAL)
            except RuntimeError as exc:
                result = exc
        return result, calls

    def test_https_range_with_matching_total_passes(self):
        result, calls = self.probe(["ok"])
        self.assertEqual((result, calls), ("https", ["https"]))
        self.assertEqual(sorted(os.listdir(".")), [])

    def test_falls_back_to_ftp_when_https_refused(self):
        result, calls = self.probe([7, "short"] * 3)
        self.assertIsInstance(result, RuntimeError)  # ftp returned a short body too
        result, calls = self.probe([7, "ok"])
        self.assertEqual((result, calls), ("ftp", ["https", "ftp"]))

    def test_wrong_total_or_ignored_range_rejects_https(self):
        for bad in ("ok-badsize", "norange", "short"):
            with self.subTest(bad=bad):
                result, calls = self.probe([bad, "ok"])
                self.assertEqual(result, "ftp")

    def test_fails_after_three_rounds_on_both_sources(self):
        result, calls = self.probe([7, 18] * 3)
        self.assertIsInstance(result, RuntimeError)
        self.assertEqual(calls, ["https", "ftp"] * 3)
        self.assertEqual([c.args[0] for c in self.sleeps.call_args_list], [10, 20])
        self.assertEqual(sorted(os.listdir(".")), [])

    def test_other_hosts_probe_only_https(self):
        calls = []

        def fake(*args, **kw):
            calls.append(args[args.index("-o") - 1])
            raise subprocess.CalledProcessError(7, "curl")

        with patch.object(worker, "run", fake), self.assertRaises(RuntimeError):
            worker.canary("https://example.invalid/x", self.TOTAL, rounds=1)
        self.assertEqual(calls, ["https://example.invalid/x"])


class FailureMarkerTests(unittest.TestCase):
    def test_failure_line_has_class_and_curl_code_only(self):
        import io
        from contextlib import redirect_stdout

        for exc, expected in (
            (subprocess.CalledProcessError(7, ["curl", "https://secret.invalid/SRR12345678"]), "FAILURE CalledProcessError rc=7"),
            (RuntimeError("Worker stopped: /root/pilot/SRR12345678"), "FAILURE RuntimeError"),
        ):
            with self.subTest(expected=expected), patch.object(worker, "main", side_effect=exc):
                out = io.StringIO()
                with redirect_stdout(out), self.assertRaises(type(exc)):
                    worker.run_profile(object())
                self.assertEqual(out.getvalue().strip(), expected)


if __name__ == "__main__":
    unittest.main()
