# Search for a human neuronal TDP-43 loss/restoration RNA-seq series — criteria fixed before searching

*17 December 2026. Written before any query. Zero cost; metadata only.*

**Purpose.** This search checks whether the main restart condition of the paused recovery line now exists in public data (BACKLOG, five-gene panel restart condition 2). It finds an input; it is not an analysis.

## Admission criteria

| Code | Criterion | Required? |
|---|---|---|
| C1 | Human neurons (iPSC-derived or primary). Not HeLa, HEK, SH-SY5Y or other non-neuronal or tumour lines, not mouse. | Yes |
| C2 | A TDP-43 loss phase, verified by protein or RNA. | Yes |
| C3 | A restoration phase (dox withdrawal, degron/PROTAC washout, re-expression, ASO washout) with ≥1 time point after restoration begins. | Yes |
| C4 | Never-depleted (or baseline) control processed at the recovery time point. | Graded |
| C5 | Public RNA-seq with reads or junction counts (not only RT-qPCR or gene-level tables). | Yes |
| C6 | ≥2 independent units (differentiations, donors or lines) per arm, as stated by the source. | Yes; "unclear" goes in a separate class |
| C7 | Nuclear TDP-43 abundance or function measured at the recovery time point. | Graded |

**Outcome classes.** *Admissible*: C1, C2, C3, C5 and C6 met. *Partial*: C1–C3 met but C5 or C6 unmet or unclear (record what is missing). *Rejected*: any of C1–C3 unmet.

**Already screened; not counted as new.** GSE136366 (HeLa KO/re-expression), Luan rNLS8 mouse (PRJNA1298393), GSE245513 (gapmers + compound, no TDP-43 restoration), Dattilo Halo-TDP recovery (RT-qPCR, not deposited), Xie (PMC12026901).

**Sources and stop rule.** GEO DataSets (series) and PubMed via E-utilities, plus bioRxiv through PubMed indexing. A fixed query list is run once. Every candidate title is screened, and full records are read only for candidates that pass the title screen. No reads are downloaded, and nobody is contacted. The search stops when the list is exhausted; there is no open-ended expansion.

**What a hit changes.** An *admissible* series would let the owner decide whether to restart the recovery line. Without one, the pause stands and the absence is recorded with its date.
