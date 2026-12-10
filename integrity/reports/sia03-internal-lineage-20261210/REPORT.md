# SIA-03 extension — selected internal evidence lineage

10 December 2026. Baseline `f4d0113e58f98a961aeeea8037497e4a3133707a`. Six preselected source clusters, 15 report/result records; not an exhaustive project census. Count distinct technical identifiers within four RNA-seq source datasets, not independent donors or cultures. Keuss and Ikegami observations are not added to library counts. No fresh raw data, new fits, or biological replication.

## Results

| Source cluster | Selected records | Distinct reported units | Dependency |
|---|---:|---|---|
| GSE252892 | 5 | 6 GSM libraries | UNC13A pilot and initial STMN2 use same two; four added; local and other-host replay reuse material |
| PRJDB19918 | 1 | 2 measured runs | Low cryptic support; no independent culture map |
| GSE304550 | 2 | 16 runs | 8/8 initial runs included in full factorial set; eight additional |
| E-MTAB-15433 | 4 | 16 runs | 2 then 4 cumulative then 16; conditional sensitivity reuses final count matrix |
| Keuss Fig.4d | 1 | 89 source observations, three blocks | Same published source data; conditional model, nesting unresolved |
| Ikegami Fig.2c | 2 | 35 original cases | Same 35 paired cases; original and subtype-adjusted correlation |

Executed identifier intersection checks: GSE252892 2/2 UNC13A GSMs in six-library STMN2 table; GSE304550 8/8 initial runs in final 16; E-MTAB-15433 initial 2/2 and cumulative four 4/4 in final matrix. Across these four selected RNA-seq datasets there are 40 distinct technical library identifiers represented (GSM for Zeng and run accessions for the others); this is not 40 independent biological samples. The two other clusters are heterogeneous units and not added. No claim that these four deposits exhaust project evidence. The 15 report records are deliberately selected, not a count of all reports or all original discoveries. The final matrix includes STMN2 and UNC13A on the same libraries, not separate sample sets.

## Interpretation and priority

STMN2 has strong descriptive support in two distinct deposited perturbation sources (GSE252892 and E-MTAB-15433), with unresolved preparation-level independence. Its repeat runs provide technical reproducibility, not additional cohorts. UNC13A low-support pilots in GSE252892 and PRJDB19918 are not negative biological replications; E-MTAB-15433 detects both edges in seven of eight KD libraries at the fixed threshold. GSE304550's UNC13A/PFKP factorial observation depends on one study and a non-equivalent denominator; additional arms improve within-study evidence, not external confirmation. Keuss and Ikegami reanalyses remain single-source; the latter's fixed prediction failed. No therapeutic efficacy or novel validated mechanism.

## Method and limits

The curated graph is in lineage.csv; parent-child reuse relationships in edges.csv. Identifier intersections calculated from pinned repository tables and JSON in this session; checks.json records results and exact blob identifiers. No donor-level linking, no cross-deposit sample hash comparison, no raw replay, no fresh model fit. Distinct accessions cannot prove independent biological preparations. No automated full-corpus inference. Remaining work: extend to other source clusters (TARGET ALS, proteomics, FUS/REST and older datasets) only under explicit bounded scope, or proceed to SIA-04 focused statistical integrity. No merge, website changes, expense or contact.
