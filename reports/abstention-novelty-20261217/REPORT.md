# Novelty check: per-sample abstention rule for TDP-43 cryptic events

**17 December 2026. Zero cost; a literature check only, with no data analysed.** The question and decision rule were fixed in writing before any search: [QUESTION.md](QUESTION.md). This is a bounded check, not a systematic review.

## Verdict

**The route survives, narrowed, and the risk that it is "novel but trivial" is high.** Under the pre-specified rule, neither (a) a per-sample bound used to qualify negative TDP-43 cryptic calls in RNA-seq nor (b) its calibration against external truth was found. The route therefore moves to its feasibility gate, not to development. This verdict rests on titles and abstracts, plus one full text (Brown). Absence of hits is weak evidence of absence.

## Method

PubMed E-utilities, relevance sort, top 15 per query; script [search.py](search.py), reused unchanged from the 16 December check.

- **Round 1** ([round1/](round1/)): 15 specific queries returned 0–2 hits each, 3 titles in all. This round was **too narrow to be informative**: it also missed known titration work (Quadros 2024). It is kept as a record, not as evidence of novelty.
- **Round 2** ([queries.txt](queries.txt), [pubmed_queries.json](pubmed_queries.json), [screened_titles.tsv](screened_titles.tsv)): 15 broader queries, 84 titles screened.
- **Abstracts read**: the 8 closest, in [abstracts_closest.txt](abstracts_closest.txt) (sha256 `93f9ffbb…8f38e`).
- **Full text**: Brown et al. (PMC12667841), Europe PMC XML (sha256 `780fecee…bb8ed`), searched for detection, depth and threshold terms. The XML is not committed.

## Findings by component

| Component | Closest source | Covers it? |
|---|---|---|
| (a) per-sample bound qualifying negative calls, TDP-43, RNA-seq | **Brown 2025** (PMID 41332610, full text): fixed thresholds (≥5 junction reads in vitro, ≥2 in tissue). In vitro, a CE absent because the parent gene is not expressed gets its own category, which is a coarse, dataset-level abstention. In tissue, TPR/FPR count undetected samples as negatives, and detection correlates weakly with parent-gene expression (R = 0.11–0.27). **Kanagawa 2026** (PMID 43166555): per-individual composite score; the abstract has no abstention or uncertainty. | **No.** No per-sample bound was found. Brown's tissue TPRs treat low-information zeros as true negatives, which is the gap. |
| (b) external calibration | **Koide 2026** (PMID 41121980): spike-in limit of detection of 0.16 % deficient cells for a junction-spanning STMN2 **RT-qPCR**, which detected a 42-fold increase "previously missed by conventional primers". | **Only for RT-qPCR, not RNA-seq.** This is the closest prior art: assay-level, not per-sample. |
| (c) cross-method comparison of the per-sample call | None found specific to TDP-43. | No. |

**Adjacent prior art (not TDP-43-specific; it narrows the claim but does not close it):**

- **MRSD-deep** (Zhao 2025, PMID 41075783): minimum sequencing depth per gene and per junction to reach coverage thresholds, built from up to ~1 billion reads. This is the general per-junction depth requirement in Mendelian diagnostics.
- Clinical RNA-seq validation with per-junction reference ranges (PMID 40043707).
- Depth-dependent junction recovery (Saferali 2026, PMID 42856140).
- Outlier frameworks: FRASER 2.0 (PMID 38006880), saseR (PMID 39464066).

Any claim must cite these. "Per-junction depth requirements" in general is not new.

## What is left, stated precisely

The residual gap: a **per-sample, event-specific** call (detected / excluded above *f* / abstain) for TDP-43 cryptic events in RNA-seq, with *f* tied to the disease-relevant scale. For example, the STMN2 fraction expected from other events, as in the 17 December AARS1 test. The call is **calibrated** against truth and **re-scores published TPRs** by removing uninformative zeros from their denominators.

**Value test, fixed beforehand.** If a plain binomial bound already gives calibrated calls, the route is "novel but trivial" and stops. Calibration would matter only if real libraries are overdispersed (duplicates, degradation, mapping), so that the binomial bound is too optimistic. That is untested here.

## Feasibility gate: the next step, not started

A zero-cost dataset with external truth is needed. Candidates, none verified for this purpose:

- Brown's dose-dependent TDP-43 knockdowns (SH-SY5Y, SK-N-BE(2)): graded truth through TDP-43 level.
- Deep postmortem libraries thinned in silico: the full-depth call serves as truth for the shallower call. Truth here is internal, so it tests the calibration of the bound, not biology.
- GSE77072 (synthetic isoforms), named by the external audit: unverified.

The gate passes only if a source has per-library junction counts, independent units and truth that does not come from the same reads.

## Limitations

- PubMed only; no Scopus, citation chaining or preprint servers beyond what PubMed indexes.
- Abstracts only, except Brown; Kanagawa's methods were not read.
- The external audit's 54-search log could not be read.
- Kanagawa, Koide and Ikegami are recent, so newer related work may not be indexed yet.
