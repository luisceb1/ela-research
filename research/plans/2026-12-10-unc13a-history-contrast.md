# Can circUNC13A distinguish prior TDP-43 depletion after recovery?

**10 December 2026 · Prospective collaboration brief.** Analysis requires eligible preparation-level data and agreement on the assay and decision margins. This brief records a proposed study design.

## Originality correction — 10 December 2026

Dattilo et al. already propose a temporal footprint in their Discussion ([page 11](https://pmc.ncbi.nlm.nih.gov/articles/PMC13596441/pdf/#page=11)). The broad historical-readout idea is prior art. This brief proposes an empirical validation extension; exact experimental novelty remains unconfirmed. The [originality and feasibility review](../../reports/advance-priority-review-20261210/REPORT.md) supersedes any broader conceptual-originality interpretation. No eligible matched-history dataset is currently admitted.

## The comparison

At a single prespecified checkpoint, **24 hours after restoration begins**, compare human neuronal cultures recovering from a documented period of TDP-43 depletion with age-matched sister cultures from the same independent differentiation that were never depleted. Both arms should undergo comparable handling. Assign and process both arms within each preparation and batch. Collect nuclear TDP-43 abundance and an independent TDP-43 functional readout, plus circUNC13A and the linear UNC13A cryptic transcript, in both arms. Verify prior depletion on matched material. Continuous depletion, if available, serves as an assay control. The proposed endpoint is specific to this model, perturbation and checkpoint.

**Prediction.** Recovered cultures retain a higher calibrated circular signal, and adding circUNC13A to the linear signal improves discrimination of the two histories in independent preparations. A positive result could reflect prior RNA accumulation, residual production or a persistent cellular response to the perturbation. An orthogonal perturbation would be needed to test whether the signal generalizes beyond this protocol. The analysis would not estimate a degradation rate or establish a clinical biomarker.

## What makes the data eligible?

- **Comparable current TDP-43.** At the checkpoint, separately establish equivalence for nuclear abundance and for a functional readout independent of both UNC13A endpoints. Use pilot-calibrated tolerances and require the paired 90% confidence interval for each arm difference to lie within its tolerance. Inspect pair-level balance for systematic residual differences. Fix tolerances, acceptable attrition and current-activity QC before target outcomes are available. An unresolved equivalence check leaves the history comparison indeterminate.
- **Traceable measurements.** Confirm the circular back-splice and linear cryptic event with the source assay map. Use the same within-assay calibration across histories, with reference stability, assay specificity and the non-detection rule documented. Retain detection flags and quantify censoring by arm. Preserve preparation, batch, arm, time and technical-repeat identifiers. A differentiation provides one pair. Repeated wells or aliquots help measure that pair.
- **Separate validation.** Use independent development and validation preparations with both histories represented within each collection batch. Freeze feature scaling, score fitting, handling of censored values and exclusions on development material and assay controls. Size validation for precision around the decision margin using pilot variability and the number of independent clusters, before opening validation RNA outcomes.

## One primary decision

Fit two prespecified, regularized paired logistic scores in development data. The baseline uses the calibrated linear signal. The second score adds the calibrated circular signal, with its coefficient constrained to the predicted positive direction. Fix model and tuning rules before development and freeze the scores before validation. Check sensitivity to residual measured TDP-43 differences by adding the same current-activity readouts to both scores in a prespecified secondary analysis.

For each held-out pair, take the score of the recovered arm minus the score of the never-depleted arm, `d`. Its loss is `log(1 + exp(-d))`. The primary estimate is the mean within-pair loss of the baseline minus that of the second score, in natural-log units. Positive values favor the circular measurement. Calculate a paired 95% confidence interval that respects independent preparation and batch clustering. Report all exclusions, the unadjusted circular difference for each pair and its mean on the calibrated log scale.

| Outcome | Decision |
|---|---|
| The lower confidence bound exceeds the agreed minimum improvement, with a positive mean paired circular difference and comparable current TDP-43 | Advance to independent validation with an orthogonal perturbation. |
| The upper bound is below the minimum improvement and assay and recovery checks pass | Deprioritize the circular measurement for this comparison. |
| The interval spans the minimum, or recovery, assay, or independent-unit checks fail | Record the result as indeterminate. |

**Working margin for collaborator review.** An improvement of 0.05 natural-log units per pair corresponds to about a 5% relative increase in the geometric mean probability assigned to the correct ordering. Agree or revise this decision margin before examining RNA outcomes. It is an operational choice and carries no clinical interpretation.

## What the existing sources can answer

Dattilo Figure 4C reports relative persistence during recovery. Its published three-replicate summary would need a source table and preparation map even for a replicate-level persistence check. It does not establish a matched never-depleted arm with equivalent current nuclear TDP-43. Zhu's reported circular RNA stability motivates this study. Its existing decay comparison cannot supply the matched history contrast. [Dattilo et al., Figure 4C](https://pmc.ncbi.nlm.nih.gov/articles/PMC13596441/pdf/#page=1) · [Zhu et al.](https://pubmed.ncbi.nlm.nih.gov/42780048/) · [Prior evidence and limitations](../../reports/unc13a-circular-geometry-20261208/KINETIC_IDENTIFIABILITY.md)

The minimum useful intake is a source table or sample manifest identifying both histories, their preparation-level pairing, the fixed checkpoint, measurements of nuclear abundance and function, and both assay results with detection flags. A recovery-only table can inform assay feasibility and persistence. The existing Dattilo and Zhu request threads contained no reply when checked on 10 December.
