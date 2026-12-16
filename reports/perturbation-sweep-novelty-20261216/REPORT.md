# Novelty check: archive-wide perturbation sweep for TDP-43 cryptic junctions ("route 1") — 16 December 2026

**Literature check only. No reads, no server, no spend, no new molecular result.** Requested by the
owner ("Novedad de vía 1") as the gate before writing any code for route 1 of the 16 December
strategy discussion: scan public RNA-seq archives for TDP-43-dependent cryptic junctions in order to
rank *perturbations* (compounds, knockdowns, stresses, cell states) that modulate TDP-43 splicing
function.

The question and decision rule were fixed in writing before searching: [QUESTION.md](QUESTION.md).

## Method

PubMed through NCBI E-utilities (`esearch` relevance sort, `esummary` titles). An initial run of 22
plain-text phrase queries returned 0 hits for 13 of them and is kept as a negative control for query
form ([`pubmed_queries_v1_plain.json`](pubmed_queries_v1_plain.json),
[`screened_titles_v1_plain.tsv`](screened_titles_v1_plain.tsv)); the plain phrases fail because
PubMed does not parse them as intended, not because the literature is absent. The reported search is
20 field-tagged Boolean queries over `(TDP-43[tiab] OR TARDBP[tiab] OR TDP43[tiab])` crossed with
cryptic splicing and, in turn, archive mining, atlases, cancer, GTEx, compounds, screens, CRISPR,
stress, ageing, muscle, infection, meta-analysis, biomarkers, CMap/LINCS, nuclear transport, STMN2,
UNC13A, cross-tissue and other TDP-43 proteinopathies. Queries and hit counts:
[`pubmed_queries.json`](pubmed_queries.json); 95 screened titles:
[`screened_titles.tsv`](screened_titles.tsv); script: [`search.py`](search.py). Abstracts of the five
closest hits were read in full ([`abstracts_closest.txt`](abstracts_closest.txt)). The full text of
the single decisive paper was read (open access, PMC12297563); of its 160,625 characters, the first
39,941 came back verbatim and the remainder as a model-made summary, so claims resting only on that
summary are marked **[unverified]** below. Not searched: Europe PMC preprints not indexed in PubMed,
conference abstracts, patents, the paper's supplementary tables.

## Evidence

| Study | What it already reports | Overlap with route 1 |
|---|---|---|
| **Sinha, Sandal, …, Wong, Ling. "Large-scale RNA-Seq mining reveals ciclopirox olamine induces TDP-43 cryptic exons." *Nat Commun* 2025;16:6878, PMID 40715064** | Builds **SnapMine**, "a web-based resource … to determine the levels of TDP-43 cryptic exon inclusion across hundreds of thousands of publicly available RNA sequencing datasets" (abstract), public at `https://snapmine.idies.jhu.edu/`. Built **on Snaptron**, over SRA (316,000 human samples), GTEx, TCGA and ENCODE shRNA (HepG2, K562), human and mouse. Quantifies PSI for user-supplied junction pairs; the queried panels include **STMN2 and UNC13A** plus AGRN, ATG4B, G3BP1, HDGFL2, MYO18A, PFKP, RANBP1, UNC13B, ACTL6B, and a second GTEx set (CAMK2B, KALRN, SYT7, …). They "mined the database for cryptic exons, removed the TDP-43-related samples, and searched for new associations", and from studies "entirely unrelated to TDP-43 or neurodegeneration" identified **ciclopirox olamine (CPX)**, an FDA-approved antifungal, as an inducer, attributed to heavy-metal toxicity and oxidative stress. Also found **SRSF3 knockdown** acting with TDP-43 to repress cryptic exons. | **(a) and (b) of route 1, on the same index (Snaptron), with an overlapping gene panel including our two primary genes.** |
| Jeong, Ling, …, Wong. *Mol Neurodegener* 2017, PMID 28153034 | Cryptic exons are largely cell-type-specific between mouse stem cells, neurons and myocytes. | Pre-empts the premise that one panel transfers across cell types. |
| Xie, …, Donnelly. bioRxiv 2025, PMID 40291645 | Context-dependent TDP-43 interactome plus a **functional screen identifying TDP-43 regulators**; SRRM2 loss promotes mislocalisation; "precise modulation of TDP-43 or HNRNPC can rescue cryptic exon splicing". | The suppressor/modifier question, by cell-based screening rather than archive mining. |
| Mamede, …, Ayala. *PLoS Biol* 2026, PMID 41875078 | Quantitative cell-based reporter of aggregation *and* loss of function; reducing ataxin-2 "decreases aggregation and restores TDP-43 activity"; platform offered "for identifying factors that modulate the aggregation-to-dysfunction transition". | Same, with a purpose-built reporter. |
| Martin-Linares, …, Ling. bioRxiv 2026, PMID 42926575 | Same lab fine-tunes genomic models on rare splicing events to find a new TDP-43 pathology biomarker. | The group is still actively extending this line. |

Supporting detail from the verbatim text: a sample counts as cryptic-positive at "PSI average for
cryptic junctions … greater than or equal to 5%"; for HDGFL2, 29,200 of ~316,000 SRA samples had the
junction detectable and "only 55 samples (0.19%)" were positive, "almost exclusively in cases of
TDP-43 manipulation, dysregulation, or depletion"; by contrast "4.6% of human SRA samples were
positive for the cryptic splice site in STMN2", and the authors warn the STMN2 cryptic exon "should
not be used as a measure of TDP-43 depletion in these neuroblastoma cell lines, and perhaps others".
**[unverified]** the follow-up cell work reports N-acetylcysteine and PYR-41 *decreasing* inclusion
while proteasome and neddylation inhibitors increase it.

## Interpretation

**Route 1 as framed is not novel.** By the pre-specified rule, (a) archive-scale scanning and (b)
use of that scan to find perturbations are both published, by the Ling/Wong group, on the same
Snaptron index this project would have used, with a panel that already contains STMN2 and UNC13A.
Building our own sweep would reimplement a public tool. Component (c), suppression, is separately
occupied by two 2025–2026 cell-based modifier screens (HNRNPC, SRRM2, ataxin-2) that test
suppressors directly rather than inferring them from archives.

Two findings in that paper also bear on this project independently of novelty, and neither is
comfortable. First, the STMN2 cryptic junction is positive in **4.6%** of human SRA samples —
orders of magnitude above HDGFL2's 0.19% — and the authors explicitly caution against reading it as
TDP-43 depletion in some cell lines. Our pipeline treats the STMN2 junction as the primary marker
and its recovery gate rests on it; that gate is sound as a *technical* control (positive 79, negative
0 reads in run 49572433497) but this is a reason not to treat STMN2 positivity as evidence of
TDP-43 loss outside the tissue context where it was validated. Second, cryptic exons are
cell-type-specific (PMID 28153034), which undercuts the feasibility premise flagged in QUESTION.md:
the non-neuronal expansion that would have made an archive sweep statistically powerful is exactly
where the neuronal panel does not transfer.

Residual gaps that survive this check. **None is pre-registered and none is recommended for launch**
without a further decision:

1. **Systematic ranking rather than inspection.** The published screen removed TDP-43-related samples
   and inspected top-20 heatmaps; **[unverified]** no formal archive-wide statistical ranking with a
   stated null is described. A pre-registered, fully ranked sweep with a defined null and
   multiple-testing control would be a methodological improvement, not a new biological question, and
   its value depends on reading the Methods verbatim first to confirm the gap is real.
2. **Suppressors mined from archives.** The published mining found an *inducer*; suppressors have so
   far been pursued in cell screens. Asking which public conditions *lower* inclusion where baseline
   is non-zero is a different query, but it is weak by construction: suppression can only be measured
   where cryptic inclusion is already present, which is mostly TDP-43-manipulation samples — the very
   samples the published screen excluded, and in which suppression is trivially explained by the
   manipulation being reversed or incomplete.
3. **The SRSF3 lead.** SRSF3 knockdown co-represses cryptic exons with TDP-43. Whether SRSF3 levels
   track cryptic burden in postmortem ALS tissue is not addressed by that paper and is answerable
   from data this project already handles. This is the cheapest and most concrete residual item, and
   it is a correlation question, not a mechanism.

## Limitations

- PubMed-indexed literature only; recall is bounded by the 20 Boolean queries listed. A missing hit
  is not proof of absence.
- The decisive paper was read partly through a model-made summary; items marked **[unverified]**
  could not be checked against its wording, including the exact screening thresholds (the summary
  reports a PSI >15% rule that conflicts with the verbatim 5%) and the suppression experiments. The
  Methods, Discussion and Supplementary Table S1 were not read.
- SnapMine itself was not queried; no claim here rests on running it.
- No reanalysis was done. Nothing here changes any count, gate or conclusion in this repository.
- This check does not evaluate whether the published findings are correct; it establishes only that
  the question is occupied.

## Next experiment / decision for the owner

Do not pre-register route 1. The strategy question it was meant to open — finding perturbations that
modulate TDP-43 splicing function from public data — has a public tool and an active group behind it.

If the owner wants to continue in this direction, the ordered options are: (i) read the SnapMine
Methods and Supplementary Table S1 verbatim to confirm gap 1 before any code (zero cost, one task);
(ii) take up the SRSF3 correlation question (gap 3) as a pre-registration in its own right; or
(iii) drop the archive-sweep direction and return to the collaborator route, which remains the only
path to a functional test and needs explicit owner approval for any contact.

No spend, launch, outreach or publication is proposed or authorised by this report.
