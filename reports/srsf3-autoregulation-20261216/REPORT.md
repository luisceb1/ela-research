# TDP-43 loss does not detectably alter SRSF3 autoregulation in ENCODE knockdown lines — 16 December 2026

**Pre-registered, executed, negative.** Public Snaptron junction counts only: no reads downloaded, no
server, no spend, no outreach, no personal data. Plan committed before any test contrast was
computed: [pre-registration](../../research/plans/2026-12-16-srsf3-autoregulation-tdp43.md).
Scripts, frozen coordinates and hashes: `research/plans/srsf3-autoregulation/screen/`
([provenance](../../research/plans/srsf3-autoregulation/screen/DATA_PROVENANCE.txt),
[SHA256SUMS](../../research/plans/srsf3-autoregulation/screen/SHA256SUMS)).

## Question

Sinha et al. 2025 (PMID 40715064) reported that SRSF3 knockdown *increases* TDP-43 cryptic exons.
The reverse direction — does TDP-43 loss change SRSF3's own autoregulation — was unoccupied in a
10-query PubMed check (0 hits for SRSF3 with cryptic splicing, 0 with STMN2/UNC13A/HDGFL2, 0 with
postmortem brain or cord). If it held, the relationship would be a feedback loop rather than a
one-way modifier effect.

SRSF3 autoregulates by including a poison exon that routes its own transcript to NMD. Poison-exon
inclusion is therefore a junction-level readout of SRSF3 autoregulatory activity, measurable in the
same libraries as TDP-43 cryptic exons.

## Evidence

**Frozen reporter.** SRSF3 poison exon `chr6:36,599,821-36,600,276` (456 bp), present in NR_036610.2
and absent from NM_003017.5 (NCBI Gene 6428, GRCh38.p14). Its three junctions were verified against
the live index before use — all annotated, plus-strand, GT/AG, observed in 192,000–237,000 srav3h
samples — and are measurable in 1,157 of 1,159 ENCODE libraries.

**P1, reporter responds: PASSES.** SRSF3 shRNA in HepG2 drops poison-exon PSI from a control median
of 0.1598 (n = 49) to **0.0355 and 0.0301** — 0.22x and 0.19x the median, both at the 0th percentile
of the control distribution and far outside its central 95% [0.0935, 0.3466]. The reporter responds
to SRSF3 perturbation, in the direction expected for positive autoregulation.

**Knockdown-efficacy control: passes in K562 only.** The pre-specified rule (largest control →
knockdown gain among unannotated junctions in the HDGFL2 locus) selected
`chr19:4,494,476-4,497,957`, which is **not cryptic-like**: it is present in 41 of 49 HepG2 controls
and *decreases* in K562 knockdown. **This is a deviation from the plan and is reported as such.**
The junctions ranked 2nd and 4th form a coherent cryptic exon — `chr19:4,491,836-4,492,014` and
`chr19:4,492,153-4,493,702`, implying a 138 bp cryptic exon at `chr19:4,492,015-4,492,152`, against
the annotated skipping junction `chr19:4,491,836-4,493,702` — and that pair was used instead:

| Arm | n | Libraries with any cryptic read | Summed up / down / skip |
|---|---|---|---|
| K562 TARDBP knockdown | 6 | **3** | 28 / 21 / 213 |
| K562 non-specific control | 58 | 3 | 4 / 0 / 1,426 |
| HepG2 TARDBP knockdown | 2 | **0** | 0 / 0 / 13 |
| HepG2 non-specific control | 49 | 2 | 1 / 1 / 1,505 |

Two K562 libraries carry it robustly (71740: 13/6 reads; 71741: 14/14), one marginally (71380: 1/1),
three not at all. **In HepG2 there is no cryptic induction at all**, so by failure criterion 2 the
HepG2 arm does not demonstrate TDP-43 loss of function and its main-test result is not interpretable.

**P2, main test: FAILS.** SRSF3 poison-exon PSI in every TARDBP library falls inside the
cell-line-matched control central 95%:

| Cell | Library | HDGFL2 cryptic | SRSF3 poison PSI | Ratio to control median | Control percentile |
|---|---|---|---|---|---|
| K562 | 71740 | **yes (13/6)** | 0.0421 | 0.47x | 3.4 |
| K562 | 71741 | **yes (14/14)** | 0.0479 | 0.53x | 5.2 |
| K562 | 71380 | marginal (1/1) | 0.0708 | 0.78x | 20.7 |
| K562 | 71378 | no | 0.0576 | 0.64x | 5.2 |
| K562 | 71379 | no | 0.0683 | 0.76x | 15.5 |
| K562 | 71381 | no | 0.0691 | 0.76x | 19.0 |
| HepG2 | 71456 | no | 0.2299 | 1.44x | 81.6 |
| HepG2 | 71457 | no | 0.2925 | 1.83x | 91.8 |

The two libraries with demonstrated TDP-43 loss of function sit at the 3rd and 5th percentile of the
control distribution — low, but inside it. The directions also differ between cell lines (K562 below
the median, HepG2 above), which is itself a pre-specified failure condition.

**P3 not interpreted**, as the plan requires when P2 fails. The recorded SRSF7 values are HepG2
0.2773 / 0.2359 (91.8th / 83.7th percentile) and K562 0.1051 / 0.1218 (63.8th / 70.7th).

**Post-hoc, not pre-registered.** All 6 of 6 K562 TARDBP libraries fall below the control median, and
the two loss-of-function-confirmed ones are the lowest. A two-sided permutation test on the
difference of medians gives **p = 0.168** (K562 TARDBP vs 58 controls, 200,000 permutations) — not
significant even without correction. In HepG2, TARDBP (p = 0.076) and the SRSF7 specificity control
(p = 0.082) move together and upward, the signature of a non-specific shRNA or batch effect rather
than a TDP-43 effect. This arithmetic was done after the pre-registered test had failed, has no
multiple-testing control, and libraries within a cell line are not independent preparations. It does
not change the verdict.

## Interpretation

By failure criterion 3: **TDP-43 loss does not detectably alter SRSF3 autoregulation in these cell
lines.** The reporter works (P1, a 5x drop under SRSF3 knockdown), the readout is measurable in
essentially every library, and TDP-43 loss of function is demonstrated in two K562 libraries by
HDGFL2 cryptic induction — and in those libraries SRSF3 autoregulation is within the normal range.
The feedback-loop hypothesis is **not supported** by this test. The asymmetry reported by Sinha et
al. stands: SRSF3 loss affects cryptic exons, but the reverse is not detected here.

This is a negative result and is recorded as one. It does not make the loop impossible; it bounds it.

**What the design could and could not exclude.** The assay detects a change of roughly 2x or more in
a single library (a library is called shifted only below 0.58x or above 2.17x the control median in
HepG2, and below 0.32x or above 3.87x in K562, the K562 control distribution being wider). It
detected the 5x drop from SRSF3 knockdown easily. It **cannot** exclude a shift of about 1.5x or
less, which is where the observed 0.47–0.53x tendency in the loss-of-function libraries sits
relative to a wide control spread. A modest TDP-43 effect on SRSF3 autoregulation remains compatible
with these data.

## Limitations

- **Two informative libraries.** Only 71740 and 71741 have demonstrated TDP-43 loss of function. The
  test is placement against a control distribution, not a powered two-sample comparison, and no
  p-value here should be read as one.
- **The HepG2 arm is uninterpretable** for the main question: no HDGFL2 cryptic induction, so the
  knockdown's functional effect is not demonstrated, and its libraries move in step with the SRSF7
  control.
- **A deviation from the pre-specified selection rule** was required for the efficacy control, as
  recorded above. The replacement was chosen on cryptic-exon structure (near-zero in controls,
  present in knockdown, coherent junction pair), not on the outcome variable, but it was not the rule
  as written.
- **Cell lines, not neurons.** HepG2 is a liver carcinoma line and K562 an erythroleukemia line.
  Cryptic exons are largely cell-type-specific (PMID 28153034); nothing here transfers to motor
  neurons or to patient tissue, and no claim about ALS follows.
- **shRNA knockdown is not TDP-43 pathology**: no nuclear clearance, aggregation or disease context.
- **Knockdown efficiency was assessed functionally** (cryptic induction), not by measuring TDP-43
  protein or transcript levels, which these junction data cannot do.
- **The postmortem tissue version of this question was not executable** at zero cost: NYGC
  SRP270799 is absent from the srav3h compilation (8,677 studies checked). That bound was recorded in
  the pre-registration before analysis, not discovered afterwards.
- PubMed-indexed literature only for the novelty check; a missing hit is not proof of absence.

## Next experiment

The question is answered at the resolution this design allows, and the gap it came from is closed at
zero cost. A properly powered version would need a neuronal system with graded TDP-43 depletion,
several independent preparations per arm, and TDP-43 protein measurement alongside the junction
readout — the same unadmitted input this project already lists as blocking, and **not authorised
here**.

Two cheaper follow-ups exist and neither is scheduled: (i) apply the frozen SRSF3 reporter to the
TDP-43 depletion libraries already audited in this repository (E-MTAB-15433, 16 libraries) for an
independent, better-replicated test of the same prediction; (ii) report the HDGFL2 cryptic exon
coordinates derived here as a reusable, index-verified efficacy control for future knockdown work.

No spend, launch, outreach, publication or clinical interpretation is proposed or authorised by this
report. Nothing here changes an existing count or gate in this repository.
