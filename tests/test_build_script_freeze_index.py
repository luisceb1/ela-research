"""Tests for scripts/build_script_freeze_index.py on a synthetic tree (never the real repo)."""
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import build_script_freeze_index as fi  # noqa: E402


def sha(b):
    return hashlib.sha256(b).hexdigest()


class FreezeIndexTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for d in ('scripts', 'tests', 'reports/r1', 'research/catalog'):
            (self.root / d).mkdir(parents=True)
        self.a = b'print("a")\n'
        self.b = b'print("b")\n'
        self.c = b'print("c")\n'
        (self.root / 'scripts/a.py').write_bytes(self.a)
        (self.root / 'scripts/b.py').write_bytes(self.b)
        (self.root / 'scripts/c.py').write_bytes(self.c)
        (self.root / 'reports/r1/run.json').write_text('{"script_sha256": "%s"}' % sha(self.a))
        (self.root / 'tests/test_b.py').write_text('EXPECTED = "%s"\n' % sha(self.b))

        (self.root / fi.FAMILIES_REL).write_text(
            'script\tfamily\nscripts/a.py\tf1\nscripts/b.py\tf1\nscripts/c.py\tf2\n')

    def tearDown(self):
        self.tmp.cleanup()

    def rows(self):
        return {r['script']: r for r in fi.build_rows(self.root)}

    def test_classes(self):
        r = self.rows()
        self.assertEqual(r['scripts/a.py']['freeze_class'], 'recorded')
        self.assertEqual(r['scripts/a.py']['recorded_in'], 'reports/r1/run.json')
        self.assertEqual(r['scripts/b.py']['freeze_class'], 'code-pinned')
        self.assertEqual(r['scripts/b.py']['pinned_in_code'], 'tests/test_b.py')
        self.assertEqual(r['scripts/c.py']['freeze_class'], 'unreferenced')

    def test_git_blob_hash_is_matched(self):
        blob = fi.git_blob(self.c)
        (self.root / 'reports/r1/note.md').write_text('blob ' + blob)
        self.assertEqual(self.rows()['scripts/c.py']['freeze_class'], 'recorded')

    def test_old_version_hash_is_not_a_match(self):
        (self.root / 'reports/r1/old.json').write_text('"%s"' % sha(b'older bytes'))
        self.assertEqual(self.rows()['scripts/c.py']['freeze_class'], 'unreferenced')

    def test_index_file_is_not_a_reference(self):
        (self.root / fi.OUT_REL).write_text(sha(self.c))
        self.assertEqual(self.rows()['scripts/c.py']['freeze_class'], 'unreferenced')

    def test_named_test_detection(self):
        r = self.rows()
        self.assertEqual(r['scripts/b.py']['has_named_test'], 'yes')
        self.assertEqual(r['scripts/a.py']['has_named_test'], 'no')

    def test_check_mode(self):
        self.assertEqual(fi.main([], root=self.root), 0)
        self.assertEqual(fi.main(['--check'], root=self.root), 0)
        (self.root / 'scripts/d.py').write_text('x = 1\n')
        self.assertEqual(fi.main(['--check'], root=self.root), 1)

    def test_family_column(self):
        r = self.rows()
        self.assertEqual(r['scripts/a.py']['family'], 'f1')
        self.assertEqual(r['scripts/c.py']['family'], 'f2')

    def test_script_without_family_fails_even_when_generating(self):
        (self.root / 'scripts/d.py').write_text('x = 1\n')
        self.assertEqual(fi.main([], root=self.root), 1)
        self.assertEqual(fi.family_problems(fi.build_rows(self.root), fi.load_families(self.root)),
                         (['scripts/d.py'], []))

    def test_family_row_for_missing_script_fails(self):
        with (self.root / fi.FAMILIES_REL).open('a') as f:
            f.write('scripts/gone.py\tf3\n')
        self.assertEqual(fi.main([], root=self.root), 1)


if __name__ == '__main__':
    unittest.main()
