# Five-gene TDP-43 panel: cross-context evidence and recovery audit

**16 December 2026 — exploratory computational results and documentary evidence; cycle paused.** No new raw-read alignment, wet-lab work, clinical claim or independent biological validation. This report consolidates five completed local analyses; it does not rerun them. Group-level summaries and exact coordinate contracts are retained; patient-level metadata, private correspondent material and large input matrices are not redistributed.

## Evidence decisions

- **STMN2:** strong positive reference in the examined human cell perturbation and spinal-cord data; known biology, not a discovery of a new target.
- **KALRN:** strong junction-level response to experimental CA treatment under two gapmers in one human neuronal model; incomplete return to baseline, not demonstrated protein/functional recovery or patient validation.
- **RAP1GAP:** perturbation-responsive in that culture; weak, singleton-dominated cervical ALS contrast in NYGC, not replicated in lumbar cord. The second boundary remains unresolved.
- **SYT7:** probable label inversion in extracted preprint probe text, corrected for analysis using MANE and qPCR geometry; both candidate edges respond to depletion in culture. Final original assay labels still need checking.
- **UNC13A:** residual junction-use response differs from STMN2 under CA; true persistence after restored nuclear TDP-43 in human neurons remains untested. Circular UNC13A is already documented in this repository, not a new discovery here.

All introns use GRCh38, one-based inclusive coordinates, exact chromosome/strand/start/end. C/(C+N) is an edge-specific competitive read-count proxy, **not PSI, an absolute RNA amount, a phased molecule or a functional endpoint**. Both-edge support is not proof that both junctions occur in one molecule. No treatment or biomarker recommendation.

## 1. Guo source lineage and timing

[Preprint DOI 10.1101/2025.08.28.672801](https://pmc.ncbi.nlm.nih.gov/articles/PMC12424808/) (PMID 40949955, 2 September 2025) and [journal DOI 10.1126/scitranslmed.aeb8517](https://pubmed.ncbi.nlm.nih.gov/42234776/) (PMID 42234776, 3 June 2026) are the same publication lineage: reciprocal NLM UpdateOf/UpdateIn and identical titles. The final abstract describes partial effects for individual splice interventions and near-complete mitigation of synaptic deficit for combined targeting in the cellular model. The preprint's four targets are UNC13A, KALRN, RAP1GAP and SYT7; KCNQ2 is a separate finding. Preprint Figure 4E/F: initial treatment day 20, shRNA day 21, subsequent treatment day 27, MEA day 28. This is not a documented post-deficit intervention in the same functional unit. The final full methods and supplement were not accessible/verified; no timing reclassification. The [bounded six isolated UNC13A intervention timing review](../unc13a-intervention-timing-20261110/REPORT.md) remains 0/6 meeting its post-measured-deficit documentation rule; not a universal absence claim. GSE126542 is part of GSE126543 and is a source reused in related analyses, not a new independent cohort.

## 2. Coordinate and GTEx detectability audit

The 14-edge contract is in [targets.json](targets.json). Original preprint probe labels were transcribed from extracted text, not visually checked against the final supplement. STMN2 strand corrected from minus to plus using reference/GT-AG geometry. For KALRN the normal qPCR reverse primer, rather than a fully aligning normal probe, supports the canonical junction; the second edge is predicted from the 163-nt cassette (Ma et al., [Nature 2022](https://doi.org/10.1038/s41586-022-04424-7)). RAP1GAP has one assay-compatible cryptic boundary, not a resolved cassette. For SYT7, chr11:61547309–61551383 (minus) is MANE Select (ENST00000539008.6 / NM_001365809.2) and matches the normal reverse primer. The two candidate cryptic edges delimit a 91-nt cassette, compatible with Ma. One cryptic forward primer did not map under the tested rules; full amplicon not established. The corrected SYT7 map was a separately frozen diagnostic after the initial GTEx query and before the subsequent NYGC and perturbation comparisons; do not infer an error by the authors from an extracted-text discrepancy.

GTEx v8/recount3 Snaptron gtexv2 (all libraries, not stratified by tissue or donor, no healthy-specific comparison). Canonical read threshold N≥30, cryptic support C≥2:

| Gene/edge | Eligible libraries | C≥2 | Notes |
|---|---:|---:|---|
| RAP1GAP assay | 7607 | 2601 | Median proxy 0.1946%; among positives 1.5385% |
| STMN2 assay | 3490 | 138 | Correct plus strand |
| KALRN assay / predicted | 21 | 1 / 2 | Both 1 |
| UNC13A long / short / common | 707 | 18 / 0 / 0 | No bilateral support |
| SYT7 corrected two edges | 615 | 3 / 3 | Both 0 |

These are library-level detectability observations, not prevalence or specificity. Response hashes and counts in the original [frozen aggregate](gtex_initial_aggregate.json) (SYT7 labels superseded) and [corrected SYT7 diagnostic](gtex_syt7_diagnostic.json). Reference sources: Guo supplementary tables 2/4, [Ma et al.](https://doi.org/10.1038/s41586-022-04424-7), [Brown et al. preprint Table S1](https://doi.org/10.1101/2021.04.02.438170), UCSC and NCBI annotation. Exact local matches do not establish genome-wide sequence uniqueness.

## 3. NYGC human tissue: filtered catalogue versus full recount3

The original filtered LeafCutter matrix (282,523 rows × 1718 linked libraries) omitted exact RAP1GAP targets. Missing rows are not biological zeros. An initial Snaptron namespace mismatch was rejected, not treated as absence. A direct scan of public recount3 SRP270799/PRJNA644618 recovered 14/14 edges: 12,653,421 rows × 2256 columns, 616,432,091 MatrixMarket entries, 12,540 selected entries; exact dimensions, integer fields, complete gzip stream and nnz verified. 1345 runs linked to 1087 complete libraries from 321 donor labels; uncertain/unmatched libraries excluded. Same-cohort overlap with LeafCutter: STMN2 ratio Spearman 0.993022 among 958 libraries with N≥30 in both. This is cross-processing QC, **not independent biological replication**.

Unit: donor-region; N≥30 primary, N+C≥30 and N≥10 sensitivity; bootstrap 10,000 draws seed 20261216 and two-sided Mann–Whitney. Comparisons are unadjusted for covariates, with coverage selection; age/RIN differ, PMI incomplete. C≥2 and Fisher support checks are descriptive, not confirmatory. ALS/control group means and eligible denominator counts:

| Edge / region | Eligible ALS/control | Mean proxy ALS/control (%) | C≥2 ALS/control |
|---|---:|---:|---:|
| STMN2 cervical | 103/29 | 4.5027 / 0.0064 | 57/0 |
| STMN2 lumbar | 109/35 | 5.145 / 0 | 73/0 |
| RAP1GAP cervical | 64/25 | 0.2991 / 0 | 1/0 |
| RAP1GAP lumbar | 78/29 | 0.2059 / 0.1633 | See aggregate |
| UNC13A common cervical | 5/2 | 0.6452 / 0 (insufficient) | 0/0 |
| SYT7 corrected cervical | 1/2 | 0 / 0 (insufficient) | 0/0 |
| KALRN cervical | 0/0 | Not evaluable | Not evaluable |

RAP1GAP cervical: 12 cryptic reads, ten singletons and one double-supported donor; mean difference +0.2991 percentage points (bootstrap 95% CI 0.1301–0.4992), nominal MW p=0.02870; Fisher C≥2 p=1. Lumbar difference +0.0426 pp (CI −0.1950–0.2574), p=0.84282. Eligibility in cervical ALS/control 41.8%/64.1%. No secondary RAP1GAP contrast survives exploratory BH; nominal cervical result does not establish a biomarker. STMN2 cervical difference +4.4963 pp (CI 3.3027–5.8034); still same study. Joint five-gene cervical eligibility 0/0; reduced STMN2/RAP1GAP/UNC13A 5/2 below frozen gate of 30 per group. **No classifier fit, no AUROC**, and no implication of biological failure. Full public-safe [aggregate](nygc_aggregate.json) omits age/RIN/PMI summaries and uses the original study row role names (SYT7 inverted original names explicitly compensated by its ratio mapping).

## 4. Human neuronal perturbation and partial splice correction (Roche)

[GSE245513](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE245513), SRP466639/PRJNA1028630, Wang et al. [preprint](https://doi.org/10.1101/2023.12.21.572777) (peer-reviewed version not verified). Human iPSC-derived glutamatergic cells: 21 libraries, three per condition: untreated, Gapmer A/B, each with CA 1/5 µM. Same modality, donor independence/pairing unverified. CA is experimental splice correction, not measured restoration of TDP-43 protein. All 14 rows recovered from 1,987,003 × 21 matrix; 8,171,284 entries, 270 selected; independent Python scan verified 294 cells. Official normalized supplement QC supports four canonical junctions (Spearman 0.941/0.959/0.965/0.833 for RAP1GAP/KALRN/UNC13A/STMN2); no independent cryptic-edge validation.

Group-mean percentages at N+C≥30 with all three eligible; * denotes sensitivity N+C≥10 (not the primary result). Full group tables and denominators in [Roche aggregates](roche_aggregate.json).

| Edge | Control | A | A+1 | A+5 | B | B+1 | B+5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| STMN2 assay | 0.02 | 65.60 | 18.49 | 6.90 | 79.60 | 23.13 | 7.40 |
| KALRN assay | 0 | 81.44* | 11.62 | 7.30 | 95.54 | 26.14 | 3.99 |
| KALRN predicted | 1.13 | 85.48 | 21.34 | 14.51 | 96.06 | 23.08 | 12.12 |
| RAP1GAP assay | 0 | 30.65 | 20.75 | 21.98 | 27.12* | 32.95 | 25.05 |
| SYT7 assay | 0* | 71.41 | 56.59 | 53.84* | 91.38 | 84.36* | 64.81* |
| SYT7 other | 0* | 80.80 | 62.33 | 54.45* | 92.48 | 88.48 | 64.16* |
| UNC13A common | 0 | 58.43 | 46.47 | 49.28 | 69.15 | 86.11 | 72.40 |
| UNC13A short | 0 | 61.29 | 44.17 | 47.01 | 67.22 | 85.52 | 72.84 |
| UNC13A long | 0 | 29.47 | 11.79 | 20.01 | 42.47* | 54.04* | 40.83* |

All five principal edges have C≥2 in all six depleted libraries. RAP1GAP total 97 cryptic reads in depletion versus zero in controls: culture response despite weak tissue support; no second-edge phasing. STMN2 and both KALRN edges have stronger correction; KALRN second edge also has four control reads. SYT7 canonical coverage limits primary comparisons. UNC13A common/short proxy increases under B+CA compared with B alone, which does not prove absolute cryptic RNA increased. No confirmatory p-values, no causal mediation, no therapy evidence.

## 5. Actual TDP-43 re-expression and recovery: limits

No verified public human neuronal RNA-seq series with baseline, loss and restoration phases was admitted in this bounded search. Different designs below must not be conflated.

**HeLaM:** Roczniak-Ferguson & Ferguson, [GSE136366](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE136366), [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC6749094/), SRP219885. Three KO and three stable WT re-expression libraries; no non-KO baseline or recovery time, not neurons. 480,157 × 6 matrix, 1,533,025 entries, six of 14 exact rows; independent reader confirmed all 36 selected cells. Group sums (KO → re-expression):

| Edge | Cryptic reads | Canonical reads |
|---|---:|---:|
| RAP1GAP | 8 → 0 | 24 → 77 |
| SYT7 assay | 9 → 0 | 5 → 2 |
| SYT7 other | 16 → 0 | 5 → 2 |
| UNC13A common | 0 → 0 | 0 → 4 |

STMN2/KALRN rows absent. No group contrast has all three libraries per group eligible at N+C≥30 or sensitivity ≥10. No group ratio inference or claim of rescue. FPKM (expression only) RAP1GAP 2.477→4.851, SYT7 3.234→1.328, STMN2 0→0, NUP188 positive QC 6.19-fold. Reduced expression confounds SYT7. [Group aggregates](hela_aggregate.json).

**Mouse rNLS8:** Luan et al. [DOI 10.1186/s40478-025-02150-5](https://doi.org/10.1186/s40478-025-02150-5), PRJNA1298393/SRP606244. Bulk cortex at onset (two weeks of pathological transgene expression) and recovery (six weeks after suppression), four mice per phase/group with matched controls. Not longitudinal sampling of the same neurons, and not a direct measure of nuclear TDP-43 restoration. Author supplement DEG and DEU tables extracted, not refitted. Significant DEU rows (q<0.05, already filtered) total 1227→199. No phase-by-genotype interaction tested.

| Ortholog | Expression change (%) onset/recovery | Significant DEU bins onset/recovery |
|---|---:|---:|
| Stmn2 | −26.42 / +4.93 | 0 / 0 |
| Unc13a | −21.15 / −9.32 | 1 / 1 |
| Rap1gap | −3.42 / −6.87 | 2 / 0 |
| Syt7 | +3.03 / −2.08 | 1 / 0 |
| Kalrn | −25.42 / −9.06 | 9 / 0 |

Recovery expression q>0.63 for all five. Unc13a bins differ between phases (E050 onset log2 effect +1.74267, q=0.04780; E059 recovery −0.60195, q=0.01188); no identical bin across phases. No human event coordinate transfer; disappearance from the significant-row list is not equivalence or rescue. [Author table extracts](mouse_aggregate.json).

**Related evidence:** Dattilo et al. [preprint](https://pmc.ncbi.nlm.nih.gov/articles/PMC13596441/) report approximately 40% linear versus 80% circular cryptic UNC13A remaining after 24 h recovery in their qPCR model. Already covered in [the repository circular-geometry report](../unc13a-circular-geometry-20261208/REPORT.md); not our RNA-seq result, not a fitted half-life, not evidence of pathogenicity. Xie et al. [preprint](https://pmc.ncbi.nlm.nih.gov/articles/PMC12026901/) describe HEK293 knockdown/replacement; no verified public RNA-seq recovery accession admitted, data available by request was not requested. No new outreach.

## 6. Reproduction and restart gates

[Source manifest](sources.tsv) records verified public compressed-input URLs and hashes; GTEx response hashes in its aggregate files. [Exact targets](targets.json), [row maps](row_maps.json), and [scanner](scan_mm.c) retain the extraction contract; row indices are study-specific. [Methods](METHODS.md) explains the retained scripts, original thresholds and local replay limitations. Private human metadata and restricted/correspondent data are excluded. A new complete NYGC reproduction still needs the exact lawful source metadata and independently authorised handling; public counts alone cannot reproduce the donor-region link. No biological data are embedded in scripts.

If resumed: (1) confirm final Guo supplement and assay mapping, including second RAP1GAP boundary; (2) admit an adequately covered independent human neuronal loss/re-expression time series with documented nuclear protein/localisation and independent units; (3) compare matched-history conditions and separate linear and circular UNC13A with explicit phase/production controls (see [existing history plan](../../research/plans/2026-12-10-unc13a-history-contrast.md)); (4) verify junction specificity and adequate coverage in independent tissue, not another fit of the same NYGC donors. No classifier, new compute launch or scientific outreach scheduled. No changes to the earlier AARS_2 private-source aggregate record; its limitations remain in [its own report](../aars2-junction-support-20261215/REPORT.md).

**Status:** exploratory results retained (including failures); no independent human neuron recovery proof, validated novel biomarker, therapeutic target or clinical efficacy. Work paused at the owner's request.
