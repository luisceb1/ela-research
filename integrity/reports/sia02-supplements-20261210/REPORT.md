# SIA-02 — bounded supplement verification outcome

10 December 2026. Executed commit `feec951ce6afcf681df84f00928f1350a4f26c38`. [Run 48523069762](https://github.com/luisceb1/ela-research/actions/runs/48523069762), job 149070579516. Overall workflow failure is retained: two of three predeclared candidate requests returned HTTP 404. One corrected workbook passed the hash and target-row checks. Artifact upload succeeded ([evidence](https://github.com/luisceb1/ela-research/actions/runs/48523069762/artifacts/16392204826)); GitHub-reported SHA-256 digest `ce60d9cded4afb29e83cc7445deeefdced67cbdb28b7a9b5a8279772879e2e8d`, expires 2027-01-09. The reduced JSON is extracted from job logs; artifact ZIP not independently downloaded/rehashed.

## Aly: source-version and target-row reconciliation

Official [correction](https://link.springer.com/article/10.1007/s00401-023-02630-9), explicitly linking the replacement workbook. Retrieved 3,381,691 bytes. SHA-256 `e62a5e1eef95393a31bb78413b49cc929d1d72e8629a3782b3f7398295285bbe` exactly matches the hash previously recorded in [SPITERI_ALY](../../../reports/cross-study-proteomics-audit-20261126/SPITERI_ALY.md). RAW and Normalized rows 3431, 4747, 5270 confirm exact accession and gene. Cached Normalized O/P ratios and separate volcano p/q values match the previous report at its displayed precision.

| Gene | Accession | Normalized row | sALS change % | C9 change % | sALS q | C9 q |
|---|---|---:|---:|---:|---:|---:|
| PFKP | Q01813 | 3431 | 2.88506 | 1.63104 | 0.39111 | 0.865338 |
| STMN2 | Q93045 | 4747 | 16.34993 | 8.96765 | 0.098275 | 0.228461 |
| UNC13A | Q9UPW8 | 5270 | -48.72194 | -29.27045 | 0.040951 | 0.101823 |

C003 Aly component and C008 source-version/target-cell verification now pass. No evidence that the superseded workbook contaminated these six reported ratios or the selected q values. This does not independently reconstruct normalization, author model or experimental units. Pooled technical reporter signals do not support donor-level significance. Retain all scientific limitations.

## Guise: unresolved source access, independently verified protein identities

The two candidate PMC attachment paths media-6.xlsx and media-7.xlsx each returned HTTP 404. No worksheet was inspected. The exact final-publication attachment route and sheet identity remain to be resolved; 404 is not evidence that the supplements are unavailable globally. No retry or route sweep under the frozen plan.

- Q01813 = PFKP: https://www.uniprot.org/uniprot/Q01813
- P52815 = MRPL12: https://www.uniprot.org/uniprotkb/P52815/entry
- P02686 = MBP: https://www.uniprot.org/uniprot/P02686-1
- Guise final article: https://pmc.ncbi.nlm.nih.gov/articles/PMC10926001/ . The stratified study reports 25 motor neurons from each of three ALS donors. The earlier project-reported row mismatches, adjusted p>1 and per-donor count definitions are still unverified in newly retrieved Guise source bytes. Do not assign fault to authors or invalidate the separate fold-change result based on these candidates.

## Decision

Partial completion. No new confirmed numerical error in the checked Aly results. Guise supplement gate remains open; next useful input is an exact official final-publication attachment link or a user-supplied original workbook, not another guessed URL. No raw-data processing, statistical refit, paid infrastructure, contact, merge or website change. Source workbooks were deleted by runner after inspection; retained evidence is limited to target summaries and retrieval receipts. No scientific clearance of either study.
