"""Offline checks of the chunked, resumable ENA download. No network; curl is simulated."""
import hashlib
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import worker

CHUNK = 1000
DATA = bytes(range(256)) * 20  # 5120 bytes -> 6 chunks of 1000 (last 120)
MD5 = hashlib.md5(DATA).hexdigest()
URL = "https://ftp.sra.ebi.ac.uk/vol1/fastq/x_1.fastq.gz"


class RangeCurl:
    """Simulates `curl -r a-b URL -o file`; `fail` maps call number -> (bytes kept, exit code)."""

    def __init__(self, fail=None, data=DATA, ignore_range=False):
        self.fail, self.data, self.ignore_range, self.calls = fail or {}, data, ignore_range, []

    def __call__(self, *args, **kw):
        a = [str(x) for x in args]
        a_, b_ = map(int, a[a.index("-r") + 1].split("-"))
        out, source = Path(a[a.index("-o") + 1]), a[a.index("-r") + 2]
        maxsize = int(a[a.index("--max-filesize") + 1]) if "--max-filesize" in a else None
        if maxsize is not None and source.startswith("ftp:") and len(self.data) > maxsize:
            raise subprocess.CalledProcessError(63, "curl")  # real curl: size of the whole file
        n = len(self.calls)
        self.calls.append((a_, b_, source.split(":")[0], maxsize))
        ignored = self.ignore_range and source.startswith("https:")  # FTP always honours REST
        body = self.data if ignored else self.data[a_:b_ + 1]
        if ignored and maxsize is not None and len(body) > maxsize:
            raise subprocess.CalledProcessError(63, "curl")
        if n in self.fail:
            keep, code = self.fail[n]
            out.write_bytes(body[:keep])
            raise subprocess.CalledProcessError(code, "curl")
        out.write_bytes(body)


class ChunkedTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dest = os.path.join(self.tmp.name, "m1.gz")
        for p in (patch.object(worker.time, "sleep"), patch.object(worker, "CHUNK_BYTES", CHUNK),
                  patch.object(worker, "CHUNK_MIN_FILE", 2 * CHUNK)):
            p.start()
            self.addCleanup(p.stop)

    def fetch(self, curl, md=MD5, size=len(DATA)):
        with patch.object(worker, "run", curl):
            worker.download(URL, self.dest, md, size)
        return curl

    def left(self):
        return sorted(os.listdir(self.tmp.name))

    def test_large_file_is_fetched_in_ranges_and_verified(self):
        curl = self.fetch(RangeCurl())
        self.assertEqual(Path(self.dest).read_bytes(), DATA)
        self.assertEqual([(c[0], c[1]) for c in curl.calls],
                         [(0, 999), (1000, 1999), (2000, 2999), (3000, 3999), (4000, 4999), (5000, 5119)])
        self.assertEqual(self.left(), ["m1.gz"])

    def test_dropped_chunk_is_retried_alone_on_the_other_source(self):
        curl = self.fetch(RangeCurl(fail={2: (300, 18)}))
        self.assertEqual(Path(self.dest).read_bytes(), DATA)
        self.assertEqual([c[:2] for c in curl.calls].count((2000, 2999)), 2)
        self.assertEqual(len(curl.calls), 7)
        retried = [c for c in curl.calls if c[:2] == (2000, 2999)]
        self.assertEqual([c[2] for c in retried], ["https", "ftp"])

    def test_max_filesize_is_sent_over_https_only(self):
        curl = self.fetch(RangeCurl(fail={0: (0, 7)}))  # https refused, then ftp works
        self.assertEqual([(c[2], c[3]) for c in curl.calls[:2]], [("https", CHUNK), ("ftp", None)])
        self.assertEqual(Path(self.dest).read_bytes(), DATA)

    def test_short_chunk_without_error_is_rejected_not_appended(self):
        class Short(RangeCurl):
            def __call__(self, *args, **kw):
                super().__call__(*args, **kw)
                if len(self.calls) == 1:
                    out = Path([str(x) for x in args][[str(x) for x in args].index("-o") + 1])
                    out.write_bytes(out.read_bytes()[:500])
        self.fetch(Short())
        self.assertEqual(Path(self.dest).read_bytes(), DATA)

    def test_resume_keeps_whole_chunks_and_drops_a_torn_tail(self):
        Path(self.dest + ".partial").write_bytes(DATA[:2400])  # 2 whole chunks + 400 torn bytes
        curl = self.fetch(RangeCurl())
        self.assertEqual(Path(self.dest).read_bytes(), DATA)
        self.assertEqual(curl.calls[0][:2], (2000, 2999))

    def test_https_server_that_ignores_ranges_is_stopped_and_ftp_takes_over(self):
        curl = self.fetch(RangeCurl(ignore_range=True))
        self.assertEqual(Path(self.dest).read_bytes(), DATA)
        self.assertEqual([c[2] for c in curl.calls[:2]], ["https", "ftp"])

    def test_persistent_failure_raises_and_keeps_completed_chunks(self):
        fail = {n: (0, 18) for n in range(2, 2 + worker.CHUNK_ATTEMPTS)}
        with self.assertRaises(subprocess.CalledProcessError):
            self.fetch(RangeCurl(fail=fail))
        self.assertEqual(Path(self.dest + ".partial").stat().st_size, 2 * CHUNK)
        self.assertFalse(Path(self.dest + ".chunk").exists())

    def test_digest_mismatch_discards_the_file(self):
        with self.assertRaises(ValueError):
            self.fetch(RangeCurl(), md="0" * 32)
        self.assertEqual(self.left(), [])

    def test_budget_exhaustion_stops_before_more_requests(self):
        with patch.object(worker, "FILE_BUDGET_S", -1):
            with self.assertRaises(RuntimeError):
                self.fetch(RangeCurl())

    def test_files_below_threshold_and_other_hosts_keep_the_plain_path(self):
        def plain(*a, **k):
            Path(a[a.index("-o") + 1]).write_bytes(DATA)
        with patch.object(worker, "CHUNK_MIN_FILE", 10**9), patch.object(worker, "download_chunked") as chunked, \
                patch.object(worker, "run", side_effect=plain):
            worker.download(URL, self.dest, MD5, len(DATA))
        chunked.assert_not_called()
        self.assertEqual(Path(self.dest).read_bytes(), DATA)
        with patch.object(worker, "download_chunked") as chunked, patch.object(worker, "run", side_effect=plain):
            worker.download("https://example.org/a.gz", self.dest + "2", MD5, len(DATA))
        chunked.assert_not_called()


if __name__ == "__main__":
    unittest.main()
