# GSE287256 | Cervical junction pilot feasibility

12 December 2026. Methods and public accession metadata only. No raw read acquisition, external molecular outcomes, or external replication.

## Evidence

[GEO](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE287256) describes bulk cervical cord from eight ALS cases and four controls. Matched twelve distinct GEO sample codes and twelve distinct paired runs in ENA by GSM and group. Compressed FASTQ total 84,906,683,243 bytes. Public codes alone do not rule out donor overlap with NYGC. The normalized gene table cannot supply junction counts. Do not mix in related single-nucleus samples.

## Method and failure criteria

Question: among eligible cervical profiles with zero observed cryptic STMN2 junction reads, is bilateral AARS1 cryptic exon support more frequent in ALS? Require documented distinct donors, no discovery-cohort overlap, matched tissue, verified coordinate convention and uniform unique mapping and counting. A missing junction row is not a measured zero. Stop if provenance, coverage or mapping is unresolved. A count of zero does not establish biological absence.

Input CSV header: code,group,st_crypt,st_canon,a_left,a_right,a_canon. GRCh38 flanking exonic bases per [Newton et al.](https://doi.org/10.1186/s44477-025-00013-w), chr8 79611214–79616822 and 79611214–79636802, chr16 70271972–70272796, 70272882–70276486 and 70271972–70276486, in order. Require all 12 roster entries. The old size-only check could accept swapped groups. The validator now rejects swaps.

After manual review only, run python pilot.py counts.csv --qc-confirmed. Exclusions per group in order: positive STMN2 cryptic count, fewer than 30 canonical STMN2 reads, fewer than 100 canonical AARS1 reads. Primary AARS1 event requires at least one read on each side. Do not add sides as independent molecules. Report absolute ALS minus control difference and two-sided Fisher test. Positive direction and p ≤ 0.05 required. Empty arm means unevaluable. Two reads per side and 100 STMN2 canonical reads are separate sensitivity analyses.

## Interpretation and limitations

Only three tables pass with all profiles eligible (ALS positives, control positives): (7,0), (8,0), (8,1). If true conditional probabilities are 50% and 0%, independent samples yield a 9/256 chance of success. With three eligible per arm no table passes. These are hypothetical design checks, not empirical probabilities. Treat this as a feasibility pilot. Do not infer absence from a negative test or cross-region concordance from one region. Prefer an existing count table before raw processing.

## Reproduction

Python 3.12.16 and SciPy 1.17.0. Deterministic. Run python check.py for synthetic controls and scenario outputs (eligible ALS, eligible controls, assumed rates, probability). Run python roster_check.py matrix.gz ena.tsv with the following public inputs. Preserve only aggregate results and public accession labels in this repository.

- https://ftp.ncbi.nlm.nih.gov/geo/series/GSE287nnn/GSE287256/matrix/GSE287256_series_matrix.txt.gz (SHA-256 c6a06358a2191eaa3666c2b8a6ef3f6febc9e020e417ddd9d963d47c40d8110b)
- https://www.ebi.ac.uk/ena/portal/api/filereport?accession=PRJNA1211982&result=read_run&fields=run_accession,experiment_title,library_layout,fastq_bytes,fastq_md5 (SHA-256 0ec0224ed57fd69ff628e58df7dabc97697dd6c02da8d9354bbf57d550111d14)

## Additional cervical lead

ENA SRP064478 lists 15 paired runs (study title: seven ALS and eight controls, cervical tissue), 181,602,312,656 compressed FASTQ bytes. Source https://www.ebi.ac.uk/ena/portal/api/filereport?accession=SRP064478&result=read_run&fields=run_accession,study_title,library_layout,fastq_bytes (SHA-256 ca8b08b96a3567f3c1122ee9be5641b033a71e9889f2b44e833388be4af7b56b). Secondary description https://pmc.ncbi.nlm.nih.gov/articles/PMC12286074/ section 2.8. No eligibility or independence claim. Two attempted recount directory listings returned 404, which cannot establish absence of data. Verify tissue and sample provenance, group mapping and availability of unfiltered junctions. Keep separate from GSE287256 and do not pool. GSE76220 uses laser-captured lumbar motor neurons and is unsuitable for this cervical bulk protocol.
