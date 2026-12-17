# Detectability proposal: reconciliation with this repository and a first refutation test

**17 December 2026. Zero cost, no reads downloaded, no server, no contact.** Exploratory; nothing here is a validated finding. The research pause recorded in STATE (16 December) is not lifted by this note. Restarting is the owner's decision.

## Input

The owner pasted the conclusions of an external audit run in another assistant (ChatGPT, 17 December 2026). It recommends a "TDP-43 Detectability" project: whether a sample without a detected TDP-43 cryptic event carries enough information to exclude it. Its two attached files (`ELA_auditoria_2026-12-17.md`, `ELA_busqueda_2026-12-17.tsv`) sit in that service's private library. They are **not** in this repository and were not read here. Its literature claims were not re-verified for this note.

## What was checked

| Claim in the external audit | Check here | Result |
|---|---|---|
| Zero-count 95% upper bounds: 25.89 / 13.91 / 5.82 / 2.95 / 0.99 / 0.30 % for n = 10 / 20 / 50 / 100 / 300 / 1000 | `1 - 0.05**(1/n)` | Reproduced exactly. |
| AARS_2: 18/47 ALS vs 0/44 controls (any signal); 3/47 bilateral; 1/47 with ≥2 per side | [AARS_2 report](../aars2-junction-support-20261215/REPORT.md) | Matches the 15 December aggregate record. That record notes the ≥2 threshold was set after seeing counts. |
| Brown, Newton, Dattilo, Kanagawa as the main prior art | STATE, BACKLOG and earlier reports | All four are already cited in this repository. |

## Overlap with earlier decisions

The external audit does not cite these repository decisions, and several of its proposals overlap them.

| External proposal | Earlier decision here |
|---|---|
| 1. Interpreting negative splicing results (detectability) | [11 December originality review](../advance-priority-review-20261210/DETECTABILITY_ORIGINALITY_20261211.md): differential RNA-seq detectability, depth subsampling and aligner sensitivity are prior art (eNeuro 2022 RT-qPCR vs RNA-seq for UNC13A, among others). The broad novelty claim was rejected. |
| 2. Errors from catalogues and counting methods | [16 December pre-tests](../definition-audit-novelty-20261216/PRETESTS.md): closed as a research question. Brown and this repository agree up to a documented −1/+1 coordinate convention, so there is no disagreement to expose. |
| 3. Artefacts from selecting STMN2-negative samples | Not tested before. This is the one proposal with a specific decision it would change (below). |
| Panel / classifier | [Panel closure](../tdp43-panel-cross-context-20261216/REPORT.md) and [cryptic-panel novelty](../cryptic-panel-novelty-20261216/REPORT.md): the external audit agrees with abandoning it. |
| circRNA memory | [Dattilo reading](../dattilo-2026-reading-20261216/NOTE.md): collaborator-dependent. The external audit agrees. |

This project already reports per-sample bounds for zeros. On 16 December the UNC13A zeros were bounded below 18.7 / 11.5 / 25.0 % (Poisson). So the bound itself is not new here either. What the external audit adds is a candidate **narrowed claim**: a per-sample exclusion (abstention) rule for TDP-43 events, calibrated against external truth and compared across methods. Whether that narrowed claim is original is **not established**: the 11 December search did not target it, and the external search log could not be read here.

## Evidence: what our own zeros can exclude

`bounds.py` reads the committed [junction_counts.tsv](../aars1-realread-20261216/junction_counts.tsv) (sha256 `c285bea1…c459b`) and computes exact one-sided Clopper–Pearson 95 % upper bounds. Informative reads = signal + competing junction; for AARS1 and UNC13A the signal is the floor of the mean of the two cryptic edges. Output: [bounds.tsv](bounds.tsv).

| Library | Role | STMN2 obs / upper 95 % | AARS1 obs / upper | UNC13A obs / upper |
|---|---|---|---|---|
| SRR12165711 | ALS positive anchor | 19.2 % / 22.7 % | 3.0 % / 5.1 % | 0 % / 20.6 % |
| SRR12165782 | Control negative anchor | 0 % / **0.97 %** | 0 % / 1.21 % | 0 % / 12.2 % |
| SRR12167460 | ALS, STMN2-zero candidate | 0 % / **1.56 %** | 0.4 % / 1.89 % | 0 % / 28.3 % |

The UNC13A bounds are binomial on cryptic vs skip reads. They differ from the 16 December Poisson figures, which used a different convention. Both say the same thing: UNC13A cannot be tested at this depth.

**Interpretation (exploratory).** At ~35–50 M reads the STMN2 zero is informative compared with the positive anchor (bound ≤1.6 % against 19 %). It is **not** informative at the scale of the AARS1 signal in the same library (0.4 %, bound 1.9 %). So in SRR12167460, "AARS1 present, STMN2 absent" is compatible with both events at about 1 %. The STMN2-zero label does not show that AARS1 marks donors that STMN2 misses. This is one library. All reads are treated as independent, which duplicates and degradation violate, so the real uncertainty is larger.

## Pre-registered next test (fixed before any target data are seen)

**Question.** In the Newton/Genentech lumbar table, are the STMN2-zero calls behind 18/47 informative enough to support calling AARS_2 signal STMN2-independent?

**Method.** [stmn2_zero_informativeness.py](stmn2_zero_informativeness.py). (1) Calibrate *k* = median(STMN2 fraction / AARS1 fraction) over ALS profiles where both are detected; at least 10 such profiles are required, or the test is not admissible. (2) For each ALS profile with STMN2 cryptic = 0 and AARS1 > 0, the STMN2 zero counts as informative if its zero-count upper bound is below *k* × that profile's AARS1 fraction.

**Prediction and failure criterion.** If more than half of those profiles are informative, the complementarity reading survives this test. Otherwise, 18/47 is compatible with STMN2 under-sampling, and "AARS1 detects ALS samples that STMN2 misses" is dropped. The disease association (any AARS1 signal in ALS vs controls) is not tested here and would stay open either way.

**Controls.** The script was checked on two synthetic tables built to give each verdict: shallow STMN2 zeros gave 0/18 informative, deep zeros gave 18/18. Synthetic tables validate the code only, not biology.

**Limits.** *k* assumes the two events scale together across donors, which is untested. Detection in co-detected profiles is itself selected for depth. The table is private, so results stay aggregate-only.

**Data handling.** The private TSV is not in this repository and must not be committed. The script prints aggregate counts only. It needs the owner to run it locally, or to place the file in this session under the data owners' terms. The 15 December record says per-sample values need the data owners' permission to be shared. The owner should confirm that sending the table to the external assistant was within those terms; that is their call, not this note's.

## Result — run by the owner locally, 17 December 2026

Aggregate output pasted by the owner (no per-sample values left their machine):

| Quantity | Value |
|---|---:|
| Co-detected ALS profiles used for calibration | 74 (minimum 10: admissible) |
| Median STMN2 / AARS1 fraction ratio, *k* | 6.291 |
| ALS profiles with STMN2 cryptic = 0 and AARS1 > 0 | 18 (matches the published 18/47) |
| Of which the STMN2 zero is informative | **8** |

**Pre-registered verdict: 8/18 (44 %) is not more than half, so the complementarity reading is dropped.** The data do not show that AARS1 marks ALS donors that STMN2 misses. For 10 of the 18, the STMN2 zero cannot exclude the STMN2 fraction expected from their AARS1 signal.

**Not changed.** The case/control asymmetry (any AARS1 signal 18/47 vs 0/44 in this subset; 92/158 vs 1/45 overall) is not tested here and stays open as a co-marker observation.

**Caveats.** The result is close to the threshold: 2 more informative zeros would have flipped it, so it is a weak negative, not a strong one. *k* rests on profiles selected for detection, and the bound treats reads as independent. Both make zeros look *more* informative than they are, so they bias towards the survival outcome that did not occur. GitHub's raw-file cache served the owner the previous script revision: its output lacks the `group_counts` line. The two revisions differ only in decimal parsing and that line, and the run completed, so the counts were integers and the numbers are unaffected. The 47-profile denominator was not re-printed in this run.

## Decisions for the owner

1. Lift the pause for this work stream, or keep it.
2. Run the pre-registered AARS1/STMN2 test (zero cost, about 1 minute, needs the private TSV).
3. Before any "TDP-43 Detectability" development, run a bounded novelty check on the **narrowed** per-sample abstention claim. This repository requires that gate first, as for the 16 December routes. Without it, the 11 December rejection stands.

## Next experiment

Item 2 is done: AARS1 is kept as a co-marker only, not as a complement to STMN2. Item 3, the bounded novelty check on the narrowed per-sample abstention claim, is the next gate before any detectability development.
