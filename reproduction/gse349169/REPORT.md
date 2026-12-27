# AARS1 · Does the two-edge observation recur at full depth?

27 December 2026 · GSE349169 · Exploratory technical follow-up to the [boundary study](PILOT.md)

**Decision.** Both cryptic edges recur in previously unexamined reads. The primary four-line effect remains unestimated. One TARDBP sample has 99 canonical pairs against a prespecified minimum of 100. The cutoff is a decision rule, not a biological discontinuity. We kept it unchanged.

## Evidence

All 1,348,939,856 pairs across 80 runs and 20 samples were checked. The first and last million pairs per run reproduced the earlier match lists byte for byte. The full-depth totals include the pilot.

| Condition | Pairs examined | Either cryptic edge | Both in one pair | Lines meeting canonical coverage |
|---|---:|---:|---:|---:|
| TARDBP siRNA | 269,156,493 | 30 | 5 | 3/4 |
| Scramble siRNA | 259,728,404 | 0 | 0 | 4/4 |
| FUS siRNA | 274,253,517 | 0 | 0 | 3/4 |
| SFPQ siRNA | 267,206,424 | 0 | 0 | 3/4 |
| Untreated | 278,595,018 | 0 | 0 | 3/4 |

The zero counts under other perturbations provide context. Unequal canonical coverage and the four-line design limit conclusions about selectivity.

All four paired lines showed the expected STMN2 response. The S0 fraction ranged from 0.17% to 0.39% under Scramble and from 62.68% to 78.52% under TARDBP siRNA. With 16 exact bases required on each side, all four TARDBP lines had reads crossing each AARS1 cryptic edge. No Scramble line had a matching cryptic edge. Counts refer to whole-cell RNA.

| Line | Canonical AB, control → TARDBP | AL / AR after TARDBP | Pairs hitting either | Pairs hitting both | Meets coverage in both arms |
|---|---:|---:|---:|---:|---|
| CTRL1 | 131 → 137 | 8 / 4 | 11 | 1 | Yes |
| CTRL3 | 126 → 99 | 3 / 3 | 4 | 2 | No |
| CTRL4 | 110 → 122 | 5 / 6 | 11 | 0 | Yes |
| CTRL5 | 136 → 110 | 4 / 2 | 4 | 2 | Yes |

Of 269,156,493 TARDBP pairs, 20 hit AL and 15 hit AR. Five hit both, giving 30 distinct pair records in the union. There were zero such records among 259,728,404 Scramble pairs. These pooled tallies describe detection. The independent unit for comparison remains the line. A pair hitting both edges is a single fragment observation.

**Previously unseen interiors.** Removing the first and last million pairs of each run left 237,156,493 TARDBP and 227,728,404 control pairs. There were 27 versus zero pair records hitting either edge, including four versus zero hitting both. Only CTRL1 retained adequate canonical coverage in both conditions in this subset. These reads are from the same libraries as the pilot.

## Checks and limitations

**Near-threshold sample.** A separate literal search for the canonical 32-base signature and its reverse complement in both mates reproduced all positive records in 67,949,154 CTRL3 TARDBP pairs. The four run counts were 25, 35, 21 and 18, totalling 99. [Per-run check](results/literal.tsv).

**Sequence identity.** In a post hoc re-read, the five double-edge pairs all matched the proposed 84 + 87 + 146 base local configuration exactly. Oppositely oriented 101-base reads overlapped and covered the 87-base segment in all five pairs. The two CTRL3 records have identical paired sequences. There are four distinct paired strings in three lines. Technical duplication is possible. Sequence identity cannot distinguish an amplification duplicate from separate molecules with the same endpoints. The check used exact, ungapped local fits with no quality cutoff. Two records had minimum base quality Q12. No competitive genomic alignment, unique molecular counting or complete transcript reconstruction was attempted.

**Sensitivity.** Dropping every double-edge record leaves only CTRL1 and CTRL4 meeting both the count and coverage rules in the TARDBP arm. At the preplanned shorter anchor of 12, all four primary comparisons are covered. The mean paired difference in the edge fraction is +3.92 percentage points (1/16 directional, 2/16 two-sided). This secondary result cannot replace the primary test. The shorter-anchor analysis also misses the three-line bilateral criterion after removing double-edge records. No four-line effect was estimable in the interiors at either anchor.

**SYNE1.** As a secondary coverage check, CTRL5 after TARDBP reduction still has zero distal D pairs at 16 bases. A four-line local-to-distal effect cannot be recovered. The full-depth junction reader does not estimate full-depth RP5 or BEAN1 abundance.

## Interpretation and next test

AARS1 is a previously reported event. These observations support detectability in this culture model, without establishing specificity, disease association, clinical utility or novelty. They do not address the [earlier patient complementarity question](../../reports/detectability-reconciliation-20261217/REPORT.md). The STMN2 control here is strongly positive after knockdown.

A useful next test would be an independent motor neuron series with matched controls and enough canonical coverage in every line. Retain the exact 16-base definition and verify locus placement and duplicates separately. Stop if bilateral support fails to recur across at least three eligible treated lines, or if the result depends on moving the thresholds. No new acquisition or experiment is scheduled.

[Plan](PLAN.md) · [Reproduction](README.md) · [Counts](results/samples.tsv) · [Decisions](results/contrasts.tsv) · [Double-edge review](results/pair_check.tsv) · [Study](https://doi.org/10.1038/s41593-026-02524-5)
