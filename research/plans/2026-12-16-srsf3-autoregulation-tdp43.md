# Pre-registration: does TDP-43 loss alter SRSF3 autoregulation? — 16 December 2026

**Status: pre-registration. Written and committed before any PSI was computed for the test
contrasts.** Zero cost: public Snaptron/recount3 junction counts only. No server, no spend, no
outreach, no personal data. Selected by the owner ("Pregunta SRSF3") from residual gap 3 of the
[route-1 novelty check](../../reports/perturbation-sweep-novelty-20261216/REPORT.md).

## Background and why this question is open

Sinha et al. (*Nat Commun* 2025, PMID 40715064) found, while mining public archives for TDP-43
cryptic exons, that **SRSF3 knockdown samples were enriched among cryptic-positive libraries**, and
proposed that SRSF3 "acts synergistically with TDP-43 to repress cryptic exons". That is one
direction of the relationship: SRSF3 loss → more cryptic exons.

**The reverse direction is not addressed by that paper and appears unoccupied.** A novelty search on
16 December 2026 (10 field-tagged PubMed queries, 32 screened titles;
[queries](../../reports/perturbation-sweep-novelty-20261216/pubmed_queries_srsf3.json),
[titles](../../reports/perturbation-sweep-novelty-20261216/screened_titles_srsf3.tsv)) returned
**0 hits** for SRSF3 with cryptic splicing, **0** for SRSF3 with STMN2/UNC13A/HDGFL2, and **0** for
SRSF3 with postmortem brain or cord. The nearest work is in cancer (TDP-43 and SRSF3 cooperating in
triple-negative breast cancer, PMID 29581274) and a sibling SR protein (C9ORF72 poly-PR disrupting
STMN2 via SRSF7, PMID 40140908). A missing PubMed hit is not proof of absence.

## Question

**Does loss of TDP-43 change SRSF3 autoregulation?**

SRSF3 autoregulates by including a "poison exon" whose inclusion routes its own transcript to
nonsense-mediated decay. Poison-exon inclusion is therefore a junction-level readout of SRSF3
autoregulatory activity, measurable in the same libraries as TDP-43 cryptic exons, at zero cost.

If TDP-43 loss shifts SRSF3 autoregulation, the SRSF3–cryptic-exon link would be a **feedback loop**
rather than a one-way modifier effect, which changes how SRSF3 would be interpreted as a target.

## Frozen coordinates (GRCh38, established before any test contrast)

SRSF3 poison exon = the 456 bp exon `chr6:36,599,821-36,600,276` present in the non-coding NMD
isoform **NR_036610.2** (7 exons) and absent from the productive mRNA **NM_003017.5** (6 exons);
NCBI Gene 6428, GRCh38.p14 `NC_000006.12`, gene table retrieved 16 December 2026, gene updated
6 December 2026. SRSF3 is on the **plus** strand.

Derived intron (Snaptron/STAR) coordinates, each **verified against the live srav3h index** before
use (`chr6:36,598,900-36,601,300`, 9,160 junctions in the window):

| Junction | Coordinates | Annotated | Motif | Samples with it |
|---|---|---|---|---|
| Inclusion, upstream | `chr6:36,598,984-36,599,820` | yes | GT/AG | 195,250 |
| Inclusion, downstream | `chr6:36,600,277-36,601,151` | yes | GT/AG | 192,439 |
| Skipping | `chr6:36,598,984-36,601,151` | yes | GT/AG | 237,038 |

All three are annotated, plus-strand, GT/AG and deeply observed, so the reporter is measurable
archive-wide. **PSI** = `mean(upstream, downstream) / (mean(upstream, downstream) + skipping)`, the
same estimator as the MATR3 panel, with a minimum denominator of 20 reads; libraries below it are
reported as not measurable rather than as zero.

Two further coordinate sets must be frozen the same way, from a primary annotation source and
verified against the index, **before** their contrasts are computed, and recorded in the report:
(i) the **SRSF7** poison exon, as the specificity control; (ii) the **HDGFL2** cryptic exon, as the
knockdown-efficacy control. For HDGFL2 the cryptic junction is defined data-driven as the
unannotated junction in the HDGFL2 locus with the largest control→TARDBP-knockdown increase in
coverage; its coordinates are recorded before any PSI is computed, and that derivation is reported
as data-driven, not as an independent annotation.

## Data (checked for availability before writing this plan)

Snaptron `encode1159` compilation, 1,159 libraries, shRNA-knockdown-plus-RNA-seq:

| Role | Target | Cell line | Libraries (rail_id) |
|---|---|---|---|
| Reporter positive control | SRSF3 | HepG2 | 71529, 71530 |
| **Main test** | TARDBP | HepG2 | 71456, 71457 |
| **Main test** | TARDBP | K562 | 71378, 71379, 71380, 71381, 71740, 71741 |
| Specificity control | SRSF7 | HepG2 | 71494, 71495 |
| Specificity control | SRSF7 | K562 | 71484, 71485 |
| Reference distribution | Non-specific target control | both | 107 libraries |

**Feasibility finding recorded here because it bounds the question:** the NYGC cohort
(GSE153960 / SRP270799), which holds the postmortem spinal cord this project has worked on, is
**not in the srav3h compilation** (8,677 studies; `SRP270799` absent, `SRP056477` present with 53
samples). The originally proposed tissue correlation — do SRSF3 levels track cryptic burden in
postmortem ALS cord — is therefore **not executable at zero cost** and is not pre-registered here.
This plan tests the controlled perturbation question instead, which has matched internal controls
and does not depend on postmortem tissue.

## Predictions, with the direction fixed in advance

- **P1 (reporter responds).** SRSF3 shRNA in HepG2 shifts SRSF3 poison-exon PSI outside the central
  95% of the cell-line-matched non-specific-control distribution. Two-sided: a shift in either
  direction counts as the reporter responding, and the observed direction is recorded rather than
  assumed, because shRNA lowers the transcript the PSI is measured on and the net effect on the
  ratio is not confidently predictable from autoregulation alone.
- **P2 (main, falsifiable).** TARDBP knockdown shifts SRSF3 poison-exon PSI outside the central 95%
  of the cell-line-matched control distribution, **consistently in the same direction in both cell
  lines** (HepG2 and K562).
- **P3 (specificity).** The P2 shift is larger for SRSF3 than for SRSF7 under the same TARDBP
  knockdown.

## Failure criteria, fixed before analysis

1. **If P1 fails**, the reporter is not demonstrated to respond to SRSF3 perturbation in this system.
   Report that and stop; do not interpret P2 or P3.
2. **If the HDGFL2 efficacy control shows no cryptic induction** in the TARDBP libraries, the
   knockdown is not demonstrated to have caused TDP-43 loss of function in those libraries. Report
   and stop.
3. **If P2 fails** — no shift, or shifts in opposite directions in the two cell lines — the answer is
   **"TDP-43 loss does not detectably alter SRSF3 autoregulation in these cell lines"**. This is a
   recordable negative result and will be written up as such, not re-cut into a different contrast.
4. **If P2 holds but P3 fails** — SRSF7 moves as much as SRSF3 — the result is attributed to a
   **general change in poison-exon inclusion or NMD efficiency**, not to SRSF3 specifically. This
   outcome must be stated plainly and not reported as an SRSF3 finding.
5. **No post-hoc cell line, library or junction substitution.** The library table above is fixed. If
   a listed library yields a denominator under 20 reads it is reported as not measurable, and the
   contrast is reported with the reduced n rather than topped up from elsewhere.

## Known confounds and alternative explanations

- **NMD efficiency.** TDP-43 loss could change NMD globally, moving every poison exon. P3 and the
  SRSF7 control exist for exactly this and are the discriminator; a positive P2 without P3 is not an
  SRSF3 result.
- **Cell line, not neuron.** HepG2 and K562 are a liver carcinoma line and an erythroleukemia line.
  Nothing here transfers to motor neurons or to patient tissue, and cryptic exons are known to be
  largely cell-type-specific (PMID 28153034). Any positive result is a hypothesis about a
  regulatory loop, not about ALS.
- **Two libraries per arm in HepG2** is a very small n; the test is placement against a 107-library
  control distribution, not a two-sample test, and no p-value from n=2 will be reported as if it
  were powered.
- **shRNA off-target and clone effects**, not controllable here beyond the non-specific-target
  reference distribution.
- **STMN2 is not usable as the cryptic readout in these lines.** The same paper reports STMN2
  cryptic positivity in 4.6% of human SRA samples and cautions against reading it as TDP-43
  depletion in some cell lines, which is why HDGFL2 is the efficacy control.

## What would count as a result worth reporting

Either direction. A clean negative (P2 fails with the efficacy control passing) answers the question
and closes the gap; a positive that survives P3 is a falsifiable hypothesis about a TDP-43–SRSF3
feedback loop, whose next test would be a neuronal system and is **not** authorised by this plan.

## Not authorised by this plan

Any spend, server launch, cohort expansion, outreach, publication, clinical interpretation, or any
claim about patients or tissue. Nothing here changes an existing count or gate in this repository.

---

## Addendum: E-MTAB-15433 follow-up — written before the data were downloaded, 16 December 2026

Follow-up (i) of the report was checked for feasibility and the result changes what can be asked.

**The junction-level replication is not executable at zero cost.** E-MTAB-15433 runs
(ERR15368327–ERR15368342) are **absent from the srav3h compilation**: that snapshot contains 49,255
ERR runs but none above ERR999705, so it predates this 2025 study. The BioStudies deposit contains
**only gene-level Salmon quantification** (16 × `*_quant.genes.sf`, ~2.3 MB each) plus IDF/SDRF — no
junction files, no BAMs, no transcript-level `quant.sf`. Junction-level PSI therefore cannot be
computed from the deposit, and recomputing it from the 32 FASTQs (131,971,821,470 compressed bytes)
would need a paid host, which is **not authorised**. The frozen poison-exon reporter cannot be
applied here.

**What is available instead, and it is a weaker and different readout.** Gene-level SRSF3
abundance in **8 control versus 8 TDP-43-knockdown WTC11 i3 lower-motor-neuron libraries** — human
motor neurons, not carcinoma lines, and the first arm in this question with real replication.

This is **not** the pre-registered reporter. Poison-exon inclusion routes SRSF3 transcripts to NMD,
so a shift in autoregulation should move total SRSF3 abundance in the opposite direction; total
abundance also moves for reasons unrelated to autoregulation (transcription, stability, cell-state
change). A null here is weaker evidence than a null on the reporter, and a positive here does not by
itself demonstrate an autoregulatory shift.

**Predictions, fixed before download.**

- **P4 (efficacy, must pass first).** TARDBP abundance is lower in the knockdown arm than in every
  control library. If it is not, the libraries are not what the deposit says and nothing else is
  interpreted.
- **P5 (main, two-sided).** SRSF3 abundance differs between arms. Consistent with the pre-registered
  negative, the expectation on record is **no difference**; the test is two-sided and the direction
  is recorded, not assumed.
- **P6 (specificity).** Any P5 difference is larger for SRSF3 than for SRSF7 and the other SR-family
  genes measured, which are reported as a family-level reference.

**Failure criteria.** If P4 fails, stop. If P5 shows no difference, the pre-registered negative is
**corroborated in human motor neurons at the level of total abundance**, stated with that
limitation, and the question is closed on public data. If P5 shows a difference but P6 fails, it is
reported as a general SR-family or NMD-level change, not an SRSF3 finding. No arm, gene or library
is substituted post hoc, and no junction-level claim is made from gene-level data.

**Statistics fixed in advance.** Two-sided permutation test on the difference of medians between the
two arms of 8, all 12,870 distinct splits enumerated exactly, so the p-value is exact and no
distributional assumption is made. Libraries within an arm are treated as what the source calls
them; they are four A/B control and four C/D knockdown pairs, so they are **not** 8 fully
independent biological preparations, and the p-value is reported with that caveat.
