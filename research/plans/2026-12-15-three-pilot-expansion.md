# Pre-registration — three-library pilot expansion: STMN2 (+ UNC13A) cryptic recovery across NYGC spinal cord — 15 December 2026

Status: **draft for owner approval. Nothing launched, no spend, no manifest committed.** The
authorised pilot boundary today is the single-run recovery gate, which passed
([report](../../reports/private-three-pilot-run-20261215/REPORT.md)). Expanding the library set is a
new scope and a new spend decision that needs explicit owner approval per
[AGENTS.md](../../AGENTS.md#spending-authorisation--three-library-pilot-owner-decision-15-december-2026).

## Question

In the NYGC ALS/FTD postmortem **lumbar spinal cord** cohort (GEO GSE153960 / SRA SRP270799 /
PRJNA644618), what fraction of **ALS-spectrum** cases carry the STMN2 cryptic splice junction
relative to **non-neurological controls**, and does the UNC13A cryptic junction add cases that STMN2
misses? This replicates and extends Prudencio et al. 2020 (truncated STMN2 as a TDP-43-pathology
marker) on independent counting with a frozen, validated junction definition.

## Controls

- **Positive anchor (in every batch):** SRR12165711 (ALS, CGND-HRA-00027) — STMN2 cryptic 79 reads
  in the completed run. It must recover the cryptic junction again.
- **Negative anchor (in every batch):** SRR12165782 (non-neurological control, CGND-HRA-00035) —
  0 cryptic. It must stay at 0.
- The recovery gate (positive recovers, negative clean) is re-checked **first in every run**; if it
  fails, the run's candidate counts are not interpreted.

## Data and selection rule (deterministic; accessions stay private)

From GSE153960 SRA metadata: keep libraries with `tissue = Spinal Cord Lumbar` and
`group ∈ {ALS Spectrum MND, Non-Neurological Control}`; exclude the three already processed
(CGND-HRA-00027, -00035, -00426); one library per subject id (first by accession); order ALS then
control, then by subject id. The owner builds and pins the resulting manifest (SHA-256) at launch,
exactly as `three-sra`; the agent never commits the private accessions. The repository already has
the `expand` (20 libraries) and `paired` (10 donors × 2 regions, cervical+lumbar) mechanisms for
this; the `paired` design additionally tests regional TDP-43 pathology but needs its own environment
and secrets.

## Method

Same host, STAR binary, hg38 reference and junction flags as the completed run (sealed output only).
Per library, `count_cryptic.py` reads `SJ.out.tab` and the frozen targets
([`three-pilot-expansion/junctions.json`](three-pilot-expansion/junctions.json),
[`FREEZE_junctions.md`](three-pilot-expansion/FREEZE_junctions.md)) and reports uniquely-mapping
support at the STMN2 and UNC13A cryptic and canonical junctions. A library is **cryptic-positive**
for a gene if its cryptic junction has ≥ a pre-set uniquely-mapping read floor (proposed: ≥ 3 reads,
with the gene's canonical junction ≥ 20 to show it is expressed and covered). Per-library units;
no replicate simulation; donor independence verified from metadata.

## Falsifiable prediction

The STMN2 cryptic-positive fraction is substantially higher in ALS than in controls, and the
control fraction is ≈ 0 (the negative anchor is 0). UNC13A, being rarer and lower-coverage (0 in all
three completed libraries, including the STMN2-positive one), is expected to mark **fewer** cases
than STMN2 and only where depth allows; it is a secondary, not primary, marker.

## Failure criteria

- Any control (negative anchor or cohort control) shows cryptic reads above the floor → specificity
  or pipeline failure; stop and diagnose, do not interpret candidates.
- ALS cryptic-positive fraction indistinguishable from controls → the marker does not separate
  groups in bulk lumbar cord at this depth (an honest negative, recorded).
- UNC13A canonical coverage too low across the cohort → UNC13A readout is uninformative here;
  report STMN2 only.

## Epistemology and limits

Bulk postmortem cord dilutes focal, cell-type-specific TDP-43 pathology, so a cryptic-negative ALS
library does not mean the donor lacked pathology. One region (lumbar) unless the `paired` design is
used. This is a marker-fraction description, not causal or clinical evidence, and i3N culture data
are not equated with postmortem tissue. Counts are STAR uniquely-mapping reads at frozen junctions;
no PSI model is implied at low n.

## Spend and approval gate

- Remaining envelope: **EUR 2.68 of 5.00** ([ledger](../SPEND_LEDGER.md)). The launch rule needs
  ≥ EUR 2.34, so the current envelope funds **one** further ~4-hour run only.
- One 4-hour lease aligned three ~45 GB libraries in ~63 minutes, so a single run could process on
  the order of ~10 libraries of this size — enough for a **first, underpowered** ALS-vs-control
  fraction, not a powered cohort.
- **Option A (fits current envelope):** one run, ~8–10 lumbar-cord libraries (ALS + controls plus
  the two anchors), STMN2 + UNC13A counting. First real fraction estimate; explicitly underpowered.
- **Option B (needs a raised ceiling):** a powered cohort (e.g. ≥ 20 ALS, ≥ 20 controls, or the
  `paired` cervical/lumbar design), which requires the owner to raise the EUR 5 envelope and fund
  multiple runs.
- No launch, manifest, workflow change or spend occurs without explicit owner approval of a chosen
  option. This draft changes no workflow and commits no accessions.

## What is ready now (this pre-registration)

- Frozen STMN2 + UNC13A hg38 junctions, with provenance and liftOver, validated against the
  completed run's real STAR output (`three-pilot-expansion/`).
- `count_cryptic.py` with offline unit tests (`test_count_cryptic.py`), reproducing the STMN2
  recovery gate (79 / 0 / 0) and the UNC13A canonical coverage (13 / 23 / 9) exactly.
