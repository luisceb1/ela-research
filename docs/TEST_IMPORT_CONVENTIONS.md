# Test import conventions

Why many files under `tests/` start with a `sys.path.insert(...)` line, and why they are left as they are.

## Facts (measured on `main` at `29b25b4`, 15 Dec 2026)
- The suite uses `unittest` only. No test imports pytest, and the repository has no `conftest.py`, `pytest.ini` or `pyproject.toml`; a `conftest.py` would never be read.
- 84 of the files in `tests/` insert a path. Most (roughly 70) insert `scripts/` so that modules can be imported by bare name (`import recover_ctrl_read`); the rest insert the repository root, `infrastructure/hetzner` or a path taken from `sys.argv`.
- `scripts/run_offline_tests.py` inserts only the repository root, so it does not replace the `scripts/` inserts.
- `scripts/` and `tests/` are not packages (no `__init__.py`).

## Three ways tests are run in this repository
1. `python scripts/run_offline_tests.py` (CI, `.github/workflows/tests.yml`).
2. `python -m unittest tests.<module>` from the root (several `scientific-integrity-*` workflows).
3. `python -m unittest discover -s tests` (cited by about 65 reports as their reproduction command). 103 test files can also be run directly with `python tests/test_x.py`.

The per-file insert makes every test file work in all of these modes. A shared helper module (`import _paths`) would break mode 2, and removing the lines would break modes 2 and 3 and direct execution.

## Decision
Keep the per-file inserts. They are inelegant but uniform and self-sufficient, and no result or reproduction command depends on changing them.

## If this is revisited
- Option: set `PYTHONPATH=.:scripts` in CI and delete the inserts. Local runs and the reproduction commands in existing reports would then need the same variable. Do it in a separate PR, and compare the full suite against the baseline first.
- Baseline measured in a sandbox without numpy/scipy/pysam: 1,468 tests discovered, 18 errors, 150 skipped. The errors are missing dependencies; CI installs them. Re-measure before comparing.
- New test files should keep following the existing pattern (insert at the top, before the project imports).

This note describes the current state; it is not a validation of any test or result.
