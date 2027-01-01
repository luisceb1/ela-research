# ALS — reproducible computational research

[Español](README.es.md) · [Public explorer](https://www.cebr.xyz/ela/en) · [Milestones](docs/MILESTONES.md) · [Current findings](docs/CURRENT_FINDINGS.md) · [Reproduction guide](docs/ENGLISH_GUIDE.md) · [Architecture](docs/ARCHITECTURE.md)

Independent, AI-assisted research on the transcriptomic consequences of nuclear TDP-43 loss of function, focusing on **STMN2** and **UNC13A**. The project is directed by Luis Cebrián Fraile and uses public sources. It contains technical reproductions, exploratory analyses, source audits and experimental proposals. It has not demonstrated a new therapeutic target, neuronal rescue or clinical benefit.

## Start here

- **Researcher:** [current evidence and known limits](docs/CURRENT_FINDINGS.md), [milestones and open questions](docs/MILESTONES.md), [public findings](https://www.cebr.xyz/ela/en/findings).
- **Reproducer:** [six-library STMN2 technical replay](reproduction/stmn2-six-libraries/README.md), [evidence and reproduction guide](docs/ENGLISH_GUIDE.md), [experiment catalogue](research/catalog/README.md).
- **Contributor:** [contribution guidance](CONTRIBUTING.md), [architecture](docs/ARCHITECTURE.md), [citation metadata](CITATION.cff).

## Start with the current evidence

**Research status — 30 December 2026.** The owner requested targeted follow-up after the 17 December pause; that work does not automatically reopen earlier closed routes. Recent work includes the [AARS1 protein and cryptic-peptide audit](reports/aars1-protein-20261230/REPORT.md) and the [full-depth GSE349169 analysis](reproduction/gse349169/REPORT.md). AARS1 cryptic splice-edge support was observed in four TDP-43-depleted neuronal lines, with five pair records spanning both edges in three lines; one line missed the prespecified canonical coverage threshold (99/100), so the primary four-line effect was not estimated. The event is already published; detection in these cultures is not independent patient validation. A decrease in total AARS1 protein does not identify a cryptic protein or prove a causal mechanism. A selected four-protein comparison shows that requiring reduced total abundance would exclude HDGFL2, despite reported cryptic-peptide evidence; the source tables do not independently verify fragment identity. These analyses do not demonstrate functional rescue or clinical benefit.

**Earlier evidence — 16 December 2026.** [Five-gene TDP-43 cross-context and recovery audit](reports/tdp43-panel-cross-context-20261216/REPORT.md) consolidates the exact GRCh38 panel, GTEx detectability, NYGC donor-region comparisons, human neuronal gapmer/CA perturbation, and a bounded re-expression/recovery audit. STMN2 and KALRN show strong partial junction-level correction in the examined neuronal cultures; RAP1GAP has a weak, non-replicated-in-lumbar cervical contrast; UNC13A/SYT7 remain coverage- or interpretation-limited. Joint cervical five-gene eligibility was zero, so no classifier was fit. No verified human neuronal baseline–loss–restoration RNA-seq series was admitted; no therapeutic or clinical claim. Aggregate results, coordinate contracts, public input hashes and extraction code are retained. That audit preceded the owner-requested later follow-up; its dataset-specific limits remain.

[Integrated evidence review and critical audit (26 November 2026)](reports/integrated-evidence-audit-20261126/REPORT.md) compares existing results with the primary literature, including the UNC13A measurement discrepancy in GSE304550 and the partial Keuss reproduction.

[Comparative proteomics evidence audit (26 November 2026)](reports/cross-study-proteomics-audit-20261126/REPORT.md) compares five studies (Guise, Feneberg, Chan, Spiteri and Aly), retaining mixed PFKP direction, non-significant contrasts and the limits of pooled UNC13A evidence.

[PFKP context-specific evidence audit and cycle closure (27 November 2026)](reports/pfkp-context-audit-20261127/REPORT.md) records the donor-coverage failure, contrasting RNA and protein observations and limitations of the new analyses. No uniform direction or comparable independent protein replication established.

**Earlier status (12 December 2026).** The [E-MTAB-15433 technical audit](reports/emtab15433-metadata-intake-20261126/FINAL_REPORT.md) covers 16 libraries from one deposited study. The [source review](reports/evidence-lineage-gate-20261211/REPORT.md) explains where published analyses reuse cohorts. The [GSE287256 feasibility pilot](reports/gse287256-feasibility-20261212/REPORT.md) checks public sample labels and statistical power under hypothetical scenarios. Independent biological replication remains unverified.

Read [STATE](research/STATE.md) for recent decisions and [BACKLOG](research/BACKLOG.md) for open questions. The table below summarizes selected earlier work. Later corrections take precedence over historical reports.

| Question | Supported result | Main limitation |
|---|---|---|
| Does the measured STMN2 event have support in GSE252892 KD libraries? | Canonical/cryptic counts: controls 1945/3, 2806/5, 2438/0; KD 253/727, 173/551, 140/556 | One WA01/H1 background; culture/differentiation independence and protein efficacy unverified; no donor-level validation or functional recovery |
| Can public junction counts measure the documented STMN2 event? | The retained junction is supported by literature and genome-chain checks; four cervical ALS libraries with ≥20 cryptic reads map to four donors | A local junction-use proxy, not a calibrated molecular fraction or functional assay |
| Does STMN2 differ between tissues from the same donor? | In 45 eligible ALS donor pairs: cervical higher/tied/lower in 24/14/7; median local-ratio difference +0.368 percentage points | Exploratory, same cohort; composition, batch, selection and unequal coverage remain unresolved |
| Is UNC13A coverage sufficient in the examined data? | Canonical junction coverage is about 22–26 times lower in cervical cord than motor cortex under five library-depth denominators | Unpaired descriptive comparison; the cryptic-read threshold was not reached; this does not exclude all public RNA-seq or greater depth |
| Does the published Keuss Fig.4d block model reproduce? | A [conditional R replay](reports/k26-conditional-replay-20261111/REPORT.md) gives a positive ASO contrast, p≈0.007 | Same data; two reduced-fit intervals include zero; published ASO star band not reproduced; strict metadata gate remains unmet |
| Was isolated UNC13A correction tested after a measured functional deficit? | In the six UNC13A-specific experiments inspected, treatment after a documented baseline deficit could not be established | Bounded documentary review; absent documentation does not establish absent deficit; multi-target row M-a has two rule readings |

Read [Current findings](docs/CURRENT_FINDINGS.md) for the qualifications, source links and closed/open boundaries. The [English guide](docs/ENGLISH_GUIDE.md) links seven translated reports, their original Spanish texts, scripts, outputs and source manifests.

## Current decisions

The [NYGC panel novelty check](reports/cryptic-panel-novelty-20261216/REPORT.md) and [Dattilo reading note](reports/dattilo-2026-reading-20261216/NOTE.md) narrow the scientific programme: classification in the same cohort is not a new discovery, and the general circular RNA history concept is prior work. The [MATR3 screen](reports/matr3-splicing-loss-screen-20261215/REPORT.md) includes negative and confounded outcomes. The [three-library technical recovery pilot](reports/private-three-pilot-run-20261215/REPORT.md) establishes a functioning processing path, not a new biomarker.

Earlier closed routes remain closed or conditional on their documented evidence gates; the owner-requested AARS1 follow-up does not reopen them. The first release is a **candidate**, not a released or peer-reviewed paper. See [release plan](publications/RELEASE_PLAN.md). No treatment, patient-level prediction or efficacy claim.

## Minimal STMN2 replay

The [six-library reproduction guide](reproduction/stmn2-six-libraries/README.md) provides exact local FASTQ/index identities, a path-map template, an offline count/QC comparator and a supervised replay entry point for native Linux or verified C:-backed WSL2. It does not require historical host paths or failed-run directories. **Local FASTQ replay completed with exact agreement in 12 event counts and 30 QC fields**, according to the [audited supplied host records](reports/stmn2-real-replay-20261118/REPORT.md). The fresh worktree/environment reused the same PC and original inputs. A subsequent [independent-host technical pilot](reports/stmn2-hetzner-pilot-20261126/REPORT.md) reproduced all seven fixed fields for one control library on Hetzner, with verified cleanup. Portability of the other five libraries and independent biological replication remain untested. Checking archived JSON alone is not raw-data reproduction.

## Reproduce the software checks

From the repository root, using Python 3.11 or 3.12:

```sh
python -m pip install -r research/requirements-ci.txt
python scripts/run_offline_tests.py --fail-on-skip --report test-results/offline.json
python -m compileall -q scripts tests
```

CI runs the complete offline suite on both Python versions with pinned dependencies, requires zero skips, and uploads test/dependency reports. Inspect checks for the exact commit. **Passing software tests does not rerun every real-data analysis or establish biological validity.**

For real-data reproduction, follow the selected report's commands, exact input URLs/hashes, source-directory layout and analysis-specific dependencies. Large originals and mixed metadata workbooks are not committed. The [English guide](docs/ENGLISH_GUIDE.md#reproduction) explains the entry points and remaining prerequisites; the [script lifecycle inventory](research/SCRIPT_LIFECYCLE.md) remains in Spanish.

## Scope and next enabling inputs

The STMN2 cycle on these 45 donors is closed. More fits on the same donors are not independent replication. Further progress requires discriminating composition/QC evidence or an independent cohort with verified design and usable event coverage.

Issues [#37](https://github.com/luisceb1/ela-research/issues/37) and [#44](https://github.com/luisceb1/ela-research/issues/44) are closed; the underlying scientific questions remain conditional on usable independent data or design metadata. [#83](https://github.com/luisceb1/ela-research/pull/83) closed without merge on 9 December 2026; no result is claimed. The linked findings page records access and author-input status as of its own updates; it is not a live access check. See [Current findings](docs/CURRENT_FINDINGS.md#what-would-enable-further-work). No fresh external-access or mailbox check is implied by this documentation update.

## Future molecular-design reference

[Shuravin's oncology preprint](https://doi.org/10.5281/zenodo.25833927) is a methodological reference for a possible future, separately justified molecular-design study, not evidence that its 72 in-silico oncology candidates treat ALS or act on this project's targets. A future study would first need an ALS-relevant mechanism and suitable structural evidence, prespecified controls, independent validation and experimental follow-up. Physicochemical CNS filters and simulated binding do not establish brain exposure or biological activity. The source uses a custom restrictive licence; check permissions before reusing its code, structures or data. No material has been imported and no new compound study is scheduled by this note.

## Documentation and provenance

New scientific documentation, public-facing documentation and new code comments/docstrings are written in English. Spanish originals, internal working material and the historical archive remain available. The English reports are dated translations with pinned source hashes, not new analyses; [language policy and translation review](docs/ENGLISH_GUIDE.md#translation-policy-and-review) explains their status and how corrections propagate.

For agent operations, read [AGENTS](AGENTS.md), [STATE](research/STATE.md), [BACKLOG](research/BACKLOG.md), [PROTOCOL](research/PROTOCOL.md) and [MASTER_EVIDENCE](research/MASTER_EVIDENCE.md). These operational/historical files may contain superseded dated sections; the current findings page identifies the reviewed scientific baseline. New communications, spending, personal-data handling, laboratory work and clinical instructions require the applicable explicit authorization.
