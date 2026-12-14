"""Synthetic-tree controls for the experiment catalogue; no biological data."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

P = Path(__file__).resolve().parents[1] / 'scripts/build_experiment_catalog.py'
SPEC = importlib.util.spec_from_file_location('catalog', P)
M = importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(M)


def make_tree(root, overrides=''):
    (root / 'reports/alpha-20261101').mkdir(parents=True)
    (root / 'reports/alpha-20261101/REPORT.md').write_text('# Alpha\nbody\n')
    (root / 'reports/alpha-20261101/tests.txt').write_text('ok\n')
    (root / 'reports/2026-11-02-pubmed.md').write_text('# digest\n')
    (root / 'reports/beta').mkdir()
    (root / 'reports/beta/data.json').write_text('{}')
    (root / 'research/catalog').mkdir(parents=True)
    (root / 'research/STATE.md').write_text('See reports/alpha-20261101/REPORT.md\n')
    (root / 'research/catalog/status_overrides.tsv').write_text('entry\tstatus\tbasis\tsource\n' + overrides)


class CatalogTests(unittest.TestCase):
    def rows(self, overrides=''):
        with tempfile.TemporaryDirectory() as d:
            make_tree(Path(d), overrides)
            return {r['entry']: r for r in M.build(Path(d))}

    def test_status_never_inferred(self):
        r = self.rows()
        self.assertEqual(r['alpha-20261101']['status'], 'unclassified')
        self.assertEqual(r['beta']['status'], 'unclassified')

    def test_daily_watcher_outputs_are_excluded(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); make_tree(root)
            (root / 'reports/geo-inventory.md').write_text('# inventory\n')
            self.assertEqual(set(r['entry'] for r in M.build(root)), {'alpha-20261101', 'beta'})
            self.assertEqual(M.main([], root), 0)
            (root / 'reports/2026-12-15-pubmed.md').write_text('# new digest\n')
            self.assertEqual(M.main(['--check'], root), 0)  # a daily digest never stales it

    def test_objective_fields(self):
        a = self.rows()['alpha-20261101']
        self.assertEqual((a['date'], a['title'], a['n_files'], a['cited_in_state']),
                         ('2026-11-01', 'Alpha', 2, True))
        self.assertTrue(a['has_tests_file'])
        self.assertFalse(a['has_validation_file'])
        self.assertEqual(len(a['primary_sha256']), 64)
        self.assertEqual(self.rows()['beta']['primary_file'], '')

    def test_override_requires_basis_and_valid_status(self):
        self.assertEqual(self.rows('alpha-20261101\tpending\tSTATE line\n')['alpha-20261101']['status'], 'pending')
        with self.assertRaises(ValueError):
            self.rows('alpha-20261101\tpending\t \n')
        with self.assertRaises(ValueError):
            self.rows('alpha-20261101\tgreat\tbasis\n')

    def test_reproduced_requires_declared_scope(self):
        ok = 'alpha-20261101\treproduced\tscope: technical-same-host. 3/3 fields\n'
        self.assertEqual(self.rows(ok)['alpha-20261101']['status'], 'reproduced')
        for bad in ('alpha-20261101\treproduced\t3/3 fields match\n',
                    'alpha-20261101\treproduced\tscope: biological. 3/3\n'):
            with self.assertRaises(ValueError):
                self.rows(bad)

    def test_family_rule_source_and_archived_status(self):
        r = self.rows('alpha-20261101\tarchived\tfamily x\tfamily-rule:test\n')['alpha-20261101']
        self.assertEqual((r['status'], r['status_source']), ('archived', 'family-rule:test'))

    def test_file_name_flags_match_whole_tokens(self):
        self.assertTrue(M.named('x/tests.txt', 'tests?'))
        self.assertTrue(M.named('x/cross-validation.csv', 'validation'))
        self.assertFalse(M.named('x/attests.txt', 'tests?'))
        self.assertFalse(M.named('tests/data.json', 'tests?'))  # directory names do not count

    def test_primary_file_ignores_nested_markdown(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); make_tree(root)
            (root / 'reports/beta/sub').mkdir()
            (root / 'reports/beta/sub/NOTES.md').write_text('# nested\n')
            self.assertEqual({r['entry']: r for r in M.build(root)}['beta']['primary_file'], '')
            (root / 'reports/beta/REVIEW.md').write_text('# Review\n')
            b = {r['entry']: r for r in M.build(root)}['beta']
            self.assertEqual((b['primary_file'], b['title']), ('beta/REVIEW.md', 'Review'))

    def test_malformed_override_files_fail_clearly(self):
        for bad in ('alpha-20261101\tcurrent\n',            # short row: no basis
                    'alpha-20261101\tcurrent\t \n',         # blank basis
                    'alpha-20261101\tcurrent\tb1\nalpha-20261101\tpending\tb2\n'):  # duplicate
            with self.assertRaises(ValueError):
                self.rows(bad)

    def test_check_mode_reports_stale_and_fresh(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); make_tree(root)
            self.assertEqual(M.main(['--check'], root), 1)   # nothing written yet
            self.assertEqual(M.main([], root), 0)
            self.assertEqual(M.main(['--check'], root), 0)
            (root / 'reports/beta/data.json').write_text('{"changed": true}')
            self.assertEqual(M.main(['--check'], root), 1)

    def test_override_for_missing_entry_fails(self):
        with self.assertRaises(ValueError):
            self.rows('ghost\tcurrent\tbasis\n')

    def test_tree_hash_changes_with_content(self):
        with tempfile.TemporaryDirectory() as d:
            make_tree(Path(d))
            before = {r['entry']: r['tree_sha256'] for r in M.build(Path(d))}
            (Path(d) / 'reports/beta/data.json').write_text('{"x":1}')
            after = {r['entry']: r['tree_sha256'] for r in M.build(Path(d))}
        self.assertNotEqual(before['beta'], after['beta'])
        self.assertEqual(before['alpha-20261101'], after['alpha-20261101'])


if __name__ == '__main__':
    unittest.main()
