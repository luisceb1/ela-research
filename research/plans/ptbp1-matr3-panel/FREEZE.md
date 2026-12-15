# Frozen panel specification — PTBP1 / MATR3 context screen

**15 December 2026.** This directory freezes *which events the screen commits to* and their sources, so the event set cannot be chosen after seeing archive results. It does not yet contain hg38 coordinates: those are a deterministic extraction from the named supplementary tables and must be committed here, with per-event coordinates and a recomputed hash, **before the first Snaptron/recount3 query**. Until then no query runs.

- `events.tsv` — the committed event panel, defined by source paper, supplementary table and a fixed selection rule per row. `coord_status = pending_from_supp` for every row.
- `controls.tsv` — the positive-control knockdown datasets (ENCODE PTBP1/MATR3 shRNA, present in Snaptron) and the specificity background. The positive-control gate in the plan is evaluated on these before any discovery claim.

## Sources (novelty-checked, 15 December 2026)
- Attig et al. 2018, *Cell* (PMID 30078707): PTBP1 and MATR3 jointly repress exonized LINE/Alu elements — the closest analog to TDP-43 cryptic exons for these RBPs.
- Coelho et al. 2015, *EMBO J* (PMID 25599992): MATR3 iCLIP and splicing targets, explicitly an overlapping regulatory network with PTB (PTBP1).

Neither source is in PMC open access, and their supplements are not on allowlisted hosts; coordinate extraction will require the owner to supply the tables or an allowlisted mirror. The panel *membership rule* is frozen now regardless.

## Novelty statement
PubMed (15 December 2026) shows no archive-wide screen of PTBP1- or MATR3-regulated splicing for context discovery; SnapMine (PMID 40715064) did this for TDP-43 and names PTBP1/MATRIN3 as an open direction. SnapMine is cited only by its own preprint. The gap appears open; this remains provisional until coordinates are frozen and the screen is run.

## Hashes
Computed over the two frozen tables (see SHA256SUMS). Editing either table changes its hash and breaks this record, which is the point.

## MATR3 events frozen at hg19 (15 December 2026)
`events_matr3_hg19.tsv` holds the 10 MATR3-repressed cassette exons extracted from Coelho 2015 Supplementary Table S3 (file embj0034-0653-sd4.xlsx, obtained via Europe PMC on www.ebi.ac.uk). Deterministic selection rule: event class "Cassette Exon"; single-interval hg19 inclusion and skip junctions present; mean HJAY inclusion in MATR3-knockdown (G5-7/M3) greater than in control (G1-3/C2), i.e. MATR3-repressed; ranked by inclusion increase on knockdown; top 10 (of 248 qualifying). Effect sizes (ctrl %, KD %, delta) are copied from the table.

hg38 coordinates were filled by UCSC liftOver (chain `hg19ToHg38.over.chain.gz` from hgdownload.soe.ucsc.edu, converted with the `pyliftover` Python package; both junction endpoints mapped uniquely for all 10 events). `coord_status=hg38_frozen`. PTBP1 and the PTBP1/MATR3-overlap and exonized-TE events (Attig 2018) are not yet extracted and remain pending; the MATR3 cassette-exon panel below is frozen and query-ready once the owner approves running the screen.

## PTBP1 events: not frozen — source supplements not accessible (15 December 2026)
The PTBP1-repressed cryptic/cassette exon coordinates could not be frozen from openly accessible sources this session:
- **Attig 2018 (PMID 30078707)**: the Europe PMC package holds only figures and Table S5, which is a genome-wide annotation of *all* L1 LINE elements (seqnames/start/end/.../hg38 column), not a list of PTBP1-repressed exonization events with effect sizes. The quantified tables (S1–S4) are not in the package.
- **Ling et al. 2016 (PMID 27681424, "PTBP1 and PTBP2 Repress Nonconserved Cryptic Exons")**, the ideal conceptual source (direct PTBP1 analog of TDP-43 cryptic exons, same lab as SnapMine): the article is in PMC as an author manuscript but is **not** open-access in Europe PMC, and its supplement `NIHMS813368-supplement-1.xlsx` is not served without a browser captcha. Assembly (hg19 vs mm) also unconfirmed.
- **Coelho 2015** supplies MATR3 events only; no standalone PTB(P1) splicing table.

To freeze PTBP1, the owner can supply one of: Ling 2016 `NIHMS813368-supplement-1.xlsx`, or Attig 2018 Tables S1–S4, or allow a host that serves them. Alternatively the screen can run with the frozen MATR3 panel alone — MATR3 is the cleaner target (no physiological-downregulation confound), so a MATR3-only first pass is scientifically reasonable.

## Screen executed — MATR3 arm (15 December 2026)
The MATR3-only screen was run (owner-approved) on public Snaptron/recount3 data; see
[report](../../../reports/matr3-splicing-loss-screen-20261215/REPORT.md) and `screen/`
(scripts, frozen junction triplets, per-gate result tables, `DATA_PROVENANCE.txt`,
`screen/SHA256SUMS`). Outcome: the four-reporter panel (SETD5, ZBTB38, PLEKHA3, PIGX) passes the
MATR3-knockdown positive-control gate with replication across three independent systems, but the
blind discovery sweep is confounded by neural-tissue identity and the ALS-vs-healthy contrast is
null. ST7/KIAA1712 were dropped at the specificity gate (constitutive in normal tissue), DDAH1 for
a mis-formed triplet, NEDD9/PNPLA8 at junction resolution. The panel is a validated knockdown
reporter, not a blind context flag.
