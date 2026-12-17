# Human neuronal TDP-43 loss/restoration RNA-seq series — search result

**17 December 2026. Zero cost; metadata and abstracts only.** The criteria were committed before any query ([CRITERIA.md](CRITERIA.md), commit `81ebc38`). Hashes are in [SHA256SUMS](SHA256SUMS).

## Verdict

**No admissible series was found.** No public RNA-seq series meets C1 (human neurons), C2 (verified TDP-43 loss), C3 (restoration phase) and C5 (public reads or junctions) together. The pause stands. This absence is dated 17 December 2026 and covers only the sources below.

## What was searched

1. **GEO, fixed queries ([round1/](round1/)): 5 queries, 13 series.** Too narrow. GEO's tokenisation of "TDP-43" returned very few series, so this round is a record, not evidence of absence.
2. **GEO enumeration (deviation from CRITERIA, recorded here).** Every human series matching `TDP-43 OR TARDBP OR TDP43`: 227 series ([geo_titles.tsv](geo_titles.tsv)), all retrieved. A keyword screen for restoration terms (recovery, restore, re-express, washout, withdrawal, reversal, degron, PROTAC, dTAG, auxin, Halo, time course, rescue, inducible, doxycycline, persist) selected 21. Each was screened by title and summary.
3. **PubMed: 10 queries, 22 titles** ([pubmed_titles.tsv](pubmed_titles.tsv)). bioRxiv only as indexed by PubMed.

## Closest candidates

| Source | C1 | C2 | C3 | C5 | Class | Why |
|---|---|---|---|---|---|---|
| GSE290436 (PMID 40704991), inducible NES-tagged mislocalisation of endogenous TDP-43, iPSC motor neurons | yes | yes (mislocalisation) | **no** | gene counts; reads on PRJNA1228024 | Rejected | One time point (day 40), mislocalised vs nuclear; no restoration arm. |
| Huang 2024 (PMID 38941189), stress-induced nuclear TDP-43 condensation | partly (abstract says "including neurons") | yes (transient inactivation) | **yes, possibly**: "persisting" STMN2 splicing after stress | **not found**: no GEO series by author or topic; full text not open access | Partial, unverified | The closest design, but no public sequencing data was found. Stress is not depletion, and condensation is not loss of nuclear protein. |
| GSE157467, transient stress in pluripotent-stem-cell motor neurons, persistent mRNA mislocalisation | yes | no TDP-43 loss phase | stress recovery | yes | Rejected | Stress-granule model, not TDP-43 loss/restoration. |
| GSE214017, VCP inhibition reverses mRNA redistribution in ALS iPSC motor neurons | yes | mutation-related mislocalisation, not verified loss | drug reversal | yes | Rejected | Not a TDP-43 loss/restoration design. |
| GSE296716, SLAM-seq in i3 cortical neurons after TDP-43 knockdown | yes | yes | no | yes | Rejected | RNA turnover after knockdown, without restoration. |
| GSE245513 / GSE250255, CA oligonucleotides | yes | yes | no (compound correction, not TDP-43 restoration) | yes | Already screened | See the five-gene panel report. |

Already excluded under CRITERIA: GSE136366 (HeLa), Luan rNLS8 (mouse), Dattilo Halo-TDP (RT-qPCR, not deposited), Xie.

## Limitations

- GEO and PubMed only. ArrayExpress/BioStudies text search, ENA free text, Synapse/AnswerALS and bioRxiv-only preprints were not searched.
- Keyword screening of 227 GEO series can miss a series whose summary does not describe restoration.
- Huang 2024 was judged on its abstract only. Its full text may describe a deposit under another accession.

## What would change this

An admissible series, or the Huang 2024 data availability statement naming a sequencing deposit with a recovery time point in human neurons. Checking the latter needs the full text (Cell Reports; possibly accessible to the owner). Otherwise nothing is scheduled.

**Owner decision, 17 December 2026:** the Huang 2024 full text will not be sought. The search is closed with no admissible series.
