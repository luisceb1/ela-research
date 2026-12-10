# SIA-01 — bounded live metadata pilot, 10 December 2026

**Status:** automated pilot passed; manual screening partial; scientific clearance false. This is a documentary audit, not a replication of experiments or a systematic integrity investigation.

## Evidence and provenance

- Executed commit: `4088b0f444a7a35c5605a66170479880828b53f3`.
- [GitHub Actions run 48517569545](https://github.com/luisceb1/ela-research/actions/runs/48517569545), job 149051527727: success, including offline tests, retrieval, reporting and artifact upload.
- Retrieval window: 2026-12-10 09:44:01–09:44:16 UTC. Twelve HTTP 200 responses; ten original records matched DOI and expected first author; both predeclared correction controls detected. No additional update links in the other eight records.
- [Evidence artifact 16391021562](https://github.com/luisceb1/ela-research/actions/runs/48517569545/artifacts/16391021562), 103162 bytes; GitHub-reported digest `sha256:002650d3fff759a0a129329c5986012d24b35c3581c25aa0442eebd07b26b1c7`; expires 2027-01-09. Raw responses were retained by Actions, not independently downloaded/rehashed here. The JSON in this directory is reconstructed from the printed job report, not a byte-for-byte copy of the archived file. Individual response hashes are runner-reported.
- Direct access to Crossref from the chat environment failed; execution moved to the bounded branch-specific Actions runner. No paid infrastructure, raw experimental data or third-party outreach.

## Manual bibliographic review

See manual_screen.csv for PubMed identifiers and access limitations; URL pattern https://pubmed.ncbi.nlm.nih.gov/{PMID}/. Records or indexed search excerpts agree with the expected ten identities. The searches were bounded and some full records were inaccessible. The absence of further notices is not evidence that these publications are error-free. PubPeer, comprehensive Retraction Watch reconciliation, and complete publisher checks were not performed.

### Known correction controls and potential claim impact

- Brown (2022), [correction](https://doi.org/10.1038/s41586-024-07577-9), [full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC11236699/): SK-N-DZ was corrected to SK-N-BE(2), published 18 June 2024. The project already records the correction. Review any conclusions dependent on this cell-line identity or its cross-model comparability. Claim C007 records the notice; downstream impact remains pending. No new evidence that an existing numerical result changes.
- Aly (2023), [correction](https://doi.org/10.1007/s00401-023-02630-9), [PubMed original](https://pubmed.ncbi.nlm.nih.gov/37488208/): incorrect supplementary figure and Table 2 files were replaced on 12 September 2023. The project previously documented the corrected workbook and its hash. C003 and C008 depend on this source among others; verify each relevant cell and workbook version in a later claim audit. No workbook rehash or new numerical computation in SIA-01.
- Guise: prior project-reported supplement inconsistencies are not explained or cleared by the absence of an editorial update link. Preserve them as candidates requiring source-level verification. No misconduct allegation.

## Decision and remaining gates

Automated retrieval and both positive controls passed. No new corrections discovered in the returned metadata. The complete SIA-01 acceptance gate is **not met**: publisher/PubMed notice coverage is partial, and claim-level impact has not been exhaustively reconciled. No expansion of the corpus or repeat of the same Crossref run is needed now. Next useful work: a bounded trace of the existing eight seed claims, starting with correction-dependent C007, C003 and C008, and resolving incomplete notice checks. Record exact source locator, version, numerical reconciliation where applicable, and affected summaries. Do not equate lack of notices with valid science. Do not merge or publish findings without separate review.
