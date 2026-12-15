"""Tests for scripts/ela_common.py using temporary directories only."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import ela_common as ec  # noqa: E402


class HashTests(unittest.TestCase):
    def test_file_hash_matches_bytes_hash_across_chunk_sizes(self):
        data = bytes(range(256)) * 50
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'x.bin'
            p.write_bytes(data)
            expected = hashlib.sha256(data).hexdigest()
            self.assertEqual(ec.sha256_bytes(data), expected)
            for chunk in (1, 7, 4096, 10**6):
                self.assertEqual(ec.sha256_file(p, chunk=chunk), expected)

    def test_empty_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'e'
            p.write_bytes(b'')
            self.assertEqual(ec.sha256_file(p), hashlib.sha256(b'').hexdigest())


class JsonTests(unittest.TestCase):
    def test_canonical_is_order_independent_and_compact(self):
        a = {'b': 1, 'a': [1, 2]}
        b = {'a': [1, 2], 'b': 1}
        self.assertEqual(ec.canonical_json_bytes(a), b'{"a":[1,2],"b":1}')
        self.assertEqual(ec.canonical_json_bytes(a), ec.canonical_json_bytes(b))
        self.assertEqual(ec.canonical_sha256(a), ec.canonical_sha256(b))

    def test_write_read_roundtrip_format(self):
        obj = {'z': 1, 'a': {'k': [1, 2]}}
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'r.json'
            ec.write_json_atomic(p, obj)
            text = p.read_text()
            self.assertTrue(text.endswith('}\n'))
            self.assertEqual(text, json.dumps(obj, indent=2) + '\n')
            self.assertEqual(list(json.loads(text)), ['z', 'a'])  # order preserved
            self.assertEqual(ec.read_json(p), obj)
            self.assertEqual([x.name for x in Path(d).iterdir()], ['r.json'])

    def test_failed_write_keeps_old_file_and_leaves_no_temp(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'r.json'
            ec.write_json_atomic(p, {'v': 1})
            with self.assertRaises(TypeError):
                ec.write_json_atomic(p, {'v': object()})
            self.assertEqual(ec.read_json(p), {'v': 1})
            self.assertEqual([x.name for x in Path(d).iterdir()], ['r.json'])

    def test_read_json_cap(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'big.json'
            ec.write_json_atomic(p, {'k': 'x' * 100})
            size = p.stat().st_size
            self.assertEqual(ec.read_json(p, max_bytes=size)['k'], 'x' * 100)
            with self.assertRaises(ValueError):
                ec.read_json(p, max_bytes=size - 1)


if __name__ == '__main__':
    unittest.main()
