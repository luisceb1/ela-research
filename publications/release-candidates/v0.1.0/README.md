# ELA Research v0.1.0 — evidence snapshot candidate

**Editorial draft; not a release, preprint, peer-reviewed paper, or DOI record.** Evidence baseline: [a04cd2101561](https://github.com/luisceb1/ela-research/commit/a04cd2101561cce4dea1df60bfb8703dcf7505dd) (16 December 2026). Proposed author: Luis Cebrián Fraile. Independent, AI-assisted computational research.

## Proposed abstract

This evidence snapshot organizes reproducibility checks, source audits and exploratory reanalyses of RNA splicing associated with TDP-43 loss of nuclear function in amyotrophic lateral sclerosis (ALS), particularly STMN2 and UNC13A. Technical replay of six STMN2 libraries recovered all 12 event counts and 30 QC fields from supplied host records; a separate compute host reproduced seven fixed fields for one existing control library. A 16-library audit of a deposited study produced 80 junction counts: eight of eight knockdown libraries passed the STMN2 threshold and seven of eight passed both UNC13A thresholds. These are technical reanalyses of existing biological inputs with unverified independent biological units, not new biological replication. An exploratory five-gene junction panel showed differing responses under experimental splice correction in one human neuronal model; the reviewed data do not establish true TDP-43 restoration, functional rescue, diagnostic performance or clinical benefit. Negative findings, coverage failures and prior-work boundaries remain part of the record. The release is intended to make methods and evidence limits easy to inspect and reproduce; it does not claim a new mechanism or treatment.

## Core evidence for the candidate

| Evidence | What the record supports | What it does not support |
|---|---|---|
| [STMN2 six-library replay](https://github.com/luisceb1/ela-research/blob/a04cd2101561cce4dea1df60bfb8703dcf7505dd/reports/stmn2-real-replay-20261118/REPORT.md) | 12 event counts and 30 QC fields agree; one experiment, same host and original inputs | Independent population or wet-lab replication |
| [STMN2 separate-host pilot](https://github.com/luisceb1/ela-research/blob/a04cd2101561cce4dea1df60bfb8703dcf7505dd/reports/stmn2-hetzner-pilot-20261126/REPORT.md) | Seven pre-fixed fields match for one previously processed control library | Independent biological replicate; portability across all libraries |
| [STMN2/UNC13A 16-library audit](https://github.com/luisceb1/ela-research/blob/a04cd2101561cce4dea1df60bfb8703dcf7505dd/reports/emtab15433-metadata-intake-20261126/FINAL_REPORT.md) | 80 junction counts; 8/8 STMN2 and 7/8 UNC13A diagnostic thresholds among knockdown libraries | Calibrated clinical sensitivity, independent biological units, comparable molecular abundance |
| [Junction detectability calculation](https://github.com/luisceb1/ela-research/blob/a04cd2101561cce4dea1df60bfb8703dcf7505dd/reports/emtab15433-thinning-20261209/REPORT.md) | Conditional retention model exposes differing sensitivity to available counts and asymmetric gates | Actual read subsampling or proof of biological decay |
| [Five-gene panel](https://github.com/luisceb1/ela-research/blob/a04cd2101561cce4dea1df60bfb8703dcf7505dd/reports/tdp43-panel-cross-context-20261216/REPORT.md) | Fourteen GRCh38 edges; strong partial local correction for STMN2 and KALRN, differing UNC13A response; cervical coverage failure | A five-gene classifier, absolute transcript quantities, proven TDP-43 restoration, independent confirmation |
| [MATR3 screen](https://github.com/luisceb1/ela-research/blob/a04cd2101561cce4dea1df60bfb8703dcf7505dd/reports/matr3-splicing-loss-screen-20261215/REPORT.md) | Directional perturbation evidence and tissue negative/confounded outcomes | Disease-specific biomarker or demonstrated absence of pathology |

The [frozen catalogue](https://github.com/luisceb1/ela-research/blob/a04cd2101561cce4dea1df60bfb8703dcf7505dd/publications/catalog.json) has 13 entries (1 technical reproduction, 7 partial, 5 pending); these categories are editorial labels, not grades of clinical evidence, counts of discoveries, or independent studies. The [manifest](manifest.json) records all 13 catalogue IDs, links and report Git blob identities plus key documentation and CI receipts. The six records above are selected for the opening narrative, not six independent discoveries.

## Reproducibility

- [Pinned reproduction guide](https://github.com/luisceb1/ela-research/blob/a04cd2101561cce4dea1df60bfb8703dcf7505dd/docs/ENGLISH_GUIDE.md), [STMN2 raw-data replay instructions](https://github.com/luisceb1/ela-research/blob/a04cd2101561cce4dea1df60bfb8703dcf7505dd/reproduction/stmn2-six-libraries/README.md), [milestones](https://github.com/luisceb1/ela-research/blob/a04cd2101561cce4dea1df60bfb8703dcf7505dd/docs/MILESTONES.md).
- Reference baseline CI: [offline reproducibility](https://github.com/luisceb1/ela-research/actions/runs/49790505766) and [catalogue](https://github.com/luisceb1/ela-research/actions/runs/49790505794) both reported success on the exact baseline push. These checks do not rerun every raw-data analysis.
- Reproduce local software checks in Python 3.11 or 3.12 from that commit with the pinned CI dependency manifest, offline runner and compile commands described in the README. For real reads use the report-specific identities, hashes, tools, prerequisites and source permissions.
- Public website version 33 reported successful deployment with 13-entry fallback snapshot and bilingual progress route; visual inspection of production was not performed. The live catalogue is not a permanent archive.

## Proposed archive and metadata

Use a **manually curated evidence record**, not an automatic whole-repository deposit. Proposed title: *ELA Research: reproducible computational evidence on TDP-43-associated RNA splicing — v0.1.0*. Proposed record type: report/research evidence (choose exact Zenodo resource subtype at deposition), English, version v0.1.0; creator Luis Cebrián Fraile; repository and public explorer as related resources. No ORCID, institutional affiliation, funding statement, DOI or release tag is assumed. The proposed abstract above must be approved.

Proposed package: a newly written evidence note, pinned report/source manifest, reproducibility instructions, citation metadata and only explicitly reviewed original aggregate materials. Do not copy the repository, Git history, private correspondence or tables, sealed archives, raw sequencing files, sample metadata, third-party tables or unpublished material. A linked report remains a reference, not permission to redistribute its contents. A separate software artifact may be considered after a code-rights audit; a software tag must not silently trigger full-repository archiving.

Provisional citation (not an issued record): Cebrián Fraile, L. (2026). *ELA Research: reproducible computational evidence on TDP-43-associated RNA splicing* [Version 0.1.0 candidate]. Evidence baseline a04cd2101561cce4dea1df60bfb8703dcf7505dd. DOI pending.

## Pre-publication gates

- [x] Verify baseline commit and successful baseline CI.
- [x] Confirm that the 13 catalogue report paths and 9 supporting reference paths resolve to Git blob identities at the baseline.
- [x] Record limits, negative findings and candidate exclusions.
- [ ] Owner approves the scientific/editorial wording and the precise version/tag.
- [ ] Confirm copyright/rights and possible third-party restrictions for the exact proposed export. Suggested for original materials only: MIT for separately selected code; CC BY 4.0 for original evidence-note/documentation content. No licence applied in this candidate and no suggestion of relicensing third-party material.
- [ ] Check the actual curated archive file list for prohibited material, verify its hashes and regenerate citation metadata. Do not infer this review from the reference index alone.
- [ ] Validate the ES/EN public pages visually and verify production links if the release includes the web.
- [ ] Obtain explicit owner authorization to publish the record/tag and reserve or publish DOI; verify archive metadata and DOI landing page after publication. Only then link from the website/README and consider outreach.
- [ ] External scientific feedback (not yet obtained for this candidate); keep the research pause unless restarted with a defined question and inputs.

See the [Zenodo manual deposit instructions](https://help.zenodo.org/docs/deposit/create-new-upload/) and [GitHub release archival instructions](https://help.zenodo.org/docs/vcs/archive-software/vcs-upload/). No deposit, release, funding or communication has occurred.
