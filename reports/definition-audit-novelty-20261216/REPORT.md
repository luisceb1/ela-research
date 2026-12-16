# Novelty check: audit of TDP-43 cryptic-event definitions — 16 December 2026

**Literature check only. No reads, no server, no spend, no new molecular result.** The two pre-tests this
report recommends were subsequently executed: see [PRETESTS.md](PRETESTS.md), which closes the route.
Requested by the
owner as the gate before pre-registering a "verification as the product" route. Question and
decision rule fixed in writing before searching: [QUESTION.md](QUESTION.md).

## Method

PubMed via NCBI E-utilities (`esearch` relevance sort, `esummary` titles): 18 field-tagged Boolean
queries crossing TDP-43/TARDBP with cryptic splicing and, in turn, coordinates/builds/liftover,
harmonisation, benchmarking/concordance, reproducibility, catalogues, quantification/PSI, event
definitions, pipelines, biomarker scores, errors/pitfalls, STMN2 and UNC13A assay design,
detection sensitivity, annotation inconsistency, splicing-quantification benchmarks, meta-analysis,
PCR concordance, and cross-study comparison. Queries and counts:
[`pubmed_queries.json`](pubmed_queries.json); 42 screened titles:
[`screened_titles.tsv`](screened_titles.tsv); script: [`search.py`](search.py). Four abstracts read
in full ([`abstracts_closest.txt`](abstracts_closest.txt)) plus one review
([`abstract_review.txt`](abstract_review.txt)). One web search was used to characterise a code
repository referenced by the leading source. A bounded feasibility probe fetched two PMC article
pages to see whether coordinate-bearing supplements are retrievable.

Several queries returned **zero** hits, which is itself informative: benchmarking/concordance (0),
errors/artefacts/pitfalls (0), meta-analysis or systematic review (0), and PCR
validation/concordance (0), all within TDP-43 cryptic splicing.

## Evidence

| Study | What it reports | Relation to the audit |
|---|---|---|
| **Lobato-Fernandez et al. "EPBAM: annotation-robust detection of alternative splicing events and a systematic benchmarking of current tools." *Brief Bioinform* 2026, PMID 42847769** | Benchmarks seven AS tools against RT-PCR-validated, simulated and SIRV spike-in ground truth under complete, incomplete and overloaded annotations. States the premise directly: AS analysis "remains challenged by **inconsistent event definitions across tools** and by the sensitivity of quantification methods to annotation quality", and concludes "annotation quality substantially drives tool performance". | **Establishes the general phenomenon.** We would not be discovering that event definitions change results. Generic, not TDP-43-specific. |
| **Koide et al. "Quantifying subpercent nuclear TDP-43 loss … using junction-specific cryptic exon RT-qPCR." *FEBS Lett* 2026, PMID 41121980** | A junction-spanning STMN2 cryptic-exon assay "revealed a **42-fold CE increase in ALS motor cortex, previously missed by conventional primers**"; detection to 0.16% deficient cells; explicitly aims at "standardizing measurements". | **The closest thing to component (b), in the same events.** Definition/assay-design choice changes the answer by 42-fold. But it is RT-qPCR primer design, not computational junction coordinates, is a single assay comparison rather than a cross-study audit, and is framed as assay improvement. |
| Cao et al. *Neurobiol Dis* 2023, PMID 37527763 | Derives TDP-43 loss-of-function markers in brain pericytes, qPCR-validates them, compiles a "differential exon usage panel" with established markers, and publishes an interactive database alongside seven previously meta-analysed depletion datasets. | Aggregates **datasets and events**, not definitions across publications. Nearest existing panel-harmonisation effort. |
| Sinha, …, Ling, Wong. "TDP-43: [GU]-ardian of the transcriptome." *Mol Neurodegener* 2026, PMID 42135847 | Review that curates "datasets from human tissues and experimental models, focusing on cryptic splicing to provide a resource". | Curates **datasets**, not coordinates. Authors declare filed biomarker patents. |
| Brown et al. bioRxiv 2025, PMID 41332610 | Ranks ~3,900 cryptic events for sensitivity/specificity and builds a composite burden score across 1,945 NYGC samples. | Defines its own event set once; does not compare definitions with other studies. Establishes the biomarker stakes, component (c). |
| Humphrey et al. *BMC Med Genomics* 2017, PMID 28549443 | Original discovery/quantification pipeline for cryptic exons. | Source of many downstream definitions; not an audit of them. |

**Feasibility probe (bounded, two fetches).** Brown et al. 2025 publishes, on its PMC record,
`media-1.xlsx`, `media-2.csv`, a supplement PDF, **two public code repositories**
(`frattalab/cryptic_biology`, `frattalab/junction_explorer`) and a **Zenodo record (15977268)**. So
for the single most important source, coordinate-bearing artifacts are retrievable. Against that:
the second fetch (Humphrey 2017, PMC5446763) returned a **reCAPTCHA challenge page** rather than the
article, and this project has repeatedly been blocked by inaccessible supplements (Ling 2016, Attig
2018 S1–S4, the Guo supplement, Kanagawa full text). `junction_explorer` **could not be
characterised**: a web search found no documentation for it, and this session's GitHub access is
scoped to this repository, so its contents were not read. Whether it already provides a harmonised
coordinate reference is **unverified and is the single biggest open question for this route.**

## Interpretation

By the pre-specified rule, this is the **"only (a) partly published" branch: the route survives, but
substantially narrowed.**

- **(a) Cross-study comparison of event definitions: not found.** No study compares the coordinates
  and junction definitions used for the same named cryptic events across independent publications.
  The nearest efforts curate datasets (Sinha 2026) or compile panels (Cao 2023).
- **(b) Numerical consequence: not found for computational coordinates, but the ground is taken
  twice over.** EPBAM 2026 establishes the general principle explicitly, and Koide 2026 demonstrates
  a 42-fold consequence of definition choice in the STMN2 cryptic exon itself. The remaining
  contribution is narrower than the route's original framing: not "definitions matter" — that is
  published — but "do the published computational definitions actually agree, and what follows if
  they do not".
- **(c) Biomarker relevance: established by others**, which makes the motivation sound but not ours.

**The honest risk is not novelty, it is the finding space.** If the leading studies all trace their
coordinates to the same origin — plausible, since Humphrey 2017 is a common ancestor and groups cite
each other — then the audit returns "definitions are consistent", which is a weak result. The route
is only worth real effort if definitions actually diverge. That is cheaply testable before any
pre-registration, and this repository already holds an exact GRCh38 event contract (14 edges from
the five-gene panel, with a strand correction and a one-base UNC13A fix already recorded) to test
against.

## Limitations

- PubMed-indexed literature only; recall bounded by the 18 queries listed. A missing hit is not
  proof of absence. Europe PMC preprints not indexed in PubMed, conference abstracts and patents
  were not searched — and two of the cited authors declare filed biomarker patents, so patent
  literature may matter here more than usual.
- Abstracts were read for five sources; **no full text was read for this check**, so a
  definition-comparison buried in a methods section or supplement would have been missed.
- The feasibility probe is two page fetches, not an attempt to extract any coordinate.
- `frattalab/junction_explorer` and the Zenodo record were not inspected. Either could already
  contain the harmonised reference this route would build.
- This check does not assess whether the published definitions are in fact correct; that is the
  audit itself.

## Next experiment / decision for the owner

**Do not pre-register the audit yet.** The cheap, decisive pre-test first, in this order:

1. **Inspect `frattalab/junction_explorer` and Zenodo 15977268** to establish whether a harmonised
   coordinate reference already exists. If it does, the route closes here. This needs the repository
   attached to a session, since GitHub access is currently scoped to this project.
2. **A bounded three-source coordinate comparison** for one event — STMN2, the best-documented —
   against this repository's existing frozen contract: Brown 2025 (`media-*` supplements), Koide
   2026 (assay design) and the five-gene panel. If all three agree exactly, the finding space is
   empty and the route closes without a pre-registration. If they diverge, pre-register the full
   audit with the divergence as its first documented instance.

Both steps are zero cost. Neither is authorised to extend into contacting any author, and no spend,
launch, outreach or publication is proposed here.
