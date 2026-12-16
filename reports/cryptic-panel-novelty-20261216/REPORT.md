# Novelty check: multi-event cryptic-exon panel to explain STMN2-cryptic-negative ALS spinal cord — 16 December 2026

**Literature check only. No reads, no server, no spend, no new molecular result.** Requested by the
owner ("Novelty check panel") as the gate before pre-registering route B from the 16 December
review: extend the NYGC lumbar-cord cohort run from STMN2/UNC13A to a panel of TDP-43 cryptic exons
to ask whether STMN2-cryptic-negative ALS libraries (such as SRR12167460, 0 cryptic / 191 canonical
in run 49572433497) carry other cryptic exons.

## Question and decision rule (fixed before searching)

Is a per-library, multi-event TDP-43 cryptic-exon panel/score in bulk postmortem ALS spinal cord —
including (a) sensitivity of STMN2 versus other events, (b) regional (cervical/lumbar) differences
and (c) heterogeneity between cases — already published?

- If a published study already reports (a)–(c) on the same NYGC cohort, route B is **not novel**;
  spending the cohort envelope on it would be a replication and needs a different justification.
- If only partially covered, state the residual gap precisely before any pre-registration.

## Method

PubMed through NCBI E-utilities (`esearch`, relevance sort), 20 queries combining cryptic
exon/splicing, TDP-43, spinal cord, postmortem, panel/score/burden, region, heterogeneity, specific
events (HDGFL2, KALRN, AGRN, CAMK2B, ELAVL3, SYT7, AARS1, RBM26, NCKAP1) and biomarkers. Queries,
hit counts and top PMIDs: [`pubmed_queries.json`](pubmed_queries.json); 65 screened titles:
[`screened_titles.tsv`](screened_titles.tsv); script: [`pubmed_search.py`](pubmed_search.py).
Abstracts were read for the closest hits. The full text was read only for Brown et al. 2025, the one
open-access preprint (PMC12667841), searched by keyword rather than read end to end. Not
searched: Europe PMC preprints beyond those indexed in PubMed, conference abstracts, patents.

## Evidence

| Study | What it already reports | Overlap with route B |
|---|---|---|
| Brown, Zanovello, …, Humphrey, Keuss, Fratta. bioRxiv 2025, PMID 41332610 (NYGC ALS Consortium co-authors) | Uses the **NYGC ALS/FTD consortium, 1,945 cortex and spinal-cord samples (457 cases, 121 controls)** plus RiMOD-FTD. Ranks ~3,900 cryptic events for sensitivity/specificity in tissue; "STMN2 CE was the most commonly detected single event in the spinal cord". Builds a **composite cryptic burden score** (summed normalised PSI of predictive events) that outperforms single events in ALS tissue. **Lumbar cord has the highest burden vs thoracic and cervical**; lumbar-cord burden correlates weakly with motor cortex in the same cases (ρ = 0.15, p = 0.017). NMD masking of events such as UNC13A. | (a), (b) and much of (c), same cohort. |
| Kanagawa, Takegawa-Araki, Tamura. *Neurobiol Dis* 10 Dec 2026, PMID 43166555 (abstract only; not open access) | Composite TDP-43 perturbation-derived splicing score (iPSC-neuron events + nonlinear ML) across postmortem spinal-cord transcriptomes; separates sporadic ALS from controls **across independent cohorts and spinal-cord regions**, correlates with disease duration and TDP-43 pathology burden, outperforms single events. Comparable scores arise from different event combinations; **exploratory subgroups driven by STMN2-, RBM26- or NCKAP1-associated splicing**. | (a)–(c), including STMN2-independent cases. Cohorts not verified from the abstract. |
| Newton et al. 2026 (already in this repository, `reports/evidence-lineage-gate-20261211`; `reports/aars2-junction-support-20261215`) | Cross-context meta-analysis of 1,778 profiles; publishes per-profile `STMN2_1` and `AARS_2` values in lumbar cord. | The AARS1 event is already published; not a new event for this project. |
| Cao et al. *Neurobiol Dis* 2023, PMID 37527763 | qPCR-validated panel of TDP-43-regulated events discriminates ALS motor cortex from controls. | Panel concept in ALS tissue (cortex). |
| Ikegami et al. *Acta Neuropathol Commun* 2026, PMID 42983891 | STMN2 and UNC13A cryptic RNA differ by TDP-43 pathology subtype (Type 2b highest) in ALS motor cortex; ρ = 0.58 between them. | Heterogeneity in cortex, by qPCR. |
| Trautwig et al. *Cell Rep* 2026, PMID 41860868 | Cryptic-exon burden subtyping (hippocampus, LATE/AD). | Burden-score concept, other disease. |

Searches for AARS1 + TDP-43 cryptic splicing returned no hit. One 2026 mouse/cell paper reports
increased AARS1 *expression* after TDP-43 loss (Zhang et al. *Neurotox Res*, PMID 42029805); that is
not a splicing result. AARS1 is not mentioned in the Brown 2025 full text. The supplementary event
list was not checked.

## Interpretation

**Route B as framed is not novel.** Points (a)–(c) on bulk ALS spinal cord, on the same NYGC
cohort, are already reported by Brown et al. 2025. Kanagawa et al. 2026, published six days ago,
explicitly addresses individual heterogeneity, including cases not driven by STMN2. Running about
40 NYGC lumbar libraries through our pipeline with a panel would be a smaller, independent-pipeline
replication of published results, not a scientific advance. The regional part of route C (cervical
versus lumbar) is also partly covered (Brown Extended Data Fig. 4A).

Residual gaps that survive this check. These are candidates only and none is pre-registered:

1. **A falsification test of the Kanagawa subgroups.** The authors label the STMN2-, RBM26- and
   NCKAP1-driven subgroups exploratory. A pre-registered test would ask whether they reappear with a
   different, junction-level counting method and frozen event definitions. Value: confirming or
   refuting a fresh claim. Limits: replication, not discovery; we first need their cohorts and event
   coordinates (the full text is not open access), and the samples are probably not independent of
   NYGC.
2. **Within-donor cervical–lumbar discordance (GSE272626).** Brown compares regions across cases.
   A paired within-donor contrast is a narrower design, and our own power estimate is 39%. This is a
   marginal gain.
3. **The AARS_2 signal in STMN2-zero lumbar profiles.** The event is published (Newton 2026). Only
   whether its single-junction support is real at read level remains open. This is a quality-control
   question, answerable at zero cost from the sealed archive of run 49572433497 if the owner provides
   the key.

## Limitations

- PubMed-indexed literature only; recall is bounded by the 20 queries listed. A missing hit is not
  proof of absence.
- Kanagawa 2026 was read only as an abstract; its cohorts, regions and events are unverified.
- Brown 2025 is a preprint; its findings are not peer-reviewed. This check does not validate it.
- No reanalysis was done; nothing here changes any count in the repository.

## Next experiment / decision for the owner

Do **not** pre-register route B or spend the cohort envelope on it. Options, from cheapest to most
expensive: (i) close the AARS_2 read-level question from the existing sealed archive (0 EUR, needs
the owner's key); (ii) obtain the Kanagawa 2026 full text (owner access) and decide whether a
falsification test of its subgroups is worth a pre-registration; (iii) give priority to routes that
need genuinely new data, such as the matched-history circUNC13A contrast. A Dattilo et al. 2026
preprint, "TDP-43 dysfunction induces cryptic circular RNAs in ALS/FTD" (PMID 42779765), is now
public and should be read before the unsent collaboration brief is revised. Any outreach still needs
explicit owner approval.
