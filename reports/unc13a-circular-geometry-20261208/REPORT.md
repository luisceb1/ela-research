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