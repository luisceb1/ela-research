# AARS_2 junction support in Newton et al. (2026) lumbar profiles

**15 December 2026 · Aggregate-only record. Exploratory; not a validated finding.** The junction-count table was supplied privately by the Newton et al. authors (Genentech) and is **not** in this repository, nor are per-sample counts. Do not commit it or share per-sample values without the data owners' permission. No message about these results has been sent to anyone.

## Question
In the Newton et al. (doi:10.1186/s44477-025-00013-w) lumbar spinal cord profiles with `STMN2_1` VF = 0, is the published nonzero `AARS_2` VF supported by reads at *both* AARS1 junctions?

## Evidence
Source: private TSV (203 lumbar profiles: 158 ALS, 45 control), five GRCh38 junction counts per profile plus the published `STMN2_1`/`AARS_2` VF and a `STMN2_1` VF = 0 flag. Authors' stated read filters: concordant, uniquely mapped pairs; SGSeq defaults (≥1 base each side of the junction, no minimum count). Junctions: STMN2 chr8:79611214–79616822 and 79611214–79636802; AARS1 chr16:70271972–70272796, 70272882–70276486 and 70271972–70276486.

- The published `AARS_2` VF is reproduced for all 203 rows as mean(j1, j2) / (mean(j1, j2) + j3) over the three AARS1 junctions. Zero mismatches.
- Subset with `STMN2_1` VF = 0: 47 ALS, 44 control. `AARS_2` VF > 0 in 18/47 ALS and 0/44 controls (reproduces the stated observation).
- Of those 18 ALS, **3** have ≥1 read at both AARS_2 junctions and **1** has ≥2 at each. The remaining 15 rest on one junction only.
- Without the `STMN2_1` filter: 92/158 ALS and 1/45 controls have `AARS_2` VF > 0; 56 ALS and 0 controls have ≥1 read at both junctions.

## Interpretation
The case/control asymmetry in detection holds in this table. However, with no minimum-count threshold, most of the low-VF signal in the STMN2-zero subset is single-junction support at counts of 1–3, which does not by itself show that both sides of the AARS1 exon are used. The ≥2-per-junction threshold is mine, set after seeing counts, so it is descriptive only. Co-detection does not show both junctions lie on one molecule. This does not establish an AARS1 cryptic exon, TDP-43 dependence, or any clinical meaning.

## Limitations
Private table, not independently regenerated from reads; read filters unverified here. Post-mortem tissue, not i3N cultures. Depth, RIN and donor structure unavailable. No multiplicity control. The 3/18 figure depends on the count threshold chosen.

## Next experiment
Read-level support in public data: see [pilot plan](../../research/plans/2026-12-15-aars2-junction-pilot.md). Unrelated to, and not a replacement for, the paired-region plan.
