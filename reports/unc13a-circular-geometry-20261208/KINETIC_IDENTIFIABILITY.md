# UNC13A circular/linear kinetics — prospective identifiability note

Date: 9 December 2026. **Mathematical design analysis only; no new biological data, model fit or half-life estimate.** This note refines the existing question in [REPORT.md](REPORT.md) without reopening source acquisition or relaxing its admission gate.

## Problem

The published relative retention of circular and linear RNA after TDP-43 restoration is not sufficient by itself to distinguish differences in degradation from residual synthesis/processing. A biomarker of prior TDP-43 dysfunction needs both separation at comparable current activity and a calibrated, independently validated relationship to history; slower apparent clearance alone is not sufficient.

## Minimal kinetic model and identifiability

For each RNA species separately let X be its abundance on a stable assay-specific scale, with positive recovery baseline X0. In an idealized constant post-restoration interval, assume production p >= 0 and first-order loss k > 0:

    dX/dt = p - k X
    R(t) = X(t)/X0 = a + (1-a) exp(-k t)
    a = p/(k X0)

For a declining trajectory with 0 < R(T) = r < 1 and a constant plateau 0 <= a < r, every admissible a yields

    k = -log((r-a)/(1-a))/T.

One endpoint therefore cannot identify k and residual production separately. The zero-production estimate k0 = -log(r)/T is a lower bound on k within this idealized model, not an observed degradation constant. Correspondingly log(2)/k0 is an upper bound on the model half-life under these assumptions only. Do not apply these bounds to published approximate group means with unresolved calibration, production, preparation pairing and time variation.

For two normalized RNA species with distinct declining retentions rC and rL, choose any q in (0,min(rC,rL)] and set a_i = (r_i-q)/(1-q). Both retentions can be generated with the **same k = -log(q)/T** but different residual production relative to their initial abundances. Hence retention ordering alone need not identify degradation-rate ordering. This is a constructive non-identifiability argument, not evidence that residual synthesis actually explains the observations.

Under the more restrictive constant-production, constant-loss model and a stable common baseline within each assay, two nonzero equally spaced time points with r1=R(delta), r2=R(2 delta) would in noiseless algebra yield:

    q = (r2-r1)/(r1-1)
    a = (r1-q)/(1-q)
    k = -log(q)/delta.

Admissibility requires a finite r1 != 1, 0 < q < 1, and 0 <= a < 1 for the declining regime. Near r1=1 or q=1 the formulas are ill-conditioned. This is structural identifiability in an idealized model, not a practical estimator, proof of constant production, or justification for fitting two noisy group means. Real data require additional time points, controls for model adequacy and uncertainty, independently prepared blocks, and prospectively specified estimators before outcomes are examined. Do not force invalid trajectories into this model or truncate negative inferred production.

## Executed algebra checks

Equivalent JS checks executed on 9 December using eight arbitrary synthetic checks only: four exact forward/inverse cases (q,a) = (0.25,0), (0.25,0.5), (0.7,0.2), (0.95,0.8), tolerance 1e-12; reject flat (1,1), increasing second point (0.8,0.81), and inadmissible plateau (0.6,0.1); one constructive equal-rate/different-retention case. All passed. These inputs are arithmetic fixtures, not experimental or simulated biological results. No source values, fit, confidence interval or mechanism inferred.

## Decision-changing measurement

First require the previously requested Figure 4C values and assay/preparation map. Confirm actual time labels, destructive sampling, non-detection policy and reference stability. To distinguish differential loss from residual production, an additional independent measure of ongoing RNA production or an appropriate validated production-suppressed time course under comparable conditions would be necessary if restoration kinetics are not adequately described by the constant model. Controls must establish current nuclear TDP-43 function and comparable cell state. A matched-current-activity history contrast (recovered versus never depleted, or acute versus prolonged depletion with matched activity) remains distinct from the within-recovery persistence contrast. A production-suppression assay may itself perturb loss or cell state; do not assume interchangeability.

Source request threads checked on 9 December: the three existing NMD, temporal Figure 4C and circular S1/S2 conversations each contained only their sent request, no reply in those threads. No new correspondence or search of unrelated messages. No raw-data acquisition, biological experiment, new spending, merge or publication. Stop pending concrete inputs. This design note is not a claim of novelty of the kinetic equation or an authorization to conduct laboratory work.