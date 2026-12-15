# Current research state — 15 December 2026

## Pilot expansion prepared (draft, not launched) — 15 December 2026

[Pre-registration](plans/2026-12-15-three-pilot-expansion.md) for expanding the recovery pilot to an ALS-vs-control STMN2 (+UNC13A) cryptic-fraction screen across NYGC lumbar cord (GSE153960). Ready, zero-cost artifacts in `plans/three-pilot-expansion/`: frozen STMN2+UNC13A hg38 junctions with provenance ([FREEZE](plans/three-pilot-expansion/FREEZE_junctions.md); UNC13A lifted from hg19 chr19:17753223-17753350, DOI 10.1007/s00401-023-02655-0) and a tested offline counter `count_cryptic.py` that reproduces the run's STMN2 gate (79/0/0) and UNC13A canonical coverage (13/23/9) exactly. A one-base UNC13A coordinate error (exonic vs STAR-intron) was caught against the real run output and fixed; UNC13A cryptic is absent in all three completed libraries (rarer, low depth) so STMN2 stays the primary marker. The owner chose the powered cohort (Option B); the spending amendment is drafted as [PR #170](https://github.com/luisceb1/ela-research/pull/170) (EUR 5 → 15), for the owner to merge.

The **`cohort-sra` profile** and the junction counting it needs are now committed as reviewable zero-cost code (commit c42d92e, branch `claude/stoic-newton-sfdx63`; see [infrastructure/private-four/README.md](../infrastructure/private-four/README.md)). The worker now populates each library's `summary.json` `targets` (previously always `{}`) via `worker.count_targets`, counting the frozen STMN2+UNC13A hg38 junctions and reproducing run 49572433497 exactly (STMN2 cryptic 79/0/0, UNC13A canonical 13/23/9, cryptic 0/0/0); `worker.TARGET_JUNCTIONS` is held in step with `plans/three-pilot-expansion/junctions.json` by a drift test. `Profile.COHORT_SRA` generalises `three-sra` to a bounded 4–12 libraries (count fixed by the owner's pinned manifest), reusing the same host path, STAR settings, EUR 0.56/h price cap, CCX43/nbg1 and 4-hour lease; its role-tagged private manifest carries one positive and one negative anchor that re-confirm the recovery gate each run. `cohort_select.py` builds the canonical manifest offline and prints it with its pin (no accession committed). Tests pass (79 total); the workflow draft `workflow-drafts/private-cohort.yml.disabled` is **inert**. **Nothing launched**: a run needs PR #170 merged, the owner's manifest secret staged, and X25519 public keys supplied per launch.

## Three-library pilot — first successful run, STMN2 recovery gate passes — 15 December 2026

[Report](../reports/private-three-pilot-run-20261215/REPORT.md). Run [49572433497](https://github.com/luisceb1/ela-research/actions/runs/49572433497) (`three-sra`) completed end to end — the first that did; the SRA-route + chunked-download fixes resolved the three prior transport failures. Three NYGC postmortem lumbar-cord libraries (GSE153960): positive control (ALS, CGND-HRA-00027), negative control (non-neurological, CGND-HRA-00035), candidate (ALS, CGND-HRA-00426). **Recovery gate passes on real reads**: STMN2 cryptic junction `chr8:79611215-79616821` (GT/AG, novel, uniquely mapped) = **79** reads in the positive control, **0** in the negative control; STAR uniq-map 89–92%. **Candidate = 0 cryptic** reads despite 191 canonical — reported as a measurement only (TDP-43 pathology is regionally heterogeneous; one bulk library does not establish the donor's status). Cost ≈ EUR 0.59; envelope EUR 2.68 of 5.00 ([ledger PR #169](https://github.com/luisceb1/ela-research/pull/169)). Hetzner verified clean via API (0 servers/IPs/keys); decrypted copy deleted from scratchpad. Anything beyond the recovery gate (more libraries, cohort contrast, UNC13A) needs new owner approval.

## MATR3 splicing-loss context screen (first execution) — 15 December 2026

[Report](../reports/matr3-splicing-loss-screen-20261215/REPORT.md); scripts and frozen results in `research/plans/ptbp1-matr3-panel/screen/`. First query run of the [pre-registered screen](plans/2026-12-15-ptbp1-matr3-context-screen.md), MATR3 arm only, owner-approved; public Snaptron/recount3 only, zero spend. Ten Coelho-2015 MATR3-repressed cassette exons → eight resolved to hg38 junction triplets → specificity gate keeps four reporters (SETD5, ZBTB38, PLEKHA3, PIGX; ST7/KIAA1712 constitutive in normal tissue, DDAH1 mis-formed triplet, C7orf44 flagged). **Positive-control gate passes**: MATR3 knockdown raises inclusion, replicated across HeLa siRNA (E-MTAB-6204), ENCODE HepG2 and K562 shRNA (SETD5 Δ +0.42…+0.71). **Discovery sweep** (316,449 srav3h samples, 3,884 studies) returns an almost pure neural/brain signal — the same neuronal-splicing confound the pre-registration flagged for PTBP1, now shown empirically for MATR3. **ALS-vs-healthy test** within one tissue (Prudencio 2015 / SRP056477) is **null** — no MATR3-loss signature in ALS brain on these exons (PIGX cerebellum even lower in ALS). **Orthogonal overexpression test** (SRP132715, H4 neuroglioma): wild-type MATR3 overexpression lowers inclusion (direction confirmed a fourth way) and the ALS mutant **F115C represses like wild-type** (F115C−WT ≈ 0 on all four clean reporters) — no splicing-repression loss-of-function on this panel. Panel validated as a MATR3-activity reporter, not as a blind tissue flag; honest negatives for the ALS discovery aim and for F115C-as-splicing-LOF. PTBP1 arm still blocked on inaccessible supplements.

## Script organisation tooling — 15 December 2026

Code-maintenance only; no analysis and no change to any result. [Script freeze index](catalog/SCRIPT_FREEZE_INDEX.md): of 205 files in `scripts/`, 143 have their exact current bytes recorded in reports (so editing them would break that link), 62 have no hash reference, none is pinned in code. "Unreferenced" is not "safe to edit": 60 of those 62 are still cited by name or path in reports, runbooks, workflows, tests, infrastructure or sibling imports, so nothing was moved. Each script now has one of 15 [families](catalog/script_families.tsv) (assigned from file names and first docstring lines, not read script by script) and the index generator fails for an unclassified script. New code should import hashing/JSON helpers from `scripts/ela_common.py`; existing scripts were deliberately not migrated. Test import styles are documented in [TEST_IMPORT_CONVENTIONS](../docs/TEST_IMPORT_CONVENTIONS.md).

## AARS_2 junction support — 15 December 2026

[Aggregate-only record](../reports/aars2-junction-support-20261215/REPORT.md): in the 47 ALS and 44 control `STMN2_1`-zero lumbar profiles the 18/47 vs 0/44 observation reproduces, but only 3 of the 18 have ≥1 read at both junctions (1 has ≥2). Private authors' table, not committed; no message sent. [Pilot pre-registration draft](plans/2026-12-15-aars2-junction-pilot.md): no server, no spend, no reads downloaded; needs owner approval.

## Experiment catalogue draft — 14 December 2026

[Draft catalogue](catalog/README.md) of every `reports/` entry with date, hashes and a manual status (current / reproduced / discarded / superseded / pending / archived). Status comes only from [status_overrides.tsv](catalog/status_overrides.tsv), each row with a quoted basis; all 182 rows were reviewed individually (the AARS_2 row was added on 15 December 2026 from its own report; before it, the last 65 were read in full on 14 December 2026: no status changed, scope caveats were added to the bases, and one citation error in `stmn2-junction-contract-20261031` was found and corrected with a dated note); none rests on title and opening paragraph alone. `reproduced` is a technical label ([criterion](catalog/REPRODUCED_CRITERION.md)) and rests on plan files and recorded hashes because the git history here is squashed. Not human-reviewed; not a validation of any finding. No new analysis.

## Paired cervical–lumbar plan — 14 December 2026

[Pre-registration draft](plans/2026-12-14-paired-cord-region.md) for 38 unobserved ALS donors with both regions (GSE272626). Offline contrast code and tests added; exploratory, power 39% in the stated scenario. No server provisioned, no spend authorised, no outcome data. Launching batch 1 needs explicit approval and a new workflow profile.


## Cervical pilot feasibility — 12 December 2026

[Methods and synthetic checks](../reports/gse287256-feasibility-20261212/REPORT.md). GSE287256 public labels reconciled across 12 runs. Treat as a small feasibility pilot. Verify donor independence and junction counts before evaluating any inputs. SRP064478 is a separate metadata lead. No raw launch or molecular results in this update.

## Claim-level evidence lineage decision — 11 December 2026

[Bounded review](../reports/evidence-lineage-gate-20261211/REPORT.md): Newton 2026 already provides cross-context cryptic-splicing meta-analysis, independent tissue validation and explicit sample-overlap accounting. Keep lineage as quality control, not a standalone originality claim. Four selected Brown/Ma RNA-seq analysis links resolve to two named source families, not four verified independent cohorts; Liu RNA-seq subseries GSE126542 is part of GSE126543. Newton's supplementary quantifications and new tissue cohort are a concrete candidate for schema-first admission, pending exact event/assay and unit mapping and a question beyond published analyses. No outcome analysis or raw acquisition scheduled.

## Detectability originality decision — 11 December 2026

[Bounded literature review](../reports/advance-priority-review-20261210/DETECTABILITY_ORIGINALITY_20261211.md): differential RNA-seq detectability is established prior art, including RT-qPCR confirmation in 2022. Depth subsampling and alignment-order sensitivity are also known. Keep the A1/C1 real-read pilot paused pending a material decision-changing technical question; no new execution. Evidence-lineage mapping is a candidate only if overlap changes a defined claim. The matched-history circUNC13A contrast remains the collaborator-dependent biological priority.

Superseded E-MTAB recovery instructions are preserved in the [immutable pre-condensation version](https://github.com/luisceb1/ela-research/blob/2a70448b3dd5ba80faf35fd9dec44c13554c7dc4/research/STATE.md); the sixteen-library audit is complete and no recovery is authorized.

## Integrity archive and Brown design decision — 11 December 2026

SIA-01–05 archive integrated by [#127](https://github.com/luisceb1/ela-research/pull/127); see [status](../integrity/STATUS.md). Bounded metadata, claim, dependency and arithmetic checks are not complete scientific clearance. Real-paper image screening remains paused. [Brown factorial design decision](../reports/brown-upf1-factorial-source-20261210/DESIGN_DECISION_20261211.md): the nominal interaction is estimable on the deposited labels, but illustrative batch-dependent UPF1 effects can make it non-identifiable. Actual biological units and preparation assignments remain unverified. No new molecular outcomes or raw acquisition.

## Scientific priority and originality correction — 10 December 2026

[Review](../reports/advance-priority-review-20261210/REPORT.md): Dattilo Discussion page 11 already proposes the temporal-footprint interpretation of circUNC13A. The matched-current-activity comparison is a potential empirical validation extension, not a new general concept. No admitted dataset supplies the full comparison. [Unsent collaboration brief](../reports/advance-priority-review-20261210/COLLABORATION_BRIEF.md) and [optional raw-depth pilot protocol](../reports/advance-priority-review-20261210/DETECTABILITY_PILOT.md) prepared. The [integrated pipeline](../reports/advance-priority-review-20261210/PIPELINE.md) now passes 39 offline controls plus actual fastp/HISAT2 positive/negative controls on artificial FASTQs. All 25 artificial event comparisons agree; altered-baseline execution stops before seed analysis. Study FASTQs remain unprocessed; local source-plus-index inventory exceeds available space before working files. Original E-MTAB raw files were deleted, and a new input/resource manifest is required. No new biological result, correspondence, acquisition or costs.

## Sinha NMD factorial design audit — 10 December 2026

[GSE307054 metadata audit](../reports/sinha-nmd-design-20261210/REPORT.md) verified all 22 library labels and tested four candidate NMD regimens separately. The TDP-43 × NMD term is identical to batch × NMD in each source design, including after both batch-2 guide controls are added. Two libraries per arm with no verified independent preparation map. Excluded for the primary factorial contrast. No target-level outcomes examined. Zeng (#114), Dattilo and Zhu remain pending concrete inputs.

## Research close — 9 December 2026

[Decision ledger](decisions/2026-12-09-evidence-triage.md). PRs #116, #117, #120 and #122 merged after successful offline checks. Four distinct contributions: [conditional UNC13A circular geometry and kinetic identifiability](../reports/unc13a-circular-geometry-20261208/KINETIC_IDENTIFIABILITY.md); [Watanabe Fig. 4H descriptive contrast](../reports/rest-unc13a-fig4h-20261209/REPORT.md); [De Santis RNA contrast](../reports/fus-p525l-rpkm-20261209/REPORT.md) (REST 0.8388898252, UNC13A 1.0536926739 mutant/WT, predicted directions not met); and [conditional support robustness](../reports/emtab15433-thinning-20261209/REPORT.md) (at 50% retention, expected STMN2 passes approximately 8/8 versus UNC13A both-edge 0.146–0.378/8, not new biological data). The [Garone protein export audit](../reports/fus-p525l-protein-table-20261209/FINAL_COVERAGE.md) completed with no exact identifier matches for the three prespecified targets; no abundance inference. PRs #83, #115, #118, #119 closed without merge; branches preserved. PR #114 remains pending source input. No independent biological replication or mechanism established. No new acquisition scheduled or public findings catalogue change.

## UNC13A history contrast brief — 10 December 2026

The [prospective study brief](plans/2026-12-10-unc13a-history-contrast.md) specifies one comparison at 24 hours after restoration begins: recovered versus never-depleted sister cultures at equivalent current nuclear TDP-43 function. It tests the added predictive value of circUNC13A over the linear cryptic signal in separate held-out preparations. The published Figure 4C summary supports a persistence question. Eligibility for the history contrast still requires both arms, current-function measurements and a preparation map. No RNA outcomes reanalyzed.

## E-MTAB-15433: complete sixteen-library audit — 8 December 2026

All sixteen libraries measured, 80 event counts; 737,407,030 eligible groups. STMN2 cryptic 0–4 in controls versus 1,501–2,199 in KD; all eight KD exceed the predeclared threshold. UNC13A cryptic both edges zero in controls; seven of eight KD meet both thresholds; C1 left=17 is partial. All artifact ZIP hashes/CRC, input receipts, parameters and QC checked; no independent raw rehash or independent biological units established. [Final report](../reports/emtab15433-metadata-intake-20261126/FINAL_REPORT.md) and [matrix](../reports/emtab15433-metadata-intake-20261126/final_matrix.csv). Final cleanup verified, conservative nominal completion-phase ledger EUR 7.814543 within EUR 8.50. No pending library or paid retry.

## Brown UPF1 factorial source audit — 10 December 2026

[Source audit and roster](../reports/brown-upf1-factorial-source-20261210/REPORT.md) reconcile 16 WTC11 cortical-neuron libraries in a TDP-43 × UPF1 experiment. Four control libraries have duplicate GEO aliases; the combined arm is available in SRA/ENA. The [technical-prefix plan](../reports/brown-upf1-factorial-source-20261210/TECHNICAL_PREFIX_PLAN.md) limits measurement to detectability in one selected library per arm. Factorial uncertainty remains dependent on verified differentiation and library-preparation assignments.

Public-source study of TDP-43 loss, STMN2 and UNC13A. Read [AGENTS](../AGENTS.md), [protocol](PROTOCOL.md), [evidence brief](../docs/EVIDENCE_BRIEF_2026-11-15.md). This page supersedes historical instructions and adds no analysis. Full previous versions: [history](history/README.md).

## PFKP context-specific evidence cycle closed — 27 November 2026

PFKP context audit closed: GSE330130 failed the donor-coverage gate (95.1% of control motor-neuron nuclei from one donor; no target inspection). Takeuchi MN RNA −3.51% (padj 0.99994); exploratory Krach matched subset −14.73% RNA (12 ALS/8 controls; one deposited ALS missing). NeuroLINCS day-18 C9orf72 iPSC replication cohort RNA +50.46% (padj 0.84148), protein +39.56% (source FDR 0.0000450387); no donor-level correlation. MAXOMOD bulk PFC protein −0.56% male and −1.67% female, both non-significant; RNA target absent from filtered table, not a null. Manzo reports positive RNA contrasts; Guise −68.1% human MN protein remains unreplicated in comparable evidence. No uniform PFKP direction, selective decline, mechanistic or clinical conclusion. No new processing scheduled. [Closure and reproducibility records](../reports/pfkp-context-audit-20261127/REPORT.md).

## Integrated documentary audit — 26 November 2026

[Critical evidence review](../reports/integrated-evidence-audit-20261126/REPORT.md) preserves technical reproduction, insufficient support, discrepancies and failed predictions. The local GSE304550 UNC13A direction differs from the original Fig. 5F account under non-equivalent measures; PFKP agrees qualitatively. No inferred mechanism, new analysis, execution or independent biological validation.


## Comparative proteomics audit — 26 November 2026

The five-study audit now shows **mixed PFKP direction**: Guise reports −68.1% relative abundance in human spinal motor neurons; Feneberg and Chan have smaller negative estimates, but Spiteri has positive estimates in three of four bulk tissue regions and Aly has small positive synaptic-pool ratios. Spiteri's STMN2 and UNC13A estimates are negative across four regions, none significant after correction. Aly has positive STMN2 ratios and lower UNC13A in pooled synaptic material (−48.72% sporadic ALS, −29.27% C9orf72 ALS); the sporadic source q=0.040951 is not donor-level significance. Different endpoints and units; no independent quantitative replication or clinical inference. [Updated report](../reports/cross-study-proteomics-audit-20261126/REPORT.md) · [Spiteri/Aly source audit](../reports/cross-study-proteomics-audit-20261126/SPITERI_ALY.md). Documentary audit closed; no additional processing scheduled.

## 2025 SALS motor-neuron cohort: UNC13A supplement — 26 November 2026

Supplementary Table 7 reports a significant SALS/control LeafCutter cluster annotated to UNC13A (adjusted (P=0.0156)); its table does not provide member-junction coordinates. UNC13A is not listed in Table 8's specified overlap with TDP-43-knockdown-responsive genes. The article says the cohort's UNC13A site differs from previously reported sites. This is a published cluster-level association, not an exact match to the canonical cryptic exon or a project reproduction. Revisit only if event-level junction data and verified biological units become available. [Supplement audit](../reports/unc13a-sals-motor-neuron-supplement-20261126/REPORT.md).

## Independent-host STMN2 pilot closed — 26 November 2026

One locked control library (GSM8009878) reproduced all 7 numerical fields exactly on a disposable Hetzner host; both jobs succeeded, ZIP hash verified and both cleanup checks confirmed no matching resources remain. Workflow 1 h 40 min 43 s. This establishes technical transferability for one library, not all six or biological replication. [Pilot closure](../reports/stmn2-hetzner-pilot-20261126/REPORT.md). No further execution scheduled.

## PRJDB19918 technical pilot closed — 26 November 2026

Both fixed Tanaka libraries completed on Hetzner, with verified input receipts and independent cleanup. UNC13A canonical/left/right: control **79/0/0**, KD **56/2/0**. Neither cryptic edge reaches 20 groups; insufficient support, not biological absence. Independent culture units and author supplement remain unresolved. No extension to the other seven libraries or retry scheduled. [Pilot closure](../reports/prjdb19918-metadata-intake-20261126/PILOT_CLOSURE.md).

## GSE304550 update — 26 November 2026

All 16 four-arm libraries were processed locally and reported. Predefined descriptive difference-of-differences (M85/M86): UNC13A **+16.64 / +3.81 pp**, PFKP **+20.13 / +8.70 pp**. Both edge definitions agree in direction. Eight new libraries show zero selected UNC13A cryptic support with positive skipping support; five new libraries used validated NCBI SRA after ENA failures. All 112 counts, 16 archived host logs and recorded commands reconcile. Current-host audit: 15 recoverable log hashes match archive, 8/8 hg38 shard and HISAT2 aligner digests match sealed reference, and five SRA files have current SHA-256 fingerprints. Original FASTQ byte identities and executed counter/downloader remain unresolved; no further local scan scheduled. Culture pairing and published denominator comparison remain unresolved; independent biological validation is pending. [Factorial report and counts](../reports/gse304550-factorial-20261126/REPORT.md). [Original eight-library report](../reports/alessandrini-5f-20261122/REPORT.md).

## Current evidence

| Work | Result | Limit |
|---|---|---|
| GSE252892 STMN2, six libraries | Canonical/cryptic: controls **1945/3, 2806/5, 2438/0**; KD **253/727, 173/551, 140/556**. Both new KD meet fixed 20-group descriptive support. [Result/audit](../reports/stmn2-remaining-result-20261116/REPORT.md) | Internal library repetition, one background; culture/differentiation independence and protein efficacy unverified. No normalized effect, donor validation or functional recovery. |
| GSE252892 UNC13A, original two libraries | Canonical/left/right **106/0/0 control; 41/0/3 KD**. Neither cryptic event reaches 20 groups. [Audit](../reports/gse252892-audit-verification-20261114/REPORT.md) | Low support, not biological absence or a depth-only explanation. STMN2 does not identify the cause. |
| K26 Fig.4d conditional replay | Favorable ASO−KD direction under declared assumptions; prefixed ratio **0.585773**, heterogeneous blocks; published three-star band not reproduced. [Report](../reports/k26-conditional-replay-20261111/REPORT.md) | Original observations reused; nesting unresolved, strict v1 disabled. No complete recovery/equivalence or clinical claim. |
| Archived donor / Ikegami cycles | Exploratory tissue pattern; composition/QC unresolved. Ikegami adjusted rank rho **0.31669**, exploratory p **0.07825**, interval **[-0.02342, 0.62758]**; prediction not met. [Donor closure](../reports/stmn2-within-region-20261111/REPORT.md), [Ikegami](../reports/pr53-integration-20261112/REPORT.md) | [Paired sign-test](../reports/paired-stmn2-20261111/REPORT.en.md) p=0.0033 is nominal/exploratory, informed by prior marginals. No causality or further fits on these donors. |
| Finite source screens | No admitted source under recorded criteria. GSE299341 table contains group PSI/dPSI, not per-library counts; linked Zenodo adds no eligible entry identified. [Schema](../reports/gse299341-junction-schema-20261115/REPORT.md), [catalogue](../reports/gse299341-zenodo-catalogue-20261115/REPORT.md) | Bounded eligibility, not global absence. Raw source unselected. Prior sample20 exclusion documented; failure cause unresolved. |

Original metadata audits establish provenance/accounting coherence, not agent FASTQ replay or independent host telemetry. Preserve low/nonzero controls and historical transfer uncertainty.

## Technical replay closure / pending inputs

- **Minimal STMN2 technical replay completed locally:** the supplied 18 November bundle supports all six fixed libraries matching 12 event counts and 30 QC fields, with successful supervision and no cleanup error. Fresh code worktree/dedicated environment on the same PC and original inputs; no independent host was used in that local run. The subsequent cloud pilot covers one library only; neither is biological replication. [Evidence audit and limits](../reports/stmn2-real-replay-20261118/REPORT.md), [guide](../reproduction/stmn2-six-libraries/README.md). Actual raw files are not in the received bundle for agent rehashing. Runtime 7 h 1 min 55 s; original plan/code/source bindings checked. This technical task is closed; no repeat or deletion scheduled. #83 closed without merge; no launch.

- **#37 and #44 issues are closed.** Scientific questions remain conditional: usable independent junction data/unit map for #37; cell→culture→differentiation, units and timing for K26 strict v1. No automatic reopening.
- **AD Workbench:** request acknowledged; active workspace/data access not verified. Require a user-verified file inventory, not inference from email.
- **Author replies:** authorized Wong, Fratta and Quadros requests await substantive input; no new reply verified here, no reminder authorized. A reply need not be a data delivery.
- **PR #83:** additional UNC13A code/protocol prepared, unmerged. User reports offline preparation hash `c02b571fb5a205130616e52722bc2fc8e0f43e589ee026c7f5104e188515512b`; **execution not started**. Recommended pause after effort/value review. Preparation is not a result; no execution scheduled by this cleanup. Reconsider only with a decision each possible outcome would change.

## Closed / retained

K26 conditional replay; 45-donor STMN2 / Ikegami; recount3; GTEx/spinal background; post-deficit / paired-marker screens; GSE252892 original measurement and STMN2 controls/follow-on/audits; GSE299341 design/code/schema/catalogue. Other closures/deferred work remain in history. No equivalent audits, extra markers or model sweeps by inertia.

Keep FASTQs, index and audit archives pending a retention decision; no deletion scheduled. New work must state the uncertainty and decision each possible result changes, then pass [BACKLOG rules](BACKLOG.md#admission-and-stop-rules). No new outreach, cloud spend, personal-data access, laboratory/clinical action or external distribution follows this page.
