# E-MTAB-15433 workflow archive

The [completion report](../../reports/emtab15433-metadata-intake-20261126/FINAL_REPORT.md)
covers the sixteen-library run. The nine provisioning workflows, nine branch-specific
regression workflows and three input preflights here are unchanged snapshots from
[a87cf5e](https://github.com/luisceb1/ela-research/tree/a87cf5eba0172f8c337a4fbd84c8a5eb3f770cee/.github/workflows).
GitHub Actions discovers workflows under .github/workflows only. Moving the snapshots
here retires the launch-file push triggers on the new revision. Historical branches
and existing runs keep their original definitions.

The general offline test matrix discovers the E-MTAB and PRJDB tests on pull requests
and main. The metadata and thinning workflows stay active. No launch manifest, resource
cleanup workflow, study input or result has moved.

For an offline check from the repository root, run

```sh
python -m py_compile infrastructure/hetzner/emtab15433_*.py
python -m unittest discover -s tests -p 'test_emtab15433_*.py'
python -m unittest discover -s tests -p 'test_prjdb19918_pilot.py'
(cd reproduction/emtab15433-workflows && sha256sum -c SHA256SUMS)
```

Use the linked commit for historical paths. The original launch workflows can incur
cloud charges. They are retained for review and are unnecessary for offline checks.
