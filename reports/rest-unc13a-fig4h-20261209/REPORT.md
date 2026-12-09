# Watanabe Figure 4H — bounded FUS × REST descriptive replay

Date: 9 December 2026. **Completed descriptive reanalysis of published observations; confirmatory gate not admitted.** No independent biological replication, no causal mediation estimate, and no clinical inference.

## Evidence and provenance

Primary source: Watanabe et al., *ALS-associated RNA-binding proteins promote UNC13A transcription through REST downregulation*, EMBO J (2025), [DOI 10.1038/s44318-025-00506-0](https://doi.org/10.1038/s44318-025-00506-0), [full text](https://link.springer.com/article/10.1038/s44318-025-00506-0), Figure 4H. The paper already reports that depletion of REST increases UNC13A RNA to similar levels across tested cell lines; this mechanism and rescue observation are not our discovery.

[Prospective plan](../../research/plans/2026-12-08-rest-unc13a-source-gate.md), descriptive amendment commit c21408aad43edc9bcf7833b99f0419f6bc7e0078 before outcome access, executor commit 7ad7b8bff4b30446cf58845b85e3c278bf0f82a4. [Run 48373746066](https://github.com/luisceb1/ela-research/actions/runs/48373746066), job 148552733308, success at 2026-12-09 18:26:12 UTC. Three arithmetic controls passed. Publisher ZIP 50,880 bytes, SHA-256 2335dc13b91299fec1e3d3e6c09e6fe84b3346d5e622332f04fbd1d7c57405fb; exact member Figure 4/Fig4H/Fig4H.xlsx, 10,140 bytes, SHA-256 2e5922b933e6d6ac4526d279a8fb265e1a0df170cefd8f04d93b9aa18ee2c452. [Exact selected values](values.csv) copied from authenticated run logs with source cell addresses, not a separately downloaded workbook. All 18 values present, finite and strictly positive; no exclusions or imputation. Generic column headings replicate1–3 do not establish matched blocks. A7/A8 have original labels MATR4-KO-si#1 and MATR5-KO-si#2; not corrected or analyzed.

## Results

Geometric means (published relative RT-qPCR units):

| Group | Control | siREST #1 | siREST #2 |
|---|---:|---:|---:|
| WT | 0.9886683784 | 2.3126633135 | 2.0078047621 |
| FUS-KO | 0.0061797822 | 2.5438608756 | 2.4603165700 |

| Reagent | WT fold | FUS-KO fold | I (log2) | Ratio of fold responses |
|---|---:|---:|---:|---:|
| 1 | 2.3391699017 | 411.6424790017 | 7.4592514038 | 175.9780162626 |
| 2 | 2.0308172143 | 398.1235065491 | 7.6150118510 | 196.0410339971 |

Both reagents concordant on the prespecified descriptive contrast; shared controls and same cell-line model prevent treating them as independent validations. Independent arithmetic cross-check used the 18 logged values, natural logarithms and exp instead of log2 and exponentiation base 2; all six group means matched to within 5e-16 and both response ratios within 2e-13 (floating-point differences). This verifies calculation, not raw Ct or biological provenance.

## Interpretation and boundaries

The very large ratio of responses is largely driven by the very low FUS-KO baseline. For interpretive context only (post hoc, not a new primary endpoint), the FUS-KO/WT control geometric-mean ratio is 0.0062506118 (0.6251%, conditional on a common cross-line scale); corresponding treated FUS-KO/WT ratios are 1.0999702641 and 1.2253763993. A 176–196-fold interaction does NOT mean 176–196 times the treated RNA abundance, 176–196-fold superior therapeutic efficacy, or proven mediation. All FUS-KO control values are positive (0.0042408682–0.0117923992); proximity to a detection floor is unresolved, not demonstrated. Raw Ct, reference stability, assay-specific calibrator, censoring, independently prepared units and arm-specific REST reduction are not established. No pairing by spreadsheet column, no P values, intervals or equivalence claim. WT and FUS-KO are SH-SY5Y cell-line models, not mature motor neurons or independent donor cohorts.

## Next discriminating test

The paper itself reports increased REST and reduced UNC13A RNA in FUS P525L/+ induced motor neurons (Fig. 7A,B), without the matched REST intervention of Fig. 4H. This already-known directional result does not independently validate the intervention interaction; one WT line and one mutant line do not establish a general genotype effect. Fig. 7 also includes human tissue measurements and is not acquired under current scope. Do not equate loss of FUS with mutation-associated toxicity, or infer a combined TDP-43/REST effect from this experiment.

Close Fig. 4H descriptive work. Next source gate: an independent culture-only motor-neuron study with FUS dysfunction and matched REST perturbation/control, UNC13A measurements, verified independent units and compatible normalization. If unavailable, a bounded independent FUS-perturbation transcriptomic source may support only directional REST/UNC13A association, not the intervention interaction or mediation; any separate endpoint must be prespecified. No repeat retrieval or threshold sweep. No spend, contact, merge or findings catalog update. Latest full offline tests on executor head still in progress at initial review; check separately.
