# MATR3 splicing-loss context screen: positive control passes, discovery is confounded by neural identity — 15 December 2026

## Question

Can a panel of MATR3-repressed cassette exons be used, in the manner of TDP-43 cryptic exons, to flag public RNA-seq samples whose transcriptome resembles MATR3 nuclear loss of function — and does any such context, in particular ALS brain, show a MATR3-loss signature on these exons?

This is the first query execution of the pre-registered screen in
`research/plans/2026-12-15-ptbp1-matr3-context-screen.md`. Owner approval to run the
MATR3-only arm was given on 15 December 2026. The analysis uses only public Snaptron/recount3
junction data (srav3h = SRA human, gtexv2 = GTEx; both hg38). Zero spend.

## Panel and coordinate method

The frozen MATR3 panel (`research/plans/ptbp1-matr3-panel/events_matr3_hg19.tsv`) holds ten
MATR3-repressed cassette exons taken from Coelho et al. 2015 (HeLa MATR3 knockdown), lifted
hg19→hg38 with UCSC liftOver. Coelho's coordinates are the cassette **exon** interval; Snaptron
junctions are **intron**-based. For each exon the three defining junctions were resolved from the
gtexv2 region query (coordinate-driven, not count-driven): the skip junction anchors
`[skip_start, skip_end]`; the upstream inclusion junction shares `skip_start` and ends just below
the cassette; the downstream inclusion junction shares `skip_end` and starts just above it.
Per-sample PSI = mean(up, down) / (mean(up, down) + skip), computed only where the denominator
coverage ≥ 20 reads. Scripts and frozen coordinates: `research/plans/ptbp1-matr3-panel/screen/`.

Of the ten exons, eight resolved to a clean junction triplet; NEDD9 and PNPLA8 did not (lifted
exon boundary did not match a dominant inclusion junction — alternative-splicing context). See
`panel_results.tsv`.

## Evidence

### Gate 1 — specificity (GTEx background)

Three exons failed the pre-registered requirement that the exon be repressed (low inclusion) at
baseline, so that an elevation is detectable:

- **ST7** median PSI 0.76, **KIAA1712** median 0.88 — constitutively included in normal tissue;
  dropped (no headroom).
- **DDAH1** — triplet mis-formed (its downstream "inclusion" junction spans 135 kb to a distant
  exon); dropped.
- **C7orf44** — median 0.14 but p90 0.80 and 38% of samples > 0.5 (bimodal); kept but flagged.

Four exons are the clean operational reporters (GTEx median PSI / p90):
**SETD5** 0.19 / 0.41, **ZBTB38** 0.24 / 0.38, **PLEKHA3** 0.05 / 0.18, **PIGX** 0.02 / 0.12.

### Gate 2 — positive control (MATR3 depletion). PASSES.

MATR3 depletion raised inclusion of the reporters in every system with coverage, matching the
pre-registered direction, and replicated across three independent perturbation systems found in
srav3h (`poscontrol_results.tsv`; Δ = knockdown − control, mean PSI):

| reporter | HeLa siRNA (E-MTAB-6204, nuclear) | ENCODE HepG2 shRNA | ENCODE K562 shRNA |
|---|---|---|---|
| SETD5 | +0.71 | +0.56 | +0.42 |
| ZBTB38 | +0.21 | (no cov.) | +0.23 |
| PLEKHA3 | (low cov.) | +0.28 | +0.16 |
| PIGX | (low cov.) | (no cov.) | +0.28 |

SETD5 is the strongest and only reporter elevated in all three systems. All measurable deltas are
positive. Cytoplasmic HeLa libraries (E-MTAB-6204) lacked junction coverage (denominator 5–13 < 20)
and returned no value — a library-depth limitation, not a null. The panel therefore detects MATR3
loss of function as elevated cassette-exon inclusion in controlled knockdown.

### Gate 3 — discovery sweep (srav3h, 316,449 samples, 3,884 studies)

Ranking studies by the number of reporters whose study-median PSI exceeds the GTEx p90
(`discovery_top30.tsv`, MATR3-perturbation studies excluded) returns an almost pure **neural /
brain-tissue** signal. The top studies are, in order, ALS brain (SRP056477, c9orf72 and sporadic
ALS), brain-transcriptome dysregulation (SRP033725), caudate nucleus (SRP191427), DLPFC development
(SRP045638), retina (SRP110159), and a long run of post-mortem cortex, Huntington, autism and iPSC-
neuron studies. SETD5, PLEKHA3 and PIGX drive the signal; ZBTB38 does not track it.

### Gate 4 — ALS-specific test, controlling for neural identity (SRP056477 / Prudencio 2015, GSE67196). NULL.

Within the top-ranked ALS study, comparing ALS (sporadic + c9orf72) against healthy donors **in the
same tissue** removes the neural-identity confound (`als_contrast.json`). There is no consistent
ALS elevation:

- Frontal cortex: SETD5 +0.27 (healthy n=1, uninterpretable, MWU p=0.32); PLEKHA3 −0.03; PIGX −0.07.
- Cerebellum: SETD5 +0.08 (p=0.35); ZBTB38 +0.08 (p=0.48); PLEKHA3 −0.07; PIGX −0.10 (p=0.045, ALS
  **lower** — opposite to the prediction).

No reporter shows the predicted ALS-specific increase surviving direction and the small sample size.

### Gate 5 — orthogonal test: MATR3 overexpression and the ALS mutant F115C (SRP132715, H4 neuroglioma)

Added after the owner approved a follow-up (15 December 2026). SRP132715 overexpresses MATR3-YFP
(wild-type and the ALS/distal-myopathy mutant F115C) in H4 neuroglioma cells, with YFP and
untransfected controls, 3 replicates each (`f115c_results.tsv`). Two independent predictions:

- **Direction (third, orthogonal confirmation).** For MATR3-repressed exons, adding MATR3 should
  *lower* inclusion — the opposite of knockdown. Wild-type MATR3-YFP overexpression reduced PSI vs
  YFP control for every clean reporter with headroom: SETD5 −0.056, ZBTB38 −0.074, PLEKHA3 −0.041
  (PIGX already at the ~0 floor), and the flagged C7orf44 −0.25. This confirms the panel's direction
  a third way, complementing the three knockdown systems in Gate 2.
- **F115C loss of function — not supported.** If F115C abolished MATR3's splicing-repression
  activity, F115C overexpression should repress *less* than wild-type (F115C PSI > WT). It does not:
  F115C − WT is −0.002 (SETD5), −0.003 (ZBTB38), +0.017 (PLEKHA3), +0.010 (PIGX) — no difference on
  the clean reporters. The only hint of reduced repression is C7orf44 (+0.11), the flagged, variable
  exon at n=2. On this cassette-exon readout the F115C mutant retains wild-type-like repressor
  activity.

## Interpretation

The panel is a validated reporter of MATR3 loss of function **in cell-line knockdown**: depletion
reproducibly de-represses these cassette exons, replicated across HeLa, HepG2 and K562 (Gate 2),
and wild-type overexpression represses them further (Gate 5) — the direction is confirmed four ways.

On the ALS mutation, the data give a falsifiable negative: **F115C does not behave as a splicing-
repression loss-of-function** on this panel (Gate 5). This is consistent with F115C being a
relatively mild MATR3 mutation whose pathogenicity is attributed more to protein interaction,
localization and aggregation than to a clean splicing defect; it does not test those other
functions.

It is **not** usable as a blind context flag in public data. The dominant axis of variation across
SRA for these exons is neural versus non-neural tissue identity (Gate 3): these exons are part of
the neuronal splicing program and are included in brain regardless of MATR3 status. This is the
same confound the pre-registration recorded for PTBP1 (physiological PTBP1 down-regulation in
neurons), now shown to apply to the MATR3 panel empirically.

When neural identity is controlled by an ALS-versus-healthy contrast within one tissue (Gate 4),
the MATR3-loss signature is **absent** in this ALS brain dataset. This is a clean negative for the
hypothesis that these exons report MATR3 loss of function in ALS brain.

## Limitations

- Negative result ≠ evidence of absence. Gate 4 is one dataset (Prudencio 2015), with small per-
  group n (healthy frontal cortex n=1) and modest junction depth; MATR3-mutant ALS is rare and this
  cohort is c9orf72/sporadic, not MATR3-linked.
- PSI uses a denominator-coverage floor of 20 reads; low-coverage samples are dropped, not imputed.
- The positive control's cytoplasmic HeLa arm had insufficient coverage; the nuclear arm carries it.
- Coordinate triplets were resolved against GTEx junction structure; two exons (NEDD9, PNPLA8) could
  not be resolved and were excluded, and DDAH1 was excluded for a mis-formed triplet.
- The srav3h sample-metadata snapshot (1.1 GB) is not committed; see `DATA_PROVENANCE.txt` to
  reproduce the rail_id → study/condition mapping.
- An association between these exons and neural identity is not causal evidence about MATR3.

## Next experiment

1. Reframe the panel as a MATR3-activity reporter **within matched perturbation designs**, not as a
   blind tissue flag. Done for SRP132715 (MATR3 overexpression / F115C, Gate 5); extend to any
   other MATR3-mutant RNA-seq with matched controls as it appears. A deeper F115C test would need a
   panel member with more dynamic range above the ~0 PSI floor, or endogenous (not overexpression)
   F115C-knock-in data.
2. For ALS specifically, test MATR3-linked ALS/distal-myopathy tissue if any public RNA-seq exists,
   rather than c9orf72/sporadic cortex.
3. Build a neural-identity covariate (a PTBP1-target or microexon index) so that any future tissue
   screen can regress out neuronal splicing before attributing elevation to MATR3.
4. The PTBP1 arm of the pre-registration remains blocked on inaccessible event supplements and is
   unaffected by this result.
