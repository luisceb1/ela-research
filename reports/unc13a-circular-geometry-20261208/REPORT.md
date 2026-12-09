# UNC13A circular/linear event identity and temporal evidence — 2026-12-08

Evidence category: documentary cross-study comparison and annotation-derived candidate geometry, not an observed BSJ, independent replication or new mechanistic finding.

## Scope decision

GSE344875/PXD083082 candidate closed on PR #115 (published iPSC cryptic non-detection). GSE299341 is a relevant soma/neurite TDP-43 perturbation but its existing per-library-count and RNA-unit gates remain blocked (reports/gse299341-junction-schema-20261115/REPORT.md and reports/gse299341-artifact-inspection-20261115/REPORT.md). Do not reopen. The Zeng factorial gate remains pending. Focus on the circular UNC13A event only.

## Primary sources and overlap

- Preprint DOI [10.64898/2026.09.17.752342](https://doi.org/10.64898/2026.09.17.752342), [PMC13596441](https://pmc.ncbi.nlm.nih.gov/articles/PMC13596441/), Fig. 4A–C and results: exons 21–30 circUNC13A; after TDP-43 restoration, approximate 24-hour retention 80% circular and 40% linear CE, each relative to its own initial level. Their normalized retention ratio is approximately 2; not an absolute molecular ratio, exact half-life or independent effect. This work reuses E-MTAB-15433 and PRJNA1256902; do not treat those libraries as an external replication or reprocess the completed study.
- Zhu et al. preprint DOI [10.64898/2026.09.17.752169](https://doi.org/10.64898/2026.09.17.752169), user-supplied v1 manuscript, posted 20 September 2026, printed lines 184–194: exon 30-to-21 BSJ adjacent to the linear intron-20 CE; reported linear CE NMD sensitivity versus relative circRNA resistance. Lines 218–237 and 660–675: Fig. 3A decay (2 biological replicates), 3B differentiation (3), 3C nuclear/cytoplasmic fractionation (4), RT-qPCR. Methods lines 427–445: technical duplicates, spike-in normalization for specified assays, Ct=40 for undetermined Ct, circRNA decay not reliably fitted over 24 hours. Different time courses, comparators and assays; no pooled estimate. RNA-seq libraries are poly(A)-enriched versus separate circular-enriched fractions (lines 446–462), not directly comparable absolute RNA abundances. No proof of equivalent biological inputs across studies. No patient-level material used.
- Both describe the same exon-numbered candidate; genomic identity remains conditional on confirming the authors' transcript versions, BSJ coordinates/conventions and assay specificity.

## Executed geometry check

Input: frozen [RefSeq annotation](../source-gate-issue37-20261103/inputs/refseq-hg38.json), git blob 6fe0eea85b0b984256eb04aadf908b41e2a10400, NM_001080421.3, hg38 chr19 minus strand, 44 exons. No new reference retrieval. Reverse genomic order to obtain transcript numbering. Computed on 8 December:

| Exon | start0 | end0 | First transcribed base (1-based) | Last transcribed base (1-based) |
|---|---:|---:|---:|---:|
| 20 | 17642844 | 17642960 | 17642960 | 17642845 |
| 21 | 17641392 | 17641556 | 17641556 | 17641393 |
| 30 | 17630144 | 17630288 | 17630288 | 17630145 |

Internal control: derived intron 20–21 half-open interval [17641556,17642844) matches both boundaries of research/references/unc13a_targets_sealed.json exactly. Predicted exon 30 donor last exonic base 17630145 → exon 21 acceptor first exonic base 17641556, both 1-based, minus strand. Genomic span [17630144,17641556) in 0-based half-open coordinates. This is a geometric candidate, **not an experimentally observed or author-verified BSJ**; do not enter it into a linear-junction counter or infer internal circRNA exon composition from the endpoints alone.

Reproduce with Python from repository root:
```python
import json
from pathlib import Path
src = json.loads(Path("reports/source-gate-issue37-20261103/inputs/refseq-hg38.json").read_text())
t = next(x for x in src["ncbiRefSeq"] if x["name"] == "NM_001080421.3")
assert t["strand"] == "-"
starts = list(map(int, filter(None, t["exonStarts"].split(","))))
ends = list(map(int, filter(None, t["exonEnds"].split(","))))
assert len(starts) == len(ends) == 44
def exon(n):
    return starts[-n], ends[-n]
a, b, c = map(exon, (20, 21, 30))
sealed = json.loads(Path("research/references/unc13a_targets_sealed.json").read_text())
assert [b[1], a[0]] == sealed["junctions"]["canonical"]
print({"donor_last_exonic_1based": c[0] + 1,
       "acceptor_first_exonic_1based": b[1],
       "span0": [c[0], b[1]]})
```
The equivalent calculation and anchor assertion were executed using the connector-returned JSON in JavaScript; Python listing is a reproducible equivalent, not a separately executed test.

## Next discriminating question (conditional)

At matched measured nuclear TDP-43 activity, can the paired linear CE and circUNC13A measurements distinguish recent restoration from persistent dysfunction better than either alone? Stability alone cannot establish that the circle uniquely measures cumulative exposure. Requires same verified BSJ and linear event, calibrated within-assay measurements from matched independent preparations, TDP-43 protein/activity time course, maintained-KD and control trajectories, biological-unit map, censored Ct handling and independent validation. No pooling separate library enrichment protocols. Predefine estimand, margins, controls, exclusions and held-out unit validation before evaluating target-level data. A reproducible separation between matched current-activity histories would support complementary temporal information in that model; precise negligible separation would weaken it; incomplete normalization, residual production, absent comparison or unverified units render inference indeterminate.

## Stop and existing communication

Source tables S1–S2 of Zhu were requested on 29 November 2026; no response located in the mailbox search on 8 December. Do not duplicate outreach. Neither a replicate-level temporal workbook nor matched recovery experiment suitable for this prospective question has been verified. No FASTQ, external cost, new contact, personal data or public catalog update. No numerical fit or experimental claim. Await concrete source data before further computation.

## Follow-up review — Dattilo Figure 4C temporal design

Primary source: Dattilo et al., DOI 10.64898/2026.09.17.752342, PMCID PMC13596441, PMID 42779765, preprint posted 20 September 2026. Indexed article results and Figure 4C caption confirm two separate protocols: induction over 72 hours and restoration after 14 days of depletion. The two panels use GAPDH-normalized 2^(-delta delta Ct) measurements, setting the 72-hour induction endpoint and the recovery 0-hour point to 1, respectively. Three independent biological replicates are reported; pairing of the circular and linear assays within each preparation and time point is not independently established. The article reports approximately 80% circular and 40% linear retention after 24 hours of recovery, and a slower circular induction. These observations already establish the authors' reported differential persistence; our question is additional temporal discrimination. Separate anchors, assays, residual production and potentially changing normalization prevent concatenating these trajectories, treating their ratio as absolute molecular abundance, or fitting identified degradation rates from the approximate means. No new kinetic fit, simulated experiment or significance test was performed.

Direct checks of the indexed article data-availability section and the bioRxiv supplementary-material URL did not yield an accessible per-preparation Figure 4C workbook. The availability section names sequencing accessions, not a Figure 4C qPCR dataset. This does not establish that numerical source data do not exist. The published exon numbering agrees with the annotation-derived candidate; author-confirmed genomic BSJ endpoints and coordinate convention remain missing.

### Refined contrast and admission

For the narrow within-recovery question, use paired preparation-level log2 relative retention for circular minus linear CE at the fixed 24-hour time point, with each assay normalized to its own matched recovery baseline. This estimates differential relative persistence, not molecular abundance or proof of historical discrimination. Do not equate reported biological replicate count with verified pairing; require exact assay and baseline pairing, raw Ct or calibrated per-preparation relative expression, treatment and time labels, missing/Ct-censoring rules, reference-gene stability and TDP-43 recovery measurements. If time points are destructive samples, require the documented preparation/block hierarchy; do not pretend they are longitudinal measurements of the same cells. A positive contrast in all three verified independent preparations supports descriptive persistence in this source; discordance or unidentified pairing precludes that interpretation. No population inference or claim of precision from three replicates alone.

A genuinely discriminating historical-state test requires two conditions matched for measured **current** nuclear TDP-43 function but with distinct histories, e.g. recovered versus never depleted, or acute versus prolonged depletion with matched current activity. Comparing recovered cells only with maintained knockdown does not isolate historical information because current activity differs. Require matched time/age, controls, independent preparations, calibrated assays, predefined equivalence tolerance for current activity, and a distinct validation cohort before claiming added predictive value of both RNA measurements over either alone. The Figure 4C design is not assumed to supply those controls; first establish what was measured. No threshold tuning or source-dependent fit until a concrete dataset is admitted.

### Concrete enabling input

Request existing source values for Figure 4C (both RNAs, all time points, independent preparation/block identifiers, qPCR normalization and non-detection handling, TDP-43 measurement/recovery controls and BSJ coordinate/annotation convention). Ask whether age-matched untreated and maintained-depletion controls are available. No request for new experimental work or patient data. Correspondence with the corresponding author Pietro Fratta (p.fratta@ucl.ac.uk, published correspondence address) already exists concerning a different Nature Figure 4d analysis; no Figure 4C request was located in the mailbox search. Existing Zhu S1/S2 outreach remains separate. New external correspondence requires explicit authorization. Stop further source searches and computation on this candidate pending a concrete numerical artifact. No additional cost, merge or publication.


### Correspondence status — 8 December 2026

The investigator explicitly authorized the Figure 4C data request. A new email was sent successfully to the corresponding author on 8 December, requesting existing preparation-level qPCR values and normalization, BSJ coordinates/convention, TDP-43 depletion/recovery measurements, matching of preparations and availability of age-matched untreated or maintained-depletion controls. No patient-level data, new experiments, funding or commitments requested. Status: awaiting a substantive response or independently verified numerical source; no duplicate outreach or analysis on this candidate. The earlier recommendation to request the data is now completed. Tests on preceding head fec9abf761d670c5e07c0568ca11250e0f6db48b passed in run 48170045743; the current documentation-only update is distinct from that tested commit. PR remains draft and unmerged; no public findings catalog change.
