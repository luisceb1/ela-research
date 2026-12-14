"""Tests for scripts/common helpers (pure, offline)."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from common.disk import require_free_space
from common.hashing import sha256_bytes, sha256_file
from common.jsonio import write_json_atomic


class CommonHelpers(unittest.TestCase):
    def test_hash_matches_hashlib_and_file(self):
        raw = b"abc" * 500000
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x"
            p.write_bytes(raw)
            self.assertEqual(sha256_bytes(raw), hashlib.sha256(raw).hexdigest())
            self.assertEqual(sha256_file(p, chunk=7), sha256_bytes(raw))

    def test_atomic_json_roundtrip_leaves_no_temp(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "r.json"
            write_json_atomic(p, {"b": 1, "a": [2]})
            self.assertEqual(json.loads(p.read_text()), {"a": [2], "b": 1})
            self.assertTrue(p.read_text().endswith("\n"))
            self.assertEqual([x.name for x in Path(d).iterdir()], ["r.json"])

    def test_disk_guard(self):
        usage = mock.Mock(free=100)
        with mock.patch("common.disk.shutil.disk_usage", return_value=usage):
            self.assertEqual(require_free_space(".", 50), 100)
            with self.assertRaises(RuntimeError):
                require_free_space(".", 50, additional_bytes=60)


if __name__ == "__main__":
    unittest.main()
