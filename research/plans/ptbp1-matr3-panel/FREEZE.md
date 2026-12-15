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
