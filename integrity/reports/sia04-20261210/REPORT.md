# SIA-04 — statistical integrity: Keuss and Ikegami

10 December 2026. Pinned baseline `afa3d197da80f3f17e5affa5be4435417bc15615`. Scope fixed in the preceding user-approved discussion: check the archived Keuss Fig.4d contrasts, multiple-testing corrections, descriptive block statistics and influence checks, plus Ikegami Fig.2c permutation arithmetic and protocol consistency. Acceptance: numerical discrepancy <= 1e-10 for these small-scale archived values; otherwise retain and investigate. No new model fit, permutation execution, source workbook acquisition, inferential endpoint or biological replication. This is a retrospective audit of existing computations.

## Keuss: numerical checks

An independent JavaScript calculation on pinned archived CSVs recalculated two-sided Student t probabilities using a Lanczos log-gamma density normalization and composite Simpson integration (8192 panels from zero to absolute t). For each contrast, check t=estimate/SE, p=2*tail, and each archived 95% interval endpoint against the two-sided tail probability 0.05. Nine contrasts: two primary log1p, two raw-scale sensitivity, three leave-one-block-out, two explicitly post-hoc ASO-Control. Maximum absolute discrepancies: t 1.60e-14, p 1.62e-14, interval endpoint tail probability 1.46e-14. All 9/9 t and p checks and 18/18 endpoint checks pass. Four Holm adjusted values across the two separate fixed two-contrast families agree (max error 1.02e-19). Do not add post-hoc contrasts or leave-one-block-out fits to the original confirmatory family; those are exploratory/influence checks, not new independent tests.

Recomputed counts, means, medians and sample SDs in all nine batch-condition groups from 89 archived observations: all agree (max absolute error <5e-15). The 89 unique worksheet cell addresses confirm distinct recorded entries, not distinct biological cells or independent experiments. No raw-data/model independence inference. Source blocks 3, condition counts 34 control / 30 KD / 25 ASO.

| ASO−KD model | Estimate | 95% pointwise interval | Nominal p |
|---|---:|---|---:|
| Full log1p | 0.474402 | [0.132939, 0.815865] | 0.007036 |
| Omit batch 1 | 0.376607 | [-0.041659, 0.794872] | 0.076625 |
| Omit batch 2 | 0.611197 | [0.218328, 1.004067] | 0.002868 |
| Omit batch 3 | 0.418454 | [-0.026618, 0.863526] | 0.064829 |

All three reduced fits retain positive direction; two intervals include zero. Reduced datasets contain two blocks each, not independent replications. Full primary model W=0.988594; raw-scale sensitivity W=0.836974, below the protocol's 0.90 diagnostic. Failure to reject normality does not validate all assumptions; raw-scale poor residual approximation remains flagged.

The recorded ratio of equal-block mean differences is 0.5857728216688914 (error 4.44e-16); implied weights 0.69190614, 0.06005933, 0.24803453. Block 1 therefore contributes 69.19% of the ratio weight. This does not imply 58.6% clinical recovery, equivalence, or a typical block recovery. Post-hoc ASO-Control nominal p 0.1523435 (log1p) and 0.1154498 (raw) cannot prove equivalence.

## Keuss: protocol and outstanding discrepancy

The v2 plan was recorded before fitting/group summaries but after individual values and published direction were seen. The report retains the historical v1 scale error (pA rather than nA before log1p), strict-v1 gate failure, and exact R environment mismatch. The implemented model remains conditional on the three author-labelled blocks; unverified differentiation/culture/coverslip/cell hierarchy may alter SEs, degrees of freedom and p-values. The published ASO three-star band (p<0.001) is not reproduced by our p=0.007036. No exact author executed model output; do not conclude the paper's p is erroneous. We validated conditional arithmetic given archived estimates, SE and df, not their statistical validity or exact reproduction of the author model. Pointwise intervals are not multiplicity-adjusted simultaneous intervals.

## Ikegami: numerical and protocol checks

The archived group sizes 12+12+11=35. One primary stratified two-sided permutation test, 99,999 draws with 7,824 extreme; plus-one p=(7824+1)/(99999+1)=0.07825. Monte Carlo SE sqrt(p*(1-p)/100000)=0.0008492757944272285, exactly matching the record. Adjusted minus pooled coefficient = -0.25698212177943414, matching the record. Prediction (adjusted coefficient positive and p<0.05) remains false. Marginal 95% bootstrap interval [-0.02341865,0.62758056] includes zero, leave-one-pair-out adjusted estimates 0.19854–0.40677 all positive. No claim of absence of association or subtype effect heterogeneity. No rerun of 99,999 permutations, bootstrap or source observations in this pass; the extreme count and estimates remain inputs, not verified independently.

Known prior protocol deviation retained: the initial source replay's prefixed covariate correlation test was not performed as written; the later between-subtype screening is not a replacement inferential test. Prior integration note explicitly corrects this. The later subtype-conditioned protocol is exploratory on already examined cases with pooled rho and group sizes known. No newly established independence, no exclusion of confounding, no causal explanation.

## Decision

Conditional arithmetic checks pass. No new confirmed numerical error in selected outputs. Existing scale/protocol issues and unresolved nesting are not erased by passing arithmetic. Keep failed Ikegami prediction and Keuss significance discrepancy visible. No further fitting or threshold changes in these closed cycles. Exact workbook rehashes and verification of archived fitted coefficients/SE/df are out of scope. See checks.json for execution results and blob provenance; verify.py is a portable SciPy-based independent cross-check implementation, added for subsequent offline reproduction (not executed in this session). Next possible bounded statistical audit: review Guise/Feneberg/Spiteri/Aly statistical unit and multiplicity declarations on existing records; avoid inferring adjusted p from Boolean BH flags. No new acquisition, spend, contact, merge or website change.
