# GSE349169 · Fixed boundary sample

27 December 2026 · Independent exploratory reanalysis by Luis Cebrián Fraile with AI assistance. These estimates are calculations for this project. The original paper describes the experimental design.

## Evidence

We used the first and last million pairs from each of 80 public runs. Four runs per GSM give eight million pairs per sample. Four matched control iPSC lines each provided five conditions in the human motor neuron experiment. The 160 million pairs are 11.86% of all pairs. These fixed positions can bias estimates.

| Line | RP5, control → TARDBP | BEAN1, control → TARDBP | AARS1 AB, control → TARDBP | AARS1 AL / AR, TARDBP |
|---|---:|---:|---:|---:|
| CTRL1 | 27 → 16 | 20 → 15 | 14 → 21 | 1 / 0 |
| CTRL3 | 12 → 19 | 29 → 10 | 22 → 9 | 0 / 0 |
| CTRL4 | 22 → 23 | 24 → 23 | 14 → 13 | 1 / 0 |
| CTRL5 | 24 → 22 | 16 → 11 | 18 → 17 | 1 / 1 |

All controls here are Scramble siRNA. Whole-cell samples have no separate soma or neurite measurements. The paired unit is the cell line. The four runs are technical subdivisions.

### RP5-1090P18.1 (ENSG00000284707)

The predicted increase failed the specified test. With the fixed v50_no_top filter, 85 control pairs versus 80 TARDBP pairs give −5.9%, with only two increases. The first tranche gives 37 versus 50 and the last 48 versus 30. Eleven of 16 sign assignments were at least as large in the predicted direction and 12/16 in absolute value. The published exonic matrix gives +6.0% with median-ratio normalization. It measures a different quantity. No stress arm or independent subcellular comparison is available.

### BEAN1 (ENSG00000166546)

The fixed v50 count fell from 89 to 59 (−33.7%). CTRL3 accounts for 19 of the 30 pairs of difference. Omitting one line at a time gives declines of 18.3–44.6%. Both tranches decline (41.3% and 25.6%). One of 16 within-line sign assignments is as extreme in the predicted direction and two in absolute value. This cannot reach 5% in an exact one-sided test.

| Condition vs Scramble | Pairs | Change | Lines down | Exonic matrix |
|---|---:|---:|---:|---:|
| TARDBP | 59 | −33.7% | 4/4 | −23.3% |
| FUS | 76 | −14.6% | 2/4 | +6.5% |
| SFPQ | 43 | −51.7% | 4/4 | −57.7% |
| Untreated | 79 | −11.2% | 3/4 | −23.4% |

In an additional comparison with untreated cells, TARDBP gives −25.3% in the sequence count and +0.1% in the exonic matrix. A larger decrease with SFPQ and this sensitivity to the control limit selectivity claims. The exonic matrix is from the same material. It sums annotated exonic features, some overlapping, and uses the median of ratios over 491,388 features positive in all samples.

### AARS1, SYNE1 and STMN2

No primary sample reached the 100-pair AARS1 canonical threshold. Three distinct pairs support at least one cryptic edge after TARDBP reduction, zero in Scramble. One CTRL5 pair supports both edges. A post hoc local check found that its two 101-base reads fit the proposed configuration without mismatches, overlap by 34 bases and together cover the 87-base segment. This is one fragment. The local fit does not establish a unique mapping or the full transcript. It cannot establish a group effect.

For SYNE1, all eight primary samples have local support and zero distal D pairs at the fixed 16-base anchor. At 12 bases there is one distal pair in a control. The local/distal comparison remains uninformative. The STMN2 response control increased in all four lines, from a mean S0/(S0+SB) of 0.22% to 71.45%.

## Interpretation and next test

Retain the negative RP5 result. For BEAN1, test matched TARDBP and SFPQ perturbations against both controls in another series before attributing specificity. For AARS1 the next technical test is the [fixed depth extension](PLAN.md). These cultures cannot corroborate a patient subgroup. The biological question of neuronal rescue was not tested.

[Article](https://doi.org/10.1038/s41593-026-02524-5) · [GEO](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE349169) · [ENA](https://www.ebi.ac.uk/ena/browser/view/PRJNA1537506) · [Archived RP5 plan](expression/RP5_protocolo_GSE349169.md) · [Archived three-gene plan](ELA_protocolo_tres_genes.md)
