# Paired cervical–lumbar contrast in ALS donors (GSE272626)

**14 December 2026 · Private pre-registration draft. Exploratory; not an external replication.** Derived from a 24-library private pilot and untested in other donors. The pilot outputs are not in this repository; link or archive them before this plan is cited.

## Question
Do STMN2 S0 and both AARS1 cryptic junctions co-occur at a different frequency in lumbar versus cervical cord *of the same ALS donor*? Each donor is their own reference, which removes between-donor variation but not regional differences in RNA quality, cell composition or depth.

## Data
- 106 ALS donors in the study; 45 contribute both regions (`isolate` is the donor key). 2 are fully observed and 5 partly observed (descriptive only); **38 unobserved donors form the primary test**.
- Batch order fixed beforehand by SHA-256 of `ELA-pares-v1|<accession1>|<accession2>` (accessions sorted). No molecular signal informed it. Batches 1–4 hold 10/10/9/9 donors (213.2 GB total).
- The inventory (run, size, MD5) stays private and is not committed.

## Method
STAR 2.7.11b, hg38, configuration as in the pilot; unique reads from `SJ.out.tab`, inclusive intronic coordinates. STMN2 (chr8, +): SB 79611215–79636801, S0 79611215–79616821. AARS1 (chr16, −): AB 70271973–70276485, AL 70271973–70272795, AR 70272883–70276485. Check integrity, identity, region, pair count and mapping before opening any result. Do not substitute donors or drop observations after seeing outcomes.

**Phase 1 (batch 1, 10 donors), canonical junctions only.** A pair is evaluable if both regions have SB ≥ 30 and AB ≥ 100. Cryptic counts stay hidden.
- ≥ 7/10 evaluable: review cost and viability before extending (no automatic extension).
- < 7/10: stop and revise the design. This threshold limits spend; it does not secure power.

**Primary event** (per library): S0 ≥ 1 and AL ≥ 1 and AR ≥ 1. A missing alternative junction counts as 0 for this indicator only; a missing canonical junction marks the pair insufficient; a missing table is never zero-filled. Co-detection of junctions does not show they sit on one molecule.

**Primary test.** Two-sided exact McNemar on evaluable pairs (alpha 0.05), reported as only-cervical / only-lumbar / both / neither, lumbar-minus-cervical difference, and the exact 95 % interval for the lumbar fraction among discordant pairs. Fewer than 6 discordant pairs cannot reach p ≤ 0.05. **Only this definition is primary**; thresholds S0 ≥ 2, AL/AR ≥ 2, and both are labelled sensitivities with no multiplicity credit. Report regional median SB/AB so depth differences are visible. Code: `scripts/paired_region_contrast.py`, tests in `tests/test_paired_region_contrast.py`.

## Prediction and failure criteria (fixed before data)
- Prediction: the proportion of donors positive differs between regions (two-sided; no direction asserted).
- Phase 1 failure: < 7/10 evaluable pairs.
- Primary non-detection: p > 0.05 or < 6 discordant pairs. This does **not** show regional equivalence; report the interval.
- Depth confound: if regional SB/AB medians differ materially, a positive result is not interpreted biologically without a coverage-stratified check.
- A detection difference is not a mechanism, a rescue or a clinical finding.

## Power (`scripts/paired_region_power.py`; reproduces the private table exactly)
38 pairs, 70 % evaluable, 40 % discordant, 80 % in one direction: 39.4 % (90 %: 71.9 %). The 40 % discordance is optimistic because the event needs three junctions; at 20 % discordance power is 11–24 % in the same scenarios. Scenarios are illustrative. Treat the study as exploratory.

## Alternatives and limits
RIN, cell composition and agonal state are unavailable; depth and library type may differ by region; donors share one study (batch/site effects); counts are not molecules; 10 of 12 earlier ALS libraries met both canonical minima, too few to estimate the evaluable fraction. Tissue is post mortem, not i3N culture.

## Cost and approval gate
Estimated server time ≈ EUR 1.12–1.68 per batch of ~10 donors at the stated EUR 0.56/h reference (not a verified current rate); IPv4, cleanup failures and retries extra. **No server has been provisioned and no spend is authorised by this document.** Launching batch 1 needs explicit owner approval. The existing `private-four` entry points support exactly 4 or 20 libraries and a hash-pinned cohort; batch 1 (20 libraries) needs a new profile and a private manifest secret, to be reviewed in a separate change. Batches 2–4 need further generalisation.
