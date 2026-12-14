# Replaying the fixed analyses

## Conditional retention

The [study plan](../plans/2026-12-09-emtab15433-thinning.md) fixes the threshold,
matrix, roster and fractions in [the experiment configuration](emtab15433-retention.json).
The [historical entry point](../../reports/emtab15433-thinning-20261209/analyze.py)
checks its digest and the source blob before computing any outputs. It preserves
the original CSV column names. A new experiment should supply its own field
mapping and parameters to [retained_rows](../../scripts/retained_support.py)
and use a separate output directory. The two-edge bounds make no independence
assumption between edges.

## Paired STMN2

The composition, RIN and within-region scripts import the same immutable
[paired design](../../scripts/stmn2_paired_design.py). Metadata checks live in
[paired QC](../../scripts/stmn2_paired_qc.py), and the numerical methods live
in [rank associations](../../scripts/rank_associations.py). The original
commands and report paths still apply. The synthetic fixture exercises ties,
adjustment and leave-one-out summaries without loading participant records.

## Offline checks

Run from the repository root with the pinned test dependencies installed.

```sh
python -m unittest discover -s tests -p test_retained_support.py
python -m unittest discover -s tests -p 'test_stmn2_*.py'
```

The first suite writes to a temporary directory and compares all 64 published rows.
The paired fixture checks numerical agreement within the study tolerance of 1e-10.
This is software regression coverage. The paired source tables were not reanalysed.
