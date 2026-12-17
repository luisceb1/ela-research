# Pre-specified question — novelty check for a per-sample abstention rule on TDP-43 cryptic events
*Written before any search, 17 December 2026*

## Candidate route

The narrowed form of the external "TDP-43 Detectability" proposal. Its broad form (differential RNA-seq
detectability, depth subsampling, aligner sensitivity) was rejected as prior art on 11 December
([review](../advance-priority-review-20261210/DETECTABILITY_ORIGINALITY_20261211.md)).

The narrowed claim: a **per-sample decision rule** that, for a named TDP-43 cryptic event (STMN2,
UNC13A, others) in one RNA-seq library, returns *detected*, *excluded above fraction f*, or
*abstain* (not enough informative reads). The rule is **calibrated against external truth**
(titrated TDP-43 knockdown, synthetic spike-ins or orthogonal assay) and **compared across
quantification methods**.

Motivation: in this repository the STMN2 zero in an ALS library excluded only fractions above 1.56 %.
On 17 December a pre-registered test found that 10 of 18 STMN2-zero calls were not informative
at the scale needed.

## Question

Has a study already published a per-sample limit-of-detection, exclusion bound or abstention rule
for TDP-43 cryptic events, calibrated against external truth?

Components:
- (a) **per-sample** (not per-group or per-cohort) uncertainty or limit of detection for a TDP-43
  cryptic event, explicitly used to qualify negative calls;
- (b) **external calibration**: the bound or rule is checked against known truth (titration,
  spike-ins, RT-qPCR or other orthogonal assay);
- (c) **cross-method comparison** of that per-sample call (two or more aligners or quantifiers).

## Decision rule, fixed before searching

- If (a) and (b) are published for TDP-43 cryptic events → **not novel**. Record it and stop; do not
  write code.
- If only (a), or (a) and (c), is published → **partly novel**. The residual gap must be stated
  precisely with its enabling input (named dataset with external truth) before any code.
- If none is published → the route **survives** to a pre-registration, gated by a feasibility check
  that a dataset with external truth is retrievable at zero cost.
- General per-sample uncertainty methods for splicing that are not specific to TDP-43 (MAJIQ,
  FRASER, rMATS, LeafCutter confidence intervals and the like) are recorded as **adjacent prior
  art**. They narrow what can be claimed but do not close the route on their own. Their effect on
  the verdict is stated explicitly.
- **Value test, fixed now:** even if novel, the route is not worth pursuing if a closed-form
  binomial bound (the rule in `../detectability-reconciliation-20261217/bounds.py`) already gives
  the answer, with nothing to calibrate. That outcome is recorded as "novel but trivial".

## Not decided here

Feasibility, and whether an outside laboratory would use it. No code, data download or contact
follows from this check.
