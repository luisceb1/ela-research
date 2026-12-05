# E-MTAB-15433 fixed technical pilot — prospective scope, 6 December 2026

**Status: input metadata preflight passed; raw execution not started.** [Input manifest](pilot_input_manifest.json) records the successful [ENA metadata job](https://github.com/luisceb1/ela-research/actions/runs/47580883138). Four compressed FASTQ files are advertised, totaling 17,006,579,423 bytes. MD5 and byte lengths are source metadata, not verified downloaded file identities. No new cloud resources or target outcomes.

| Condition | Fixed label | ENA run | Compressed bytes |
|---|---|---|---:|
| Control | A1 | ERR15368327 | 8,805,399,864 |
| TDP-43 CRISPRi KD | C1 | ERR15368335 | 8,201,179,559 |

Selection: first library per condition, fixed before target inspection. The SDRF supports library identity, not independent biological units or pairing. Treat observations as technical/descriptive only. No inference, p-values, biological replication claim, or pooling of presumed technical splits.

Question: is exact UNC13A cryptic-junction detection technically measurable in this experiment, with STMN2 as an orthogonal molecular-response control? Use previously sealed GRCh38 definitions, paired query-group counting, anchor/filter conventions, and identical processing for both libraries. Verify compatibility before running; preserve distinct event counts and QC. PFKP excluded from initial gate.

Prospective diagnostic: positive canonical support for each gene in both libraries; KD STMN2 cryptic count >=20 and above control. Evaluate UNC13A left and right edges separately against the existing 20-group descriptive diagnostic. If both KD edges meet it and exceed corresponding control counts, consider a separately scoped extension; one edge gives partial support; neither gives insufficient support. A failed canonical or STMN2 diagnostic limits interpretation. No depth-only or NMD attribution; different read depths and expression may influence observed counts. No automatic retries or remaining 14 libraries.

Implementation gate: previous Tanaka contract hardcodes its DRR roster and per-mate size <4 GB; all four new mates exceed that cap. Do not bypass the old contract or reuse its launch marker. Create an accession-specific pinned manifest and test a reviewed dual-target counter and resource/cleanup contract. Verify current provider rate, disk and time limits and obtain the applicable expenditure authorization before any paid run. The old nominal EUR 2 scope is not automatically transferable. Retain source MD5/length and observed SHA-256, software/index hashes, commands, QC, counts, timing and independent resource cleanup. No publication of new findings or private correspondence.

No sequence downloads, alignments or biological outcomes were produced by this metadata preflight.

## Implementation and offline verification — 6 December 2026

Four accession-specific modules now implement the fixed input contract, a dual-gene streaming counter, remote measurement, and disposable-server controller. Existing historical pair eligibility and gene-specific event routines are reused unchanged. The four input mates are explicitly locked (each below 5 GB); the manifest SHA-256 is `382ec3636c8f03df87dca2fa935ed689528143898f560f57d16882db2849d268`. The first [offline run](https://github.com/luisceb1/ela-research/actions/runs/47581210320) found an ENA directory layout bug; corrected without changing the fixed inputs or thresholds. The [post-fix run](https://github.com/luisceb1/ela-research/actions/runs/47581244444) and [sealed-manifest run](https://github.com/luisceb1/ela-research/actions/runs/47581278292) passed. Six new tests and four inherited contract tests; synthetic counts/QC match both historical counters, not raw biological validation. A guarded main-only workflow is prepared without its one-time launch marker. The previous rate guard (EUR 0.32/h combined gross) and 3-hour per-library lease are reused; larger inputs may time out. Nominal six-hour ceiling EUR 1.92 is not a hard billing cap. No live price check, real-host capacity check, raw read download, cloud execution, merge, or result publication performed. Paid activation requires a separate explicit decision; no retries or automatic extension.

## Authorized activation — 6 December 2026

The operator expressly approved the proposed EUR 2 nominal allocation for the fixed two-library pilot. Retain the combined gross rate guard of EUR 0.32/h and two sequential three-hour leases; the nominal maximum is EUR 1.92, not a provider-enforced billing cap. Before raw acquisition the remote runner requires at least 150 GiB free disk and the verified reference/tools. Stop if the control job or independent cleanup fails. No retries, additional libraries, or biological inference. Activation and actual execution are separate events; record their evidence separately.
