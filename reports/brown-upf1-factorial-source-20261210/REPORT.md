# Brown TDP-43 × UPF1 factorial source audit

**10 December 2026 · Metadata eligibility decision.** The 16-library roster is public and the four intervention arms are verified. Admission for the replicate-level UNC13A versus STMN2 interaction remains pending verified biological preparation and batch assignments. No RNA outcomes or raw reads were processed.

## The comparison

Estimate how UPF1 depletion modifies the TDP-43 depletion contrast for each prespecified cryptic event, and compare those two interactions on an explicitly defined junction-support scale. Brown et al. already report different UPF1/NMD responsiveness between UNC13A and STMN2. This would be a source-level reanalysis of the same experiment. It is an alternative genetic perturbation to the proposed Zeng analysis, not an independent replication of Brown or a direct estimate of the fraction degraded by NMD. [Brown et al., Figure 2 and Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC12667841/pdf/#page=17) · [Zeng source gate](https://github.com/luisceb1/ela-research/pull/114)

## Evidence

| TDP-43 condition | UPF1 condition | Runs | GEO representation |
|---|---|---:|---|
| Control | Control | 4 | Same four BioSamples and experiments have separate GSM aliases in both GEO series |
| Control | Depleted | 4 | GSE296063 |
| Depleted | Control | 4 | GSE296710 |
| Depleted | Depleted | 4 | SRA/ENA in PRJNA1256902. Neither of the two GEO rosters contains this arm |

The [reconciled roster](libraries.tsv) links all 16 unique SRR, SRX and BioSample accessions. Public BioSamples identify WTC11 cortical i3Neurons, compatible collection age of seven days, and the expected two-guide treatment in every arm. NCBI RunInfo and all 16 ENA experiment records agree on the library labels and instrument. The submitted labels 1–4 recur in each arm. The inspected records and paper describe the source line and intervention, with no sample-to-differentiation, preparation or experimental batch map. The instrument model, submission date, shared source line and repeated replicate labels cannot establish shared batches, paired blocks or independent differentiations. The design is currently unresolved. No batch-by-treatment alias is established, unlike the documented alias in [Sinha #124](https://github.com/luisceb1/ela-research/pull/124).

The two GEO supplement headers identify per-library **gene** counts. The pinned analysis code uses `nmd_or_not_upf1.csv` for the published figure with four condition labels. Both that table and `upf1_filtered_table.csv` expose group mean and SD for junction PSI and have no sample-specific columns or junction counts in the audited schema. Three other UPF1 exports checked at header level hold differential gene expression summaries. These accessible tables cannot supply the prespecified per-library junction contrast. Scope is limited to the inspected files. [GSE296063](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE296063) · [GSE296710](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE296710) · [Pinned author figure code](https://github.com/frattalab/cryptic_biology/blob/80fa3d70418a4665a85d414e33c7c470a9312086/main_fig.Rmd#L383-L393)

The full roster contains **166,271,288,934 compressed FASTQ bytes**. The four smallest libraries across the four arms sum to **37,885,429,867 bytes** even without a block constraint. This is a lower bound before alignment and scratch space. It does not choose libraries for the pilot.

## Reproduction

`python reports/brown-upf1-factorial-source-20261210/audit_roster.py SOURCE_DIR > libraries.tsv` produces the roster using the standard library. Save the named technical metadata responses in `SOURCE_DIR` and the [ENA experiment XML records](https://www.ebi.ac.uk/ena/browser/api/xml/SRX28618433) for the TSV's SRX accessions as `experiments/SRX….xml`. The script reconciles arm identities, sample aliases, instrument, layout and mate sizes. It never uses the shared suffix as a block identifier.

| Input | SHA-256 of audited response |
|---|---|
| [`runinfo.csv`](https://trace.ncbi.nlm.nih.gov/Traces/sra-db-be/runinfo?acc=PRJNA1256902) | `f7de5544fe65730b3ab2e0fe1daf2faddce700d19f9a05fe87a5d9883e8a153f` |
| [`ena.tsv`](https://www.ebi.ac.uk/ena/portal/api/search?result=read_run&query=study_accession%3D%22PRJNA1256902%22&fields=run_accession%2Csample_title%2Cfastq_bytes&limit=200) | `57ae7bc747175740b6e87d0d362e7300374391ec45c531dd6c43ff970581e38d` |
| [`biosample.xml`](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=biosample&id=48206741,48206742,48206743,48206744,48206745,48206746,48206747,48206748,48206749,48206750,48206751,48206752,48206753,48206754,48206755,48206756&retmode=xml) | `a71675258b5d610e1dae1693158047190020aaee215ee9f4d9b3ff879b3a8e7c` |
| [`GSE296063.txt`](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE296063&targ=gsm&form=text&view=full) | `f50d96db1a195058cb1766027babf98fd5ec04fecd94d52bd6cd7332345e4e61` |
| [`GSE296710.txt`](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE296710&targ=gsm&form=text&view=full) | `18e5c4dc22d26908bab61536563484489a7847f1c0c0e4d261ae9f42b543cdd3` |

Digest of the 16 experiment XML SHA-256 strings, one per line in ascending SRX order, with a final newline: `695781a5a1a6eeab1b3285316457f1fc6cef7e7d25ed93bf2539023770bc0874`. The ENA filereport route timed out. The ENA search endpoint recovered the library sizes. The Europe PMC full-text XML route also timed out. The paper's Methods were checked in the indexed PDF.

## Decision before a pilot

Require a run-to-differentiation and batch map with `run_accession`, `independent_differentiation_id`, `library_preparation_batch` and `sequencing_batch`, plus confirmation of what the labels 1–4 denote within and across arms. Check whether the documented design identifies the interaction after allowing for batch-dependent UPF1 effects. If the design passes, select one library per arm within a verified common block when available and fix the counting and coverage criteria before any downselection by target outcomes. Use the existing sealed junction definitions and assess the two UNC13A cryptic edges separately. That quartet would check detectability only. An interaction analysis needs the eligible independent preparations and a prospective estimate and uncertainty plan. The four-sample pilot remains on hold.
