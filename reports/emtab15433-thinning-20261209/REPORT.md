# E-MTAB-15433 — conditional retained-support robustness

Date: 9 December 2026. **Completed mathematical sensitivity analysis of existing counts, not new biological data or actual FASTQ downsampling.** [Prespecified plan](../../research/plans/2026-12-09-emtab15433-thinning.md), commit 22f22c3373af3d136dde56ba5e52f1a3ad8fbc27; executable [analyze.py](analyze.py), run 48390476433, job 148612622939, executor head 93bc3fe5f5cf68c75a133ce1ee8d76c0fdf6cb95. Seven mathematical tests and input identity, roster, eligibility and original diagnostic checks passed. [64 probability rows](probabilities.csv) transcribed from authenticated run logs. Fixed input matrix blob 0342e0fdd69fa25f754613c9e1482e4351664525 verified by executable. Independent JS recurrence/log-sum calculation agrees with Python summary within 3e-14.

## Results

Expected number of passing KD technical libraries out of eight, conditional on observed eligible group counts and independent Bernoulli group retention:

| Retained fraction | STMN2 cryptic >=20 | UNC13A both edges >=20 (lower bound) | UNC13A both edges >=20 (upper bound) |
|---:|---:|---:|---:|
| 0.25 | approximately 8 | 0 | 0.0001471506372059353 |
| 0.50 | approximately 8 | 0.14572426316647125 | 0.3776581466954667 |
| 0.75 | approximately 8 | 1.606898217001197 | 2.0483188493248186 |
| 1.00 | 8 | 7 | 7 |

Primary prediction met: at half retention every KD library has STMN2 probability greater than the upper bound for both UNC13A edges. At f=0.5 the largest individual UNC13A upper bound is approximately 0.371415 (D2); all other KD upper bounds are less than 0.005. For STMN2, maximum log10 failure probability at f=0.5 is approximately -408.624; reported pass probabilities round to 1, not mathematically certain. All controls have zero probability of reaching 20 under retention because observed cryptic support was below threshold; this does not establish a population false-positive rate. At f=1 the original seven versus eight diagnostic counts are exactly reproduced.

## Interpretation

The fixed diagnostic is far more robust for STMN2 than for the two-edge UNC13A criterion under this conditional retention model. This follows from the observed support distributions and threshold choice; the analysis quantifies rather than independently explains those distributions. It cannot determine whether abundance, splicing production, RNA degradation, mapping or other factors caused the different counts. The criteria are asymmetric (one edge versus two). We retain the original thresholds; no claim that the criterion is optimal, that lowering it improves specificity, or that STMN2 is universally a better biomarker. Each UNC13A edge is reported separately; the joint probability is bounded without assuming independence or summing edges. Sum of probabilities is an expected count, not an observed number, confidence interval or replicate-level statistical test. The retention model operates on fixed post-alignment query groups, not real library preparation, lower-depth sequencing or rerunning the aligner. The sixteen libraries are technical replicates without verified independent biological units. Do not interpret these results as clinical sensitivity, biological response, proof of NMD mediation or treatment evidence.

## Next decision

A genuinely discriminating follow-up requires independent biological preparations, comparable nuclear TDP-43 activity, junction counts with matched assay definitions and adequate UNC13A coverage. A factorial NMD perturbation would help distinguish relative observability from production; source remains pending. Close this mathematical sensitivity calculation without new processing or arbitrary threshold tuning. No costs, contacts, merge or public findings update.