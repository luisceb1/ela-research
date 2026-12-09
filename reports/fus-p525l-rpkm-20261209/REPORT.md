# De Santis GSE94888 — FUS-P525L expression contrast

9 December 2026. **Completed descriptive reanalysis; prespecified directional prediction not met.** Neither inferential refutation nor mechanistic validation.

## Source and execution

[Prospective plan](../../research/plans/2026-12-09-fus-p525l-rpkm.md). [GEO GSE94888](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE94888); De Santis et al. [10.1016/j.stemcr.2017.09.004](https://doi.org/10.1016/j.stemcr.2017.09.004). Exact pinned GSE94888_rpkm_FUS_WT_P525L.txt.gz, 757988 bytes SHA-256 dc8d130383a20fd7ce852eba173e7eb5cbf890cafc8d387b76f8c2de6abf5c8e. Earlier runs 48380672946 and 48381172796 failed header parsing before outcomes. Exact whitespace parser amendment c08604f7760abd67bf7a619da3c32b7c290332fc and executor 2d615ba83fd50815732f2d9026ee24823ec3d48c. [Run 48381492327](https://github.com/luisceb1/ela-research/actions/runs/48381492327), job 148580409542 completed success, 19:04:35 UTC; six arithmetic/parser checks passed, 14289 data rows, three unique target rows, six exact named sample columns. All 18 selected measurements finite and positive. No imputation, sample exclusions, other target calculation or p-values. [Values](values.csv) transcribed programmatically from authenticated logs; no independent source redownload. Independent arithmetic cross-check from the logs using natural logarithms and exp reproduced three ratios to within 8e-16.

## Results

| Gene | WT geometric mean RPKM | P525L geometric mean RPKM | Mutant/WT | log2 ratio |
|---|---:|---:|---:|---:|
| REST | 1.2971276827 | 1.0881472150 | 0.8388898252 | -0.2534467468 |
| UNC13A | 18.5463527292 | 19.5421559985 | 1.0536926739 | 0.0754541436 |
| STMN2 | 1781.7201539882 | 1764.0739635347 | 0.9900959809 | -0.0143597066 |

REST -16.111%, UNC13A +5.369%, STMN2 -0.990%. Both primary directions oppose the prediction; the contextual STMN2 difference is small, not an equivalence or null test. Ranges overlap for all genes; n=3 values per group, no verified pairing, precision or inferential claims. RPKMs are not counts or direct readouts of REST protein, nuclear activity, cryptic splicing, UNC13A protein or neuronal function.

## Cross-model interpretation

Watanabe et al. 2025 ([DOI](https://doi.org/10.1038/s44318-025-00506-0), Fig. 7A,B and RT-qPCR/iMN methods) report higher REST and lower UNC13A in heterozygous FUS-P525L/+ induced motor neurons. WT and mutant are distinct named lines; an isogenic match is not established by that methods description. RNA assayed day 14 after Sendai-vector LHX3/NGN2/ISL1 induction, ACTB-normalized qPCR (not the GAPDH reference for their SH-SY5Y experiments). De Santis uses an engineered homozygous FUS-P525L isogenic model, Hb9::GFP sorting and day 12+7 harvest, bulk RNA-seq RPKM. These are different backgrounds/designs, allele dosage, maturation protocols and assays; time labels not directly comparable. No single factor identified as the cause. The new result challenges a blanket generalization of the directional RNA pattern, not the causal REST intervention result of Fig. 4H or the original Fig. 7 observations. Do not select only supportive studies. No patient-level data used.

## Closure

Do not repeat or retune this contrast. A concrete next informative endpoint is UNC13A protein in the related De Santis proteomics study (2020, PMC7366621), subject to verifying target presence, culture-only source and sample/model provenance. This would assess cross-assay consistency in the related model, not independent genetic replication or sample-wise correlation unless matched preparations established. No new acquisition authorized by this closure. Next full offline tests on executor head were in progress at initial review. No spend, contact, merge or public findings update.

## Public reading companion — 9 December 2026

![Descriptive mutant/WT geometric mean RPKM changes: REST −16.11%, UNC13A +5.37%, STMN2 −0.99%](directional-contrast.svg)

**Español:** Resultado negativo respecto de la predicción exploratoria, no refutación inferencial del mecanismo. En GSE94888, tres bibliotecas por condición, REST disminuye un 16,11% y UNC13A aumenta un 5,37%; ambas direcciones son contrarias a lo previsto. STMN2 cambia −0,99%. No se ha establecido emparejamiento, significación ni efecto sobre proteína. Por separado, nuestro reanálisis de la figura 4H de Watanabe cuantifica los cocientes de respuestas relativas a dos siREST (175,98 y 196,04); la baja expresión basal de UNC13A en FUS-KO explica gran parte de esas magnitudes. No son cocientes de eficacia terapéutica. El modelo FUS-P525L homocigoto no equivale a FUS-KO y los protocolos y escalas no se combinan. La exportación de Garone no aporta coincidencias exactas para los identificadores fijados de REST, UNC13A y STMN2; no se puede estimar un contraste proteico.

**English:** Negative result with respect to the exploratory prediction, not inferential refutation of the mechanism. In GSE94888, three libraries per condition, REST decreases by 16.11% and UNC13A increases by 5.37%; both directions oppose the prediction. STMN2 changes by −0.99%. Pairing, significance and protein effects are not established. Separately, our reanalysis of Watanabe Fig. 4H quantifies ratios of fold responses to two siREST reagents (175.98 and 196.04); the low FUS-KO UNC13A baseline drives much of their magnitude. These are not ratios of therapeutic efficacy. Homozygous FUS-P525L is not equivalent to FUS-KO and protocols/scales are not pooled. Garone's export provides no exact matches to the prespecified REST, UNC13A and STMN2 identifiers; no protein contrast can be estimated.

- [GSE94888 observations](values.csv) and [executed calculation](../../.github/workflows/fus-p525l-rpkm-whitespace.yml).
- [Watanabe Fig. 4H reanalysis](../rest-unc13a-fig4h-20261209/REPORT.md), [observations](../rest-unc13a-fig4h-20261209/values.csv) and [executed calculation](../../.github/workflows/rest-unc13a-fig4h-schema.yml).
- [Garone final protein-coverage audit](../fus-p525l-protein-table-20261209/FINAL_COVERAGE.md). This supersedes the earlier prospective proteomics decision above and corrects the attribution: the 2020 protein study is Garone et al., not De Santis et al. Missing exact matches do not establish biological absence or no change.

Publication note: the owner authorized this bilingual summary and companion visualization on 9 December 2026. No new analysis, acquisition or mechanistic validation in this editorial update.
