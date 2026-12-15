# PTBP1 / MATR3 splicing-loss context screen across public RNA-seq: pre-registration draft

**15 December 2026 · Draft. Exploratory discovery screen; associations only, never causality.** No server provisioned, no spend authorised, no reads downloaded. This plan proposes a zero-cost analysis over pre-computed public junction counts (Snaptron / recount3). It authorises nothing beyond that; publication or any contact with third parties needs separate owner approval.

## Motivation and novelty check

Sinha et al. 2025 (*Nat Commun*, PMID 40715064; tool "SnapMine") mined cryptic-exon inclusion for **TDP-43** targets across hundreds of thousands of public RNA-seq samples (SRA, GTEx, TCGA, ENCODE) and, by looking in TDP-43-unrelated studies, discovered that ciclopirox olamine induces those cryptic exons via heavy-metal/oxidative stress. In their Discussion they explicitly name an open direction: *"it would be interesting to look at the targets of other RBPs, such as PTBP1 or MATRIN3."*

Full novelty check (PubMed + bioRxiv via PubMed, 15 December 2026, PMIDs stored in session scratchpad): queries combining `PTBP1`/`MATR3`/`PTBP2` with (`cryptic exon`/`repressed exon`/`splicing`) and (`Snaptron`/`recount3`/`large-scale mining`/`atlas`/`landscape`/`across tissues`/`GTEx`/`TCGA`) return cancer-expression and single-target studies (KRAS exon 4, TP63γ, DNAJB6, pan-cancer PTBP1 prognosis, MATR3 in colon/lung cancer), single-cell glioma splicing atlases, and classic target-definition papers — **not** a systematic archive-wide screen of PTBP1- or MATR3-regulated splicing used to discover the contexts in which the signature appears. The SnapMine tool (PMID 40715064) is cited only by its own preprint (PMID 38585725); the only other co-hit is unrelated. So the specific screen below appears not to have been done. This remains provisional until the event panel's coordinates are frozen and the screen is run; it is a candidate novel contribution, not a confirmed one.

Target-definition sources identified for the event panel: Attig et al. 2018 *Cell* (PMID 30078707), where PTBP1 and MATR3 jointly repress exonized LINE/Alu elements (the closest analog to TDP-43 cryptic exons for these RBPs), and Coelho et al. 2015 *EMBO J* (PMID 25599992), MATR3 iCLIP with an explicitly PTB-overlapping regulatory network.

**This is not a reproduction of SnapMine.** It reuses the same public infrastructure and method logic for a different set of regulators, to answer a question Sinha et al. left open.

## Decision test (why do this at all)
Proceed only if the owner accepts that: (a) a discovery screen over public junctions yields *hypotheses* (context associations), not validated biology; (b) PTBP1 in particular has a physiological complication (below) that may make a clean disease signature impossible, and a well-documented **negative** result is an acceptable outcome; (c) nothing here is launched on a paid server.

## Key scientific caveat, fixed before any analysis
PTBP1 is **physiologically down-regulated during normal neuronal differentiation** (PTBP1→PTBP2 switch); its target "cryptic"/repressed exons therefore appear in *normal* neuronal and many proliferative contexts, unlike pathological TDP-43 nuclear loss. Consequently a high PTBP1-loss junction score is expected in normal brain/neuronal and dividing-cell samples and does **not** by itself indicate disease or aberrant loss. The screen must treat neuronal/proliferative inclusion as the expected background, not a finding. MATR3 does not have this differentiation switch and is a cleaner loss target, but has fewer well-defined repressed exons.

## Questions
1. **Reference map.** Across GTEx tissues, what is the baseline distribution of inclusion for a *pre-defined, literature-sourced* panel of PTBP1-repressed and MATR3-repressed exons? (Establishes the normal background, mirroring SnapMine's TDP-43 GTEx reference.)
2. **Context discovery.** Among SRA studies *not* about PTBP1/MATR3 or neurodegeneration, which conditions (drugs, exposures, genetic perturbations) show high panel inclusion above the GTEx background, after excluding the expected neuronal/proliferative contexts?

## Data sources (no raw reads)
- **Snaptron** `srav3h` (SRA), `gtexv2` (GTEx), `tcgav2` (TCGA): pre-computed exon-exon junction coverage by sample. Confirmed reachable from this environment on 15 December 2026 (TLS chain validated, no verification disabled; the November 2026 TLS failure no longer occurs).
- **recount3** index (`duffel.rail.bio` → `recount-opendata.s3.amazonaws.com`) as the fallback used successfully in November 2026 (`reports/recount3-unc13a-20261111`).
- Sample→study→condition metadata from the archives' own fields only. No clinical or participant-level data; TCGA/GTEx used at aggregate junction level.

## Event panel (membership frozen 15 December 2026)
The panel's **membership rule and sources are frozen** in [`ptbp1-matr3-panel/`](ptbp1-matr3-panel/FREEZE.md): `events.tsv` fixes, per row, the source paper, supplementary table and a deterministic selection rule; `controls.tsv` fixes the positive-control knockdown datasets and the specificity background; `SHA256SUMS` pins both so neither can be edited silently. This freezes *which events the screen commits to*, so they cannot be chosen after seeing archive results.
- `coord_status = pending_from_supp` for every event: the exact hg38 junction coordinates (repressed junction + flanking canonical junction, strand and 0-based↔1-based conversion recorded) are a deterministic extraction from the named supplements and **must be committed, with a recomputed hash, before the first query**. Attig 2018 (Cell) and Coelho 2015 (EMBO J) are not in PMC open access and their supplements are not on allowlisted hosts, so coordinate extraction needs the owner to supply the tables or an allowlisted mirror.
- Inclusion is a ratio (repressed / (repressed + canonical)), never a raw count. Panel size ≤~15 events per RBP.
- **No Snaptron/recount3 query runs until coordinates are frozen.**

## Method (frozen)
1. Freeze `events.tsv` and commit it; record the PubMed/coordinate provenance of every event.
2. Pull Snaptron coverage for each panel junction across `gtexv2`; compute a per-sample inclusion ratio (repressed / (repressed + canonical)) with a minimum denominator coverage of **20** (same floor as the recount3 work; samples below it are "insufficient coverage", not zero).
3. Build the GTEx background per tissue: median and upper fence per event. This is the reference map (Question 1).
4. Pull `srav3h`; compute the same ratios; rank studies by how many panel events exceed their GTEx upper fence with denominator ≥20.
5. Annotate the top studies from archive metadata only; **pre-declare** that neuronal-differentiation, stem-cell, and proliferative/tumour contexts are expected-background for PTBP1 and set aside.

## Predictions and failure criteria (fixed before data)
- **Positive-control gate (before any discovery claim):** known PTBP1-knockdown SRA studies must show panel inclusion above the GTEx background; known MATR3-knockdown studies likewise. If the panel does not separate explicit knockdowns from GTEx background, the panel/method is invalid — stop and report the negative.
- **Specificity gate:** GTEx neuronal/brain and proliferative tissues are expected high for PTBP1; if they are *not* elevated, the panel does not capture PTBP1 loss — stop.
- **Discovery (hypothesis-generating only):** a non-neuronal, non-proliferative condition with ≥N panel events above background in ≥2 independent studies is a candidate context. Single-study hits are logged, not claimed. The replication-in-a-second-independent-study rule is mandatory before any context is reported as a finding.
- **Null is a result:** if no context beyond the known biology survives the two-study rule, that is recorded as a negative outcome, not a failure to be worked around.

## Alternatives / confounders to carry
Differentiation state and cell-type composition (the dominant PTBP1 confounder), proliferation, read depth and length, annotation differences between Snaptron sources, mismapping/paralogues, batch, and the multiple-testing burden of ranking thousands of studies (pre-declare the threshold; report it as discovery, not inference).

## Scope limits
- Associations in public aggregate data. No causality, no mechanism, no rescue, no prevalence, no clinical claim.
- Not a validation of SnapMine and not a new wet-lab result.
- A discovered context is a hypothesis for others to test experimentally; this project cannot validate it.

## Cost and approval
Zero euros: pre-computed junction counts over allowlisted hosts, run in this session. No server, no Hetzner, no spend. The full novelty search (done 15 December 2026) and the frozen panel membership (`ptbp1-matr3-panel/`) are complete; the remaining prerequisite is committing per-event hg38 coordinates (needs the supplements). **Owner approval is required before the first query, and separately before any publication or outreach.**

## Provenance
PubMed queries run 15 December 2026 via NCBI E-utilities from this session; counts and PMIDs stored in the session scratchpad. Snaptron/recount3 reachability verified the same day. This draft adds no analysis and changes no result.
