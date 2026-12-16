# Pre-specified question — novelty check for a TDP-43 cryptic-event definition audit
*Written before any search, 16 December 2026*

## Candidate route

Audit whether the **event definitions** — exact splice-junction / cryptic-exon coordinates, strand,
annotation build, and inclusion/exclusion junction choice — underlying published TDP-43
cryptic-exon measurements and biomarker scores are **correct and mutually consistent** across
studies, and whether discrepancies change the numbers those studies report.

Motivated by three first-hand observations in this repository: a **one-base** coordinate error found
in UNC13A (an exonic versus STAR-intron boundary, caught against real run output), a corrected
**strand** for STMN2, and SnapMine's report that the STMN2 cryptic junction is positive in **4.6%**
of public human SRA samples versus 0.19% for HDGFL2, with an explicit caution against reading it as
TDP-43 depletion in some cell lines.

## Question

Has a study already audited, benchmarked or systematically compared the **event-definition layer**
of TDP-43 cryptic splicing — that is, the coordinates and junction definitions themselves, rather
than the biological results computed from them?

Components:
- (a) **cross-study comparison of event definitions** for the same named cryptic events
  (STMN2, UNC13A, HDGFL2 and others) across independent publications;
- (b) **demonstration of numerical consequence** — that differing definitions, builds or boundary
  conventions change reported counts, PSI or score values;
- (c) **relevance to biomarker/diagnostic claims** built on composite cryptic scores.

## Decision rule, fixed before searching

- If (a) **and** (b) are already published for TDP-43 cryptic events → the route is **not novel**;
  record it and do not pre-register. Do not write code.
- If only (a) is published (a catalogue or harmonised coordinate list, with no demonstrated
  numerical consequence) → **partly novel**; the residual gap is (b)/(c) and must be stated
  precisely, together with its enabling input, before any code.
- If neither → the route **survives**; the next step is a pre-registration with controls, and a
  feasibility check of whether the published coordinates are actually retrievable (several earlier
  cycles in this project were blocked by inaccessible supplementary tables).
- **General splicing-quantification benchmarks that are not specific to TDP-43 cryptic events** are
  recorded as adjacent prior art: they narrow the claim that can be made but do not by themselves
  close the route. Their effect on the verdict is stated explicitly rather than left implicit.

## What this check does not decide

Feasibility (whether exact coordinates can be extracted from each paper's supplements) and value
(whether a consistent-definitions outcome would be worth reporting). Both are assessed separately
and neither changes the novelty verdict.
