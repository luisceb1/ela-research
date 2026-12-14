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
        self.assertEqual(r['2026-11-02-pubmed.md']['status'], 'n/a')

    def test_objective_fields(self):
        a = self.rows()['alpha-20261101']
        self.assertEqual((a['date'], a['title'], a['n_files'], a['cited_in_state']),
                         ('2026-11-01', 'Alpha', 2, True))
        self.assertTrue(a['has_tests'])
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

    def test_real_repo_catalogue_is_current(self):
        self.assertEqual(M.main(['--check']), 0)


if __name__ == '__main__':
    unittest.main()
