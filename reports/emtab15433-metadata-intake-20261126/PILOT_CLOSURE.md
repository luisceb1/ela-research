# E-MTAB-15433 fixed A1/C1 pilot closure — 6 December 2026

**Completed; partial UNC13A support and positive STMN2 molecular response.** Descriptive technical feasibility, not independent biological replication.

[Actions run 47581587664](https://github.com/luisceb1/ela-research/actions/runs/47581587664), execution commit `80e111c203c53ad924164a8b801c806da26f8bbf`. All four jobs passed. Both original ZIPs passed integrity checks and matched GitHub SHA-256 digests. The archived input receipts match the fixed ENA accessions, mate URLs, lengths and MD5s. Plans match the sealed manifest, execution commit, input receipts and tool records. Both use fastp 0.23.4 (historical binary digest match) and HISAT2 2.2.3 (different rebuild digests). Raw FASTQs and index bytes were not independently rehashed after cloud deletion.

| Event | A1 / ERR15368327 control | C1 / ERR15368335 KD |
|---|---:|---:|
| UNC13A canonical | 87 | 11 |
| UNC13A cryptic left | 0 | 17 |
| UNC13A cryptic right | 0 | 24 |
| STMN2 canonical | 8029 | 449 |
| STMN2 cryptic | 0 | 2053 |

Unit: contiguous eligible paired query group per event per library; 15-base minimum anchors. Edges may share molecules; do not sum them as unique molecules. No inferential test, pooling or effect ratio.

| QC | Control | KD |
|---|---:|---:|
| Input reads | 113469126 | 106631426 |
| Post-fastp pairs | 56042940 | 52694618 |
| Concordantly aligned zero times | 2902550 | 2752318 |
| Concordantly aligned once | 49343358 | 46664191 |
| Concordantly aligned more than once | 3797032 | 3278109 |
| Overall alignment | 94.82% | 94.78% |
| SAM records | 113874844 | 106440818 |
| Alignment groups | 53140390 | 49942300 |
| Eligible groups | 49343358 | 46664191 |
| Rejected groups | 3797032 | 3278109 |
| Marked duplicate records | 0 | 0 |

Recorded counts, fastp input read/base totals, retained pairs, aligner summary categories and group accounting reconcile. Zero marked duplicates is not proof of molecular deduplication.

Combined gross server and IPv4 rate EUR 0.269467/h in both jobs. Internal runtimes 6895.127 and 6192.204 seconds. Estimated prorated cost approximately EUR 0.99 total (not invoice); four rounded hours approximately EUR 1.08. Both controller and independent cleanup checks report no matching pilot resources remain (scoped to this pilot, not the whole account).

Original [control artifact](https://github.com/luisceb1/ela-research/actions/runs/47581587664/artifacts/15963366086), SHA-256 `ee021742c45e6cecf8ce218a9cb874cfc3fad896eb8dcde2af51105d3d837f81`; [KD artifact](https://github.com/luisceb1/ela-research/actions/runs/47581587664/artifacts/15966677960), SHA-256 `c4ca71e0458f5356931675c44e686d96044c35a87256e6edb8790203fd48c81f`. Both expire 13 December 2026; original archives retrieved.

The fixed positive canonical controls pass. KD STMN2 cryptic count exceeds 20 and control. UNC13A right reaches 20; left does not. Both are detected in KD with zero observed control support under selected filters. This is partial support, not full success. Earlier GSE252892 and PRJDB19918 pilots showed smaller observed UNC13A support under related counting methods; not a standardized cross-study effect. Similar global alignment rates do not explain locus-specific coverage or degradation. No NMD mechanism, RNA/protein recovery, therapeutic efficacy or biological replication claim. The biological-unit and pairing map remains unresolved. Close A1/C1; do not change thresholds or automatically extend.

## Separately authorized follow-up

The operator expressly approved a new nominal EUR 2 allocation for fixed B1 (ERR15368331) and D1 (ERR15368339), one previously unmeasured letter label per condition. Preflight inputs before raw acquisition. Ask whether the descriptive pattern persists outside A1/C1. Same five event definitions, QC and thresholds. Both KD UNC13A edges must meet 20 groups and exceed corresponding control counts with positive canonical support and STMN2 KD cryptic >=20 and above control before considering a separate extension. Discordance or insufficient support restricts the conclusion; no further automatic extension. This is not a verified biological pair. No more than two sequential three-hour leases, combined gross rate <= EUR 0.32/h, independent cleanup, no retries. Nominal ceiling EUR 1.92, not a hard billing cap. Execution not started by this record.
