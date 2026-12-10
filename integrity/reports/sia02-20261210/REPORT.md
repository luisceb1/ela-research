# SIA-02 — bounded claim trace and arithmetic audit

Date: 2026-12-10. Baseline `380dd259c129af7cc0b626a75c725553e6d072aa`. Eight frozen seed claims only. Evidence tiers: repository-record reconciliation, arithmetic on recorded values, primary-publication text checks. No independent raw-data rerun, statistical refit, external scientific peer review or whole-repository clearance. SIA-01 manual completeness gate remains open; this bounded trace does not expand the corpus.

## Results

| Claim | Decision | Evidence and limit |
|---|---|---|
| C001 | Record reconciled | STMN2 counts.tsv: control cryptic 3/5/0, KD 727/551/556. Each KD exceeds all controls. Same libraries, not biological replication. No re-alignment. |
| C002 | Record reconciled | GSE252892 original/result.json: 106/0/0 and 41/0/3; Tanaka pilot_closure.json: 79/0/0 and 56/2/0 (canonical/left/right). No cryptic edge reaches fixed 20-group diagnostic. Low support does not establish absence. |
| C003 | Record reconciled; registry dependency defect | Five-study synthesis has Guise, Feneberg, Chan, Spiteri and Aly; registry lists only three. Separate dependency addendum records two missing sources outside frozen SIA-01 corpus. No new claim of comparability. |
| C004 | Conditional discrepancy retained | Keuss Fig. 4d describes 34/30/25 neurons from three differentiations and Gaussian mixed models; recorded ASO–KD p=0.0070362, t recomputed as 2.762612. Project report records published three-star band; no model refit, original image not independently reinspected in this pass. Nesting unresolved. |
| C005 | Record and denominator reconciled | All 12 recorded contrasts positive. Recomputed differences-in-differences from rounded arm means agree within 0.000002 pp. Published Fig. 5F caption uses cryptic-containing reads over transcript reads, not project junction ratio. Directional discrepancy is not a formal contradiction. Original raw identities and pairing remain unresolved. |
| C006 | Record and permutation arithmetic reconciled | Ikegami results.json: adjusted rho 0.316687346; (7824+1)/(99999+1)=0.07825; fixed prediction unmet, same 35 cases. Source workbook not retrieved and permutation not rerun. |
| C007 | Editorial correction verified | Brown correction and current original confirm SK-N-DZ was actually SK-N-BE(2), including validation in Extended Data Fig. 2a. Integrated report already acknowledges correction. None of the eight seed claims uses a project numerical result from that cell line. Whole-history impact remains unverified. |
| C008 | Arithmetic and correction provenance reconciled; source bytes pending | Aly correction confirms replacement of supplementary figure and Table 2. SPITERI_ALY records corrected workbook 401_2023_2630_MOESM2_ESM.xlsx, SHA-256 e62a5e1eef95393a31bb78413b49cc929d1d72e8629a3782b3f7398295285bbe, and source rows. Original workbook bytes not retrieved/rehashed now; pooling details relied on project report. Donor-level inference remains unsupported. |

## Selected calculations (executed on archived reported values, not new measurements)

- Guise: 100*(2^(-1.646721925)-1) = -68.0635009521%, consistent with -68.1%. This reconciles arithmetic, not the underlying protein identity or model. The recorded inconsistent accession/gene pairs (correlation sheet row 758 PFKP/P52815; Q01813 paired with MBP elsewhere), adjusted p>1 and unexplained per-donor counts remain unresolved source candidates; no fresh workbook available in this audit. Do not equate correlation-sheet problems with invalidation of the separate fold-change row.
- Aly raw ratio checks (sum of two technical measurements per group divided by control sum): PFKP sALS 1.0685986794 and C9 1.0065623217; UNC13A sALS 0.5325910784 and C9 0.7005113753. Median-corrected ratios as transcribed yield +2.8851%, +1.6310%, -48.7219%, -29.2704%. Corrected ratios themselves and q=0.040951 are not independently validated by these calculations. Pooling precludes donor-level inference.
- GSE304550: maximum absolute discrepancy between recorded interaction and recomputation from rounded arm means 0.00000100000000103 percentage points. All 12 positive.
- Keuss: estimate 0.474401861330676 / SE 0.17172221684198 = 2.762612025718396. No p-value refit or model independence claim.

## Internal defects and impact

1. **Confirmed dependency registry omission**: C003 lists only three of five contributing publications. Chan and Spiteri are already in the project synthesis but outside the frozen metadata pilot; record them in claim_dependencies.csv without altering the frozen ten-paper list. An omission in audit metadata, not a change in biological result. C003 does not claim uniform direction or quantitative replication.
2. **Confirmed stale operational summary**: docs/CURRENT_FINDINGS.md line 9 describes PR #83 as prepared/paused, but the 9 December decision ledger records closed without merge. Earlier dated pilot paragraphs reflect historical statuses; the top full result supersedes them. Flag the live operational sentence for a separate authorized documentation correction; no new result or execution. This branch does not modify the public findings catalogue.
3. **Known historical software defect**: Ikegami subtype report documents a header delimiter mismatch before any statistics were computed, corrected with a test before execution. Not a newly discovered numerical error.
4. **Known source discrepancies remain open**: Guise supplementary anomalies, Keuss conditional significance band and Alessandrini metric mismatch. No unsupported allegations. No confirmed new numerical error among these selected checks, but this is not an exhaustive audit.

## Primary references checked in this pass

- Brown correction: https://www.nature.com/articles/s41586-024-07577-9 ; corrected article https://www.nature.com/articles/s41586-022-04436-3 .
- Aly correction: https://link.springer.com/article/10.1007/s00401-023-02630-9 ; article https://pmc.ncbi.nlm.nih.gov/articles/PMC10412488/ (indexed source; direct full text access challenged).
- Keuss Fig. 4 legend: https://www.nature.com/articles/s41586-026-11256-2 .
- Alessandrini Fig. 5F caption: https://pubmed.ncbi.nlm.nih.gov/41389796/?fc=None&ff=20251214024012&v=2.18.0.post22+67771e2 .
- All other evidence in this pass is pinned repository material, not independently retrieved source bytes; see claim_trace.csv for exact paths/blob IDs.

## Decision

Retain eight claims with their existing limitations; none is promoted to independent biological validation. The registry omission is repaired in an additive dependency file. Do not expand the corpus or repeat closed compute. Next discriminating step for SIA-02: acquire only the corrected Aly workbook and Guise relevant supplemental tables from official public links under a predeclared small-file cap, verify version/hash and exact rows/units. No acquisition, spending, outreach, merge or website change in this pass. Full SIA-01 and SIA-02 clearance remain pending.
