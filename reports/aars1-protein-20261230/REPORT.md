# AARS1 after TDP-43 depletion | what the protein signal can resolve

30 December 2026 · Exploratory reanalysis of published tables · Individual AARS1 screen closed

AARS1 abundance fell in two neuronal proteomics studies. The measured decrease does not identify a protein carrying the 87-base cryptic exon or establish a change in enzyme activity. We tested whether requiring a fall in abundance would retain two reported examples of cryptic peptides. **It would exclude HDGFL2.** Keep peptide evidence separate from abundance when selecting follow-up targets.

## Evidence for AARS1

The exon at GRCh38 chr16:70272796–70272882 (minus strand) is [already described by Wilkins et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC7616720/). In the [GSE349169 whole-cell reanalysis](../../reproduction/gse349169/REPORT.md), each of four TARDBP siRNA lines had support for both edges. Five pair records spanned both edges in three lines. The planned four-line effect was withheld because one library had 99 of the required 100 canonical pairs. The [lumbar cord comparison](../detectability-reconciliation-20261217/REPORT.md) did not support using AARS1 to identify additional STMN2-negative cases.

In [Seddighi et al., tables S1C and S1D](https://pmc.ncbi.nlm.nih.gov/articles/PMC11325748/), the AARS1 RNA estimate is −11.61% (adjusted p = 0.594), versus −31.96% for protein P49588. The difference between the two log2 changes is −0.377. A Wald interval using the RNA standard error alone spans approximately −31.74% to +14.47%. We lack a joint test of the difference. Separate significance calls cannot establish post-transcriptional loss.

| Published table comparison | RNA change | Protein change | Protein minus RNA, log2 |
|---|---:|---:|---:|
| AARS1 | −11.61% | −31.96% | −0.377 |
| WARS1 | −36.32% | −29.63% | +0.144 |
| AKAP12 | +3.16% | −23.46% | −0.431 |
| DNM1 | −21.31% | −32.05% | −0.212 |
| TUBB4B | −6.11% | −89.49% | −3.160 |

Only AARS1 had a negative difference in the selected 20-protein synthetase panel. In the 4,888 other comparable genes, 569 had an equally or more negative difference. Among 179 other genes matched within a factor of two for baseMean and peptide count and ±0.25 log2 for RNA change, two reached each cutoff. Only TUBB4B reached both. Removing the RNA-change filter with the same factor left 27/302 for the difference and 6/302 for both. The two criteria share the protein term, and conditioning on RNA also affects the difference. These post hoc ranks are descriptive. The TUBB4B decrease did not recur at that magnitude in the other study (−6.36% and +1.71%).

These S1 results are aggregate readouts from CSV copies of the published tables, supplied to the project. The publisher workbook was not independently retrieved or byte-matched in this run. The [optional R check](s1_table_audit.R) documents the exact filters and expected counts. The raw workspace data, private files and workspace-only results are excluded.

## Four-protein comparison

We used the [open Trautwig et al. v2 supplement](https://pmc.ncbi.nlm.nih.gov/articles/PMC12157639.2/), tables 10 and 11. The [journal article](https://doi.org/10.1016/j.celrep.2026.117142) is a later version. We did not assume that its final supplement was identical. Four biological cultures per condition were measured at two gradients. The five-minute table supplies sample averages across technical runs. KD is TDP-43 depletion and CTL is the control. The protein rows do not resolve isoforms.

| Protein | KD vs CTL, 30 min | KD vs CTL, 5 min | Cryptic-labelled row, 30 min / 5 min |
|---|---:|---:|---|
| AARS1 | −27.24% | −32.97% | Unassessed / unassessed |
| WARS1 | −27.46% | −28.43% | Unassessed / unassessed |
| DNM1 | −40.78% | −31.18% | Higher in KD / higher in KD |
| HDGFL2 | +28.48% | +30.73% | Unassessed / higher in KD |

For each reported cryptic row above, all four KD values exceeded all four controls in the supplied matrix. The HDGFL2 group counts once. Missing labels provide no evidence for absence. The authors imputed missing values. We could not distinguish observed from imputed intensities or verify fragment identity from these tables. WARS1 is a comparator without an assumed negative label.

The [comparison rule](PLAN.md) was fixed after seeing prior summaries and before computing the joint omission check. It required a decrease in both gradients and in each of 16 ways of dropping one culture from each arm. DNM1 met the rule. HDGFL2 increased even in the least positive subset (+19.81% at 30 min and +21.18% at 5 min). Trautwig et al. report cryptic peptides for both proteins. Seddighi et al. also report orthogonal evidence for HDGFL2. Requiring a decrease therefore fails even in this selected panel. A change in the ordinary row cannot assign the cryptic sequence.

## Sensitivity and interpretation

- TARDBP fell by 90.38% and 87.82%. AARS1 and WARS1 had the two largest decreases among the 20 selected family members at each gradient. This is a retrospective family comparison.
- A different comparison changes the picture. Among other exact gene–protein keys in Trautwig table 6 with abundance data, 50/125 at 30 min and 22/94 at 5 min fell at least as much as AARS1. Restricting to the same 94 keys yields 36/94 and 22/94. Membership in table 6 does not prove exon inclusion in these samples.
- For AARS1 the recalculated two-sided equal-variance t tests give BH-adjusted values of 0.0567 and 0.00141 across all 7,392 and 5,408 rows, respectively. The 30-minute result agrees with table 13. At five minutes the sample-level calculation differs from table 12 (reported BH 3.42 × 10⁻⁸). We retained four sample means per arm and did not infer the original test design from the discrepancy.
- Both studies used a WTC11 background and day-17 neurons. Material overlap cannot be ruled out. Neither gradients nor omission subsets supply new biological replicates. The results cannot support a clinical claim, a causal link to the exon, or a mechanism of loss.

## Next discriminating test

Prioritize evidence of sequence-specific observability. Before interpreting a missing AARS1 peptide, verify whether the actual search database included the relevant junction sequence and whether any measured peptide distinguishes it from known isoforms. Use DNM1 and HDGFL2 as positive examples for the same acquisition and search settings. If the sequence was missing, the evidence is ambiguous or the positive controls fail, stop at unassessed. A causal analysis would additionally need matched RNA and protein, measurements of exon inclusion and a design that isolates the event.

[Replay and source record](README.md) · [Protein effects](results/ordinary.tsv) · [Label audit](results/labels.tsv) · [Decision](results/decision.tsv) · [Reference sets](results/context.tsv) · [Family](results/family.tsv)
