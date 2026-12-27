# Current backlog — 27 December 2026

## GSE349169 · After the placement audit

[Audit and limits](../reproduction/gse349169/placement/README.md). The placement and sequence checks are complete. Seek independent motor neuron material with adequate canonical coverage, matched controls and multiple backgrounds. Separate long-read evidence for both junctions on a single molecule from replication of the multi-line contrast. For BEAN1 keep SFPQ, TARDBP, Scramble and untreated cells in the design. No paid work or contact is scheduled.

## GSE349169 · Depth extension complete

[Technical decision and limits](../reproduction/gse349169/REPORT.md). Keep the original anchor and coverage rule. Do not select a new threshold to admit CTRL3. A future independent motor neuron series would need matched controls, adequate canonical coverage, locus placement checks and a way to assess duplicated fragments. For BEAN1, require both untreated and non-targeting controls and examine SFPQ alongside TARDBP. No further acquisition is scheduled. The historical patient-level route below remains closed.

## Detectability route — closed — 17 December 2026

[Reconciliation and AARS1 test](../reports/detectability-reconciliation-20261217/REPORT.md); [novelty and feasibility](../reports/abstention-novelty-20261217/REPORT.md). The AARS1 complementarity reading has been dropped (8/18 informative STMN2 zeros, a weak negative). AARS1 is a published TDP-43 cryptic event (Brown `possible_junctions.csv`: nine knockdown datasets; cord TPR ~35 %, FPR ≤2 %), so its dependence and asymmetry are prior art. No AARS1 task remains (STATE, 17 December). The per-sample abstention **method** was closed by the owner as novel but trivial. **Conditional application, not scheduled:** re-score a published tissue TPR/FPR with uninformative zeros set aside. Admissible only with per-sample cryptic **and** competing-junction counts, and only if a named decision depends on the re-scored value. Do not download the PRJNA1256902 FASTQ for this route.

## Paused — restart conditions for five-gene panel (16 December 2026)

[Closure](../reports/tdp43-panel-cross-context-20261216/REPORT.md). No executable task is scheduled. If the owner restarts: (1) verify Guo final methods/supplement and SYT7 assay labels, resolve the second RAP1GAP boundary; (2) admit an adequately covered human neuronal loss/re-expression time series with documented nuclear TDP-43, verified biological units and matched controls; (3) retain the existing UNC13A matched-history proposal and separate circular/linear measurements, not a duplicate novelty claim; (4) independent tissue with adequate coverage and junction-level specificity controls, especially RAP1GAP, KALRN and UNC13A. No classifier without joint coverage ≥30 donors/group, no new fit of same NYGC donors as independent replication. Historical tasks below remain conditional and are not authorisation to execute or spend.

## Definition audit — closed, residual step moved to engineering — 16 December 2026

[Pre-tests](../reports/definition-audit-novelty-20261216/PRETESTS.md) replace the two items below. Both ran at zero cost and together answer the audit's question: published TDP-43 cryptic-event definitions are **correct and consistent up to coordinate convention** (flanking exon bases versus intron bases, a uniform start −1 / end +1), so there is no disagreement to expose. **Do not pre-register the audit.** Carry forward two things instead. (1) `frattalab/junction_explorer`'s `data/possible_junctions.csv` is a public 18,113-row cross-study table of cryptic junction coordinates with AUC/TPR/FPR and per-study detection — treat it as a reference for any future event selection, and cite it rather than rebuilding it; a snapshot is committed in the report directory for reproducibility of the comparison only. (2) The residual engineering step — convert between flanking-exon and intron conventions and verify every junction against a live index before counting, so a silent zero is distinguished from a real absence — belongs with the instrument-publication work, not research, and needs no pre-registration. Untested: whether other studies use further conventions; Koide 2026's primer positions (needs full text); Zenodo 15977268 (zenodo.org not in the environment allowlist).

## Definition audit — superseded pre-test plan — 16 December 2026

[Novelty check](../reports/definition-audit-novelty-20261216/REPORT.md) leaves the route open but narrower: the general principle that event definitions change results is published (EPBAM 2026), and a 42-fold definition-dependent difference in the STMN2 cryptic exon itself is published (Koide 2026), so the remaining question is only whether the published computational definitions actually agree. Two zero-cost pre-tests, in order, neither authorised to extend into contacting any author: (1) inspect `frattalab/junction_explorer` and Zenodo record 15977268 to establish whether a harmonised coordinate reference already exists — if it does, the route closes; this needs the repository attached to a session, since GitHub access is scoped to this project; (2) a bounded three-source STMN2 coordinate comparison (Brown 2025 supplements, Koide 2026 assay design, and this repository's frozen 14-edge GRCh38 contract) — if all three agree exactly, the finding space is empty and the route closes without a pre-registration; if they diverge, pre-register the audit with that divergence as its first instance. Patent literature was not searched and may matter here, as two cited authors declare filed biomarker patents.

## SRSF3 question — closed in two systems — 16 December 2026

[Cell-line test](../reports/srsf3-autoregulation-20261216/REPORT.md) and [human motor-neuron follow-up](../reports/srsf3-emtab15433-20261216/REPORT.md), both pre-registered and both negative. TDP-43 loss does not detectably alter SRSF3, by junction-level autoregulation reporter in HepG2/K562 or by total abundance in WTC-11 i3 lower motor neurons (ratio 1.000, exact p = 0.98, against an elevenfold TARDBP reduction in the same libraries). **Do not re-cut either contrast.** The only remaining version — poison-exon PSI in TDP-43-depleted human neurons — needs junction-level data that this deposit does not contain and that no public index holds for this study; it would require realignment on a paid host and is not authorised. Reusable, neither scheduled: the frozen SRSF3 poison-exon reporter, and the index-verified HDGFL2 cryptic exon `chr19:4,492,015-4,492,152` as a knockdown-efficacy control. Carry forward for any future use of E-MTAB-15433: the knockdown arm splits by the C/D letter groups on SR-family genes while TARDBP and STMN2 do not, so that structure must be modelled or the study's letter groups treated as a batch factor; and its independent biological unit count remains unestablished.

## SRSF3 question — answered, negative, closed (cell lines) — 16 December 2026

[Report](../reports/srsf3-autoregulation-20261216/REPORT.md). Residual gap 3 of the route-1 novelty check is closed at zero cost with a pre-registered negative: TDP-43 loss does not detectably alter SRSF3 autoregulation in ENCODE HepG2/K562 knockdown libraries, with the reporter validated (P1, 5x drop under SRSF3 shRNA) and the bound stated (a shift under about 1.5x is not excluded). Do not re-cut this contrast. Reusable artifacts, neither scheduled for further use: the frozen SRSF3 poison-exon reporter and the index-verified HDGFL2 cryptic exon `chr19:4,492,015-4,492,152` as a knockdown-efficacy control. Optional, not scheduled and needing a separate decision: (1) apply the frozen reporter to the 16 already-audited E-MTAB-15433 TDP-43 depletion libraries for a better-replicated test of the same prediction, subject to checking those libraries are reachable in an index this project can query at zero cost; (2) a powered neuronal version requires the human neuronal depletion/restoration source this backlog already lists as blocking, and is not authorised. Carry forward: the HepG2 shRNA arm showed no HDGFL2 cryptic induction, so HepG2 TARDBP libraries are not usable as a TDP-43 loss-of-function model without their own efficacy evidence.

## Route 1 (perturbation sweep) — closed as not novel — 16 December 2026

[Novelty check](../reports/perturbation-sweep-novelty-20261216/REPORT.md). Do not pre-register an archive-wide cryptic-junction perturbation sweep: SnapMine (PMID 40715064) already provides it publicly on the same Snaptron index with STMN2 and UNC13A in its panel. Ordered residual options, none scheduled and none authorised: (1) read the SnapMine Methods and Supplementary Table S1 verbatim to confirm whether a formally ranked sweep is a real gap, before any code (zero cost); (2) pre-register the SRSF3 question — do SRSF3 levels track cryptic burden in postmortem ALS tissue — as its own falsifiable contrast; (3) drop the archive direction and return to the collaborator route, which needs explicit owner approval for any contact. Also carry forward, independent of novelty: STMN2 cryptic positivity is reported in 4.6% of human SRA samples and must not be read as TDP-43 loss outside the validated tissue context, and cryptic exons are cell-type-specific (PMID 28153034), so no neuronal panel is assumed to transfer to non-neuronal data.

## Consolidated next decisions — 16 December 2026

No experimental task scheduled by this documentation cycle.

1. Complete run 49783689915 and reconcile cleanup, cost and results with existing controls; update #169/#171 before further computing. No expense authorised here.
2. Keep the three-library expansion and generic multi-event NYGC panel closed/not selected following the [novelty audit](../reports/cryptic-panel-novelty-20261216/REPORT.md). Preserve its [draft plan](plans/2026-12-15-three-pilot-expansion.md) without activating it. Exact pipeline portability remains useful for genuinely different future questions.
3. For AARS_2, prefer the existing local sealed archive and an aggregate-only read-level check, with authorised handling; no new paid acquisition, no public catalogue entry using private-author material.
4. Obtain final Guo supplement and Kanagawa full text, and admit only genuinely discriminating public datasets. A recovery claim needs baseline, verified loss, restored current nuclear abundance/function, never-depleted controls and independent preparations.
5. The narrowed circUNC13A contrast needs metadata from an existing collaborator experiment; the unsent brief remains in #174. Do not duplicate threads or contact without explicit approval.
6. MATR3 blind context screen is not selected for expansion. Retain the controlled assay panel and the negative tissue/F115C findings; PTBP1 stays blocked on exact supplementary coordinates.
7. Engineering and editorial: review the draft release, licence decision, CI dependency correction in #164, catalogue approval and web deployment/source repository verification. See [milestones](../docs/MILESTONES.md) and [publication plan](../publications/RELEASE_PLAN.md).

## Pilot expansion — awaiting owner go/no-go — 15 December 2026

[Pre-registration drafted](plans/2026-12-15-three-pilot-expansion.md); frozen junctions + tested counter ready in `plans/three-pilot-expansion/`. Owner chose **Option B** (powered cohort) and **merged** the spending amendment (PR [#170](https://github.com/luisceb1/ela-research/pull/170), merged by the owner 15 December 2026): the **EUR 15 cumulative envelope** now governs, reusing the `three-sra` path with an owner-pinned expanded NYGC lumbar-cord manifest + the two anchors (SRR12165711 positive, SRR12165782 negative). STMN2 is the primary marker; UNC13A is secondary (rarer, needs depth).

**Documentation cleanup — done, 16 December 2026.** (1) The AGENTS.md cohort section now reads as effective authority (PR [#171](https://github.com/luisceb1/ela-research/pull/171), merged `705073b`). (2) The arithmetic is corrected, but **not to the figure written here**: a sixth pilot run (49783689915, EUR 0.59) was recorded after that PR was drafted, so the ledger's six rows total **EUR 2.91**, leaving **≈ EUR 12.09**, not EUR 2.32/EUR 12.68. The section now states that the ledger, not the prose, is the authoritative running total, so a later run cannot stale it again. (3) PR #169 was **closed unmerged**; the successful runs reached the ledger by another PR, and the header's superseded «Envelope: EUR 5.00» (with its «no further launch permitted» note) now points at the EUR 15.00 cohort envelope. Additionally, the EUR 15.00 figure had been the agent's proposal rather than an owner-stated one; the agent flagged that, the owner confirmed it in chat on 16 December 2026, and the provenance plus «the agent never raises the ceiling» is recorded in the section (PR [#182](https://github.com/luisceb1/ela-research/pull/182), merged `fd1ee04`).

The **`cohort-sra` profile is prepared** as reviewable zero-cost code (commit c42d92e; [infrastructure/private-four/README.md](../infrastructure/private-four/README.md)): `Profile.COHORT_SRA` (bounded 4–12 libraries, role-tagged manifest with one positive + one negative anchor, SHA-256 pin), the worker now writes STMN2+UNC13A junction counts into each `summary.json` `targets` (reproducing run 49572433497: 79/0/0 and 13/23/9), `launch.py cohort-sra` dispatch, `cohort_select.py` offline manifest builder (no accession committed), tests (79 pass) and the **inert** draft workflow `workflow-drafts/private-cohort.yml.disabled`. Remaining before any launch, all owner actions, per the runbook [COHORT_LAUNCH.md](../infrastructure/private-four/COHORT_LAUNCH.md): (1) ~~merge PR #170~~ **done** (merged 15 December 2026), and the documentation cleanup above is **done** (PRs #171, #182); (2) build the cohort manifest with `cohort_select.py` and stage it as a secret, recording its pin; (3) create the protected GitHub Actions Environment `cohort-expansion` (owner as required reviewer, deployment branch restricted to `main`) and store `HETZNER_ELA_PILOT_TOKEN`, `ELA_COHORT_MANIFEST` and, if the pin constant stays `None`, `ELA_COHORT_MANIFEST_SHA256` on it; (4) enable the inert workflow by moving `workflow-drafts/private-cohort.yml.disabled` to `.github/workflows/private-cohort.yml`; (5) supply a fresh X25519 public key per run.

**Ordering matters for (3) and (4):** the Environment carries the required-reviewer gate, so enabling the workflow before the Environment exists would place a dispatchable spending workflow on `main` without that gate. Do (3) first. Step (4) is deliberately a manual owner step and the agent does not take it unasked.

The agent launches nothing until (2)–(5) are done, and currently holds no unused public key. Code status verified on `main` 16 December 2026: the `cohort-sra` profile is merged (PR [#172](https://github.com/luisceb1/ela-research/pull/172)), not pending as earlier notes implied, and its 37 offline tests (`test_profiles.py`, `test_cohort_select.py`, `test_worker_targets.py`) pass.

## MATR3 screen follow-ups — 15 December 2026

[Screen executed and reported](../reports/matr3-splicing-loss-screen-20261215/REPORT.md): positive control passes, blind discovery is confounded by neural identity, ALS-vs-healthy is null. Follow-ups, none urgent: (1) **done** — applied the four-reporter panel to SRP132715 (MATR3 overexpression / F115C, H4 neuroglioma): WT overexpression represses as expected (direction confirmed a fourth way); F115C represses like WT (no splicing-repression LOF on this panel). Extend to other MATR3-mutant RNA-seq with matched controls as it appears; (2) build a neural-identity covariate (PTBP1-target / microexon index) to regress out neuronal splicing before any future tissue screen; (3) seek MATR3-linked ALS/distal-myopathy RNA-seq rather than c9orf72/sporadic cortex for a MATR3-specific ALS test. The **PTBP1 arm** remains blocked on inaccessible event supplements (Ling 2016, Attig 2018 S1–S4) — unchanged by this result.

## Three-library pilot closed — 16 December 2026

The pilot is **closed**. Both pre-registered questions it could answer are answered: the STMN2 recovery gate passes on real postmortem reads (run [49572433497](https://github.com/luisceb1/ela-research/actions/runs/49572433497)) and the AARS1 co-detection check is done (run [49783689915](https://github.com/luisceb1/ela-research/actions/runs/49783689915); [report](../reports/aars1-realread-20261216/REPORT.md)). UNC13A is recorded as untestable at this depth, with the bound stated. Cumulative estimated spend EUR 2.91 of the EUR 5.00 envelope; **remaining EUR 2.09, below the EUR 2.34 launch rule, so no further launch is permitted without a new owner decision**. [Superseded 16 December 2026: the EUR 5.00 three-library ceiling was replaced by the EUR 15.00 powered-cohort envelope, confirmed by the owner, leaving ≈ EUR 12.09; the EUR 2.34 launch rule itself is unchanged and the other launch preconditions still block any run. This bracket records the change without altering what the entry found at the time.] No server, primary IP or SSH key remains (verified by the `verify-cleanup` job and by the Hetzner API); the owner must still confirm the Hetzner console, which the agent cannot see. The `launch-7` private key is spent. The sealed artifact of run 49783689915 expires on GitHub about 23 December 2026, after which no further count can be taken from it without a new run.

No extension follows from this closure. Expanding to a cohort needs the [pre-registration](plans/2026-12-15-three-pilot-expansion.md), a new envelope, and a question the [novelty check](../reports/cryptic-panel-novelty-20261216/REPORT.md) does not already place in Brown et al. 2025 or Kanagawa et al. 2026.

## UNC13A in the same package — insufficient depth — 16 December 2026

Counted at the owner's request from run 49783689915 ([report](../reports/aars1-realread-20261216/REPORT.md#unc13a-added-16-december-2026-same-sealed-package)): UNC13A cryptic up/down **0 / 0 in all three libraries**, canonical skip 13 / 23 / 9, reproducing run 49572433497 exactly; the whole window `chr19:17,641,000-17,643,500` holds exactly one junction per library, so there is no coordinate near-miss. Insufficient support, not absence: with 0 observed the 95% Poisson upper bound on expected reads is 3.0, bounding inclusion only below 18.7% / 11.5% / 25.0%, and an inclusion fraction under about 10% is fully compatible. Bulk lumbar cord does not express UNC13A deeply enough here to test it.

## AARS1 real-read result — co-detection confirmed, n=1 — 16 December 2026

[Report](../reports/aars1-realread-20261216/REPORT.md) and [counts](../reports/aars1-realread-20261216/junction_counts.tsv) from run [49783689915](https://github.com/luisceb1/ela-research/actions/runs/49783689915). Recovery gate passed first and reproduced run 49572433497 exactly (STMN2 cryptic 79/0/0, canonical 332/306/191). **AARS1 uniquely-mapping reads** (STAR intron coordinates, minus-strand CT/AC motif): positive control 11 / 10 cryptic with 319 skipping (3.2%); negative control **0 / 0** with 247 skipping; candidate SRR12167460, which is STMN2-cryptic-negative, **2 / 1** with 248 skipping (0.6%). So the published non-zero `AARS_2` value for that library is not an artefact of single-junction counting, but 2 and 1 reads do not show both junctions on one molecule, do not meet the 20-group diagnostic and cannot estimate prevalence. Pre-registered question answered; task closed. Cost EUR 0.59, remaining envelope EUR 2.09 (below the EUR 2.34 launch rule); cleanup verified by the job and by the Hetzner API. The `launch-7` private key is spent.

## Relaunch for AARS1 — run 49783689915 succeeded, not yet decrypted — 16 December 2026

Run [49783689915](https://github.com/luisceb1/ela-research/actions/runs/49783689915) (`three-sra`, same pinned manifest, SHA-256 `9b4d388d…`) completed end to end in 63 min 27 s; public-safe status passed `canary`, `prefetch`, `index` and all three alignments. Sealed artifact `sealed-three` (9,555,273 bytes). Controller cleanup and verify-cleanup succeeded and the agent confirmed through the Hetzner API that zero servers, primary IPs and SSH keys remain. Estimated cost EUR 0.59; remaining envelope EUR 2.09, **below the EUR 2.34 launch rule**. Purpose: recover the AARS1 junction counts lost when the `launch-6` private key was destroyed with its session's container (the key was generated by an agent session, never printed in chat, and the container was reclaimed on archiving). **No result yet**: decryption needs the owner's `launch-7` private key, and the owner must check the Hetzner console, which the agent cannot see.

## circUNC13A route — closed by owner decision (no contact) — 17 December 2026

[Reading note](../reports/dattilo-2026-reading-20261216/NOTE.md): no public-data route tests the history hypothesis. Do not add back-splice counting to the NYGC cohort run (published). The only route that adds new evidence is the matched-history contrast in the authors' PROTAC/PROTACi system. A [revised brief](../reports/dattilo-2026-reading-20261216/COLLABORATION_BRIEF_REV2.md) (revision 2) is ready for owner review and **unsent**. Owner decision: whether to send anything at all to the Dattilo/Fratta thread (no reply as of 10 December); do not duplicate the existing thread. No contact sent. **17 December [review](../reports/dattilo-2026-reading-20261216/BRIEF_REVIEW_20261217.md):** the fixed 24 h checkpoint may fail its own current-function gate (linear cryptic still ~40 % at 24 h). Revision 3 is a ~190-word follow-up asking one question: c-circUNC13A versus never-depleted sister cultures once function is restored. It acknowledges a possible company restriction (Trace Neuroscience). **Owner decision, 17 December: do not send; the circUNC13A route is closed for this project.** Drafts stay as records only.

## Cryptic-panel route — closed as not novel — 16 December 2026

[Novelty check](../reports/cryptic-panel-novelty-20261216/REPORT.md): do not spend the cohort envelope on an STMN2-negative multi-event panel in NYGC cord (published by Brown 2025 and Kanagawa 2026). Owner decisions pending: (i) key for an AARS_2 re-read of run 49572433497; (ii) Kanagawa 2026 full text for a possible subgroup falsification pre-registration; (iii) review of Dattilo 2026 before revising the circUNC13A brief. No outreach.

## Script organisation follow-ups — 15 December 2026

Optional, none blocks research. (1) Review the family assignments, especially `verify_stmn2_control_audit.py` and `audit_gse121569_design.py`. (2) The seven `recover_ctrl_r2*` variants share 29–51% of their code; consolidate only with human approval because their reports cite exact hashes. (3) Moving scripts into subfolders needs a rewrite of paths in reports, runbooks, workflows and imports; not planned.

## AARS_2 junction support — 15 December 2026

[Aggregate-only record](../reports/aars2-junction-support-20261215/REPORT.md): in the 47 ALS and 44 control `STMN2_1`-zero lumbar profiles the 18/47 vs 0/44 observation reproduces, but only 3 of the 18 have ≥1 read at both junctions (1 has ≥2). Private authors' table, not committed; no message sent. [Pilot pre-registration draft](plans/2026-12-15-aars2-junction-pilot.md): no server, no spend, no reads downloaded; needs owner approval.

## Experiment catalogue review — 14 December 2026

Human review of the [draft catalogue](catalog/README.md) is pending: the six `reproduced` rows, the scoped `discarded`/`superseded` rows, and the 6 rows reclassified out of `archived` in the individual review of the former 58 title-only rows (`independent-marker-source-screen`, `integration-20261030`, `integration-20261111`, `unc13a-minigenome`, and the two HISAT2 technical gates). The 65 former `family-review` rows have since been read in full (no status changed). If the original git history is recoverable, verify plan-before-result order for the `reproduced` rows and drop the squashed-history limitation.

## Paired cervical–lumbar plan — 14 December 2026

[Pre-registration draft](plans/2026-12-14-paired-cord-region.md) for 38 unobserved ALS donors with both regions (GSE272626). Offline contrast code and tests added; exploratory, power 39% in the stated scenario. No server provisioned, no spend authorised, no outcome data. Launching batch 1 needs explicit approval and a new workflow profile.

## Cervical pilot feasibility — 12 December 2026

[Methods and synthetic checks](../reports/gse287256-feasibility-20261212/REPORT.md). GSE287256 public labels reconciled across 12 runs. Treat as a small feasibility pilot. Verify donor independence and junction counts before evaluating any inputs. SRP064478 is a separate metadata lead. No raw launch or molecular results in this update.

## Claim-level evidence lineage decision — 11 December 2026

[Bounded review](../reports/evidence-lineage-gate-20261211/REPORT.md): Newton 2026 already provides cross-context cryptic-splicing meta-analysis, independent tissue validation and explicit sample-overlap accounting. Keep lineage as quality control, not a standalone originality claim. Four selected Brown/Ma RNA-seq analysis links resolve to two named source families, not four verified independent cohorts; Liu RNA-seq subseries GSE126542 is part of GSE126543. Newton's supplementary quantifications and new tissue cohort are a concrete candidate for schema-first admission, pending exact event/assay and unit mapping and a question beyond published analyses. No outcome analysis or raw acquisition scheduled.

## Detectability originality decision — 11 December 2026

[Bounded literature review](../reports/advance-priority-review-20261210/DETECTABILITY_ORIGINALITY_20261211.md): differential RNA-seq detectability is established prior art, including RT-qPCR confirmation in 2022. Depth subsampling and alignment-order sensitivity are also known. Keep the A1/C1 real-read pilot paused pending a material decision-changing technical question; no new execution. Evidence-lineage mapping is a candidate only if overlap changes a defined claim. The matched-history circUNC13A contrast remains the collaborator-dependent biological priority.

Superseded E-MTAB recovery instructions are preserved in the [immutable pre-condensation version](https://github.com/luisceb1/ela-research/blob/2a70448b3dd5ba80faf35fd9dec44c13554c7dc4/research/BACKLOG.md); the sixteen-library audit is complete and no recovery is authorized.

## Brown and integrity decisions — 11 December 2026

[Brown design-only check](../reports/brown-upf1-factorial-source-20261210/DESIGN_DECISION_20261211.md) leaves the biological contrast pending a verified unit/batch map. The optional prefix screen cannot resolve that blocker; retain but do not launch without a separate decision-changing technical question. SIA archive integrated in #127; keep incomplete notice/source checks conditional, and do not resume image engineering or real-paper forensic screening without independent annotated real-blot validation and rights review. No paid processing or outreach authorized.

## Next scientific decision — 10 December 2026

Use the [originality/feasibility decision](../reports/advance-priority-review-20261210/REPORT.md). The broad circUNC13A temporal interpretation is explicit prior art. Prioritize a collaborator's assessment of existing matched-history data, using the [unsent brief](../reports/advance-priority-review-20261210/COLLABORATION_BRIEF.md); no outreach by this change. Recovery-only data do not admit the primary contrast. The optional [detectability pilot](../reports/advance-priority-review-20261210/DETECTABILITY_PILOT.md) now has tested mask/count/compare components. The [integrated executor](../reports/advance-priority-review-20261210/PIPELINE.md) is now verified on artificial FASTQs. It still requires exact study inputs and a justified resource allocation on a host with sufficient capacity; no reacquisition or paid execution scheduled. Do not expand audits or closed candidate screens without decision-changing input.

## NMD source decision — 10 December 2026

[Sinha GSE307054](../reports/sinha-nmd-design-20261210/REPORT.md) cannot separate the target interaction from batch × NMD, even when both guide controls are included. Reopen only on corrected batch metadata or eligible additional units that break the alias. Keep [Zeng #114](https://github.com/luisceb1/ela-research/pull/114) pending the factorial accession or event-level matrix with unit and batch mapping. The Dattilo and Zhu temporal-source requirements below still apply.

## End-of-day priorities and stop rules — 9 December 2026

See [decision ledger](decisions/2026-12-09-evidence-triage.md). Pending concrete data only: Zeng four-arm TDP-43/NMD accession and event-level unit map (#114); Dattilo matched temporal source values and Zhu supplementary data (recorded in integrated #116). No duplicate outreach. Watanabe, GSE94888 RNA, Garone exact-identifier coverage and E-MTAB-15433 conditional retention calculations are closed. No more Garone downloads, peptide sweeps or threshold changes. Pal, Schweingruber and localization gates closed pending concrete new inputs; #83 paused executor archived without launch. Preserve contrary observations alongside supportive evidence. Publication requires separate explicit clearance. No new paid or raw processing scheduled.

## UNC13A history contrast — prospective intake

Use the [study brief](plans/2026-12-10-unc13a-history-contrast.md) to classify any Dattilo or Zhu material that arrives. A recovery-only table enables descriptive persistence review if its preparation map and assay metadata are complete. A history analysis requires the matched never-depleted arm at the fixed 24-hour checkpoint, current TDP-43 measurements and independent development and validation units. Establish assay equivalence tolerances and the minimum meaningful predictive gain before RNA outcomes are reviewed.

## E-MTAB-15433 complete — 8 December 2026

Sixteen-library audit complete; [report](../reports/emtab15433-metadata-intake-20261126/FINAL_REPORT.md) and [matrix](../reports/emtab15433-metadata-intake-20261126/final_matrix.csv). Supersedes archived recovery and launch tasks; no further processing authorized. Next discriminating scientific question requires independently sourced compatible TDP-43 perturbation data with documented independent biological units and preregistered replicate-level analysis. No automatic extension.

Only actionable or explicitly conditional work belongs here. [STATE](STATE.md) gives current evidence; [history](history/README.md) preserves earlier instructions, which authorize no executions.

## Brown UPF1 factorial — design decision pending

The [public source audit](../reports/brown-upf1-factorial-source-20261210/REPORT.md) verifies four libraries per arm and 166.27 GB of compressed reads. The [bounded technical-prefix screen](../reports/brown-upf1-factorial-source-20261210/TECHNICAL_PREFIX_PLAN.md) uses one fixed library per arm to check local detectability. Replicate-level estimates of the interaction require a verified map of biological differentiations and preparation batches. The released group summaries and gene counts do not substitute for per-library junction measurements.

## PFKP context audit closed — 27 November 2026

[Closure and component audits](../reports/pfkp-context-audit-20261127/REPORT.md) document donor-coverage failure, new RNA/protein observations and unresolved context differences. No more PFKP source screens or re-fits scheduled. Revisit only with genuinely discriminating compatible donor-level cell-specific RNA/protein data, a corrected Krach full cohort, or the complete MAXOMOD human RNA contrasts. UNC13A is the next priority, conditional on qualifying independent source data or author/data-access clarification; no automatic reopening of closed tasks.

## Conditional proteomic evidence follow-up

[Five-study comparative audit](../reports/cross-study-proteomics-audit-20261126/REPORT.md) completed, including [Spiteri and Aly](../reports/cross-study-proteomics-audit-20261126/SPITERI_ALY.md). PFKP has mixed direction across studies, and UNC13A has additional descriptive human tissue support without donor-level confirmation from pooled data. Do not repeat closed aggregate-table comparisons. Revisit only with genuinely distinct compatible cell-specific human protein evidence, verified biological units and reported uncertainty. No new execution, contact or spending authorized.

## GSE304550 follow-up — 26 November 2026

The [four-arm factorial reanalysis](../reports/gse304550-factorial-20261126/REPORT.md) is complete at the user-reported count level. Host archive audit reconciles all counts and logs. The bounded current-host provenance audit is closed: 15 recovered logs agree with the archive, 8/8 index shards and the aligner agree with the sealed reference, and five retained SRA files have current SHA-256 fingerprints. Original FASTQ byte identities and executed counter/downloader remain unresolved; revisit only if concrete originals become available, without further routine local scanning. Resolve the M85/M86 differentiation map and publication denominator. Independent validation remains conditional on a separate eligible dataset with verified units and compatible data. No additional transfer or cloud execution is scheduled by this result.

## PRJDB19918 closure — 26 November 2026

[Technical pilot](../reports/prjdb19918-metadata-intake-20261126/PILOT_CLOSURE.md) completed with positive canonical controls and insufficient cryptic support. Keep the remaining seven libraries unselected for execution; revisit only on concrete independent-unit or compatible source evidence and a separate decision. No repeat, further cloud spend or new analysis scheduled.

## Conditional literature follow-up — UNC13A

| Published SALS motor-neuron cohort, UNC13A | Supplementary Table 7 reports an UNC13A-annotated differential-splicing cluster (adjusted (P=0.0156)). | Exact junction coordinates are absent from the inspected table; UNC13A is not listed in Table 8's defined TDP-43-knockdown overlap. Not an exact-event confirmation or project reproduction. Revisit only with event-level counts/coordinates and verified biological units. [Audit](../reports/unc13a-sals-motor-neuron-supplement-20261126/REPORT.md). |

No additional source search, data access request, or analysis is scheduled. The article's linked clinical and sequencing data are described as controlled-access; use them only if access and permissions are independently available and the source supplies the event-level data needed for the question.

## Completed technical contribution

- Independent-host STMN2 fixed pilot closed: 7/7 numerical fields match for one control library; evidence and resource cleanup verified. [Pilot closure](../reports/stmn2-hetzner-pilot-20261126/REPORT.md). No additional cloud library or repeat is scheduled; further paid execution requires a separate decision. The local six-library coverage and scientific data gates remain distinct.

Minimal six-library STMN2 replay completed locally; the [18 November evidence audit](../reports/stmn2-real-replay-20261118/REPORT.md) reconciles the supplied plan/code/receipts, all six libraries and preprocessing/alignment QC. Exact agreement in 12 event counts and 30 QC fields; no recorded supervisor/cleanup failure. Same PC and original biological inputs; not independent-host or donor replication. Task closed, without another replay or source deletion. ADWB/author metadata gates and the #83 closure remain unchanged.

## Conditional work — no new execution scheduled

| Input / decision needed | First useful action | Completion / stop |
|---|---|---|
| Verified ADWB workspace/file inventory or independent source manifest with junction data, conditions, biological units/batches and access terms | Inspect schema/provenance/overlap before outcomes; #37 remains closed | Accept/pending/reject table; only an eligible input justifies a separate prospective analysis. |
| K26 cell/repeat/well/culture/differentiation, unit and chronology clarification | Compare with disabled strict v1; #44 remains closed | Enable only if design requirements pass; otherwise retain block, no star-recovery model sweep. |
| Wong same-animal functional measurement and timing before dose | Check baseline/endpoint/dose linkage | Update chronology/limits. Age/tremor alone does not satisfy the gate; undocumented deficit is not proof of no deficit. |
| Decision-changing input for archived PR #83 | State what high/low/indeterminate additional UNC13A support would change | Execution not started; recommended pause. Plan/data retained. No execution or merge authorized by housekeeping. |
| Concrete new GSE299341 count/provenance artifact | Resolve SRR relationship, UMI/duplicates, RNA culture/batch linkage and count units | Raw source unselected. Known aggregate table already rejected for per-library counts; do not inspect it again as a new lead or download 86.56 GB by default. |

Existing requests already sent; no reminder/contact scheduled. Without qualifying input, keep work conditional rather than create an equivalent audit/search.

## Admission and stop rules

1. State the uncertainty and decision each possible result would change. CPU or file availability alone is insufficient.
2. Preserve source/version/digest/restrictions. Verify sample identity, independent units, technical repeats, exclusions and overlap; runs/fractions/cultures are not automatically donors or backgrounds.
3. Inspect schema, units, missingness, coordinate/filter conventions before outcomes. Gene counts/group PSI are not raw junction support.
4. Commit question, estimator/unit, exclusions, controls, resources and stop rule before target analysis. The 20-group diagnostic is descriptive, not replication/significance; conditional ~200 canonical is not a hard gate. The earlier three-background rule applies only to its original question, not universally.
5. Retain negatives/uncertainty/corrections and propagate changes to summaries. No more models/thresholds on closed donor datasets or simulations substituting for experimental evidence.

## Blocked on external data — 15 December 2026

Four issues track blockers that no further analysis of data already held can resolve. Their bodies were last reviewed on 3 November 2026 and the issues have no comments and no commit message since then mentions these datasets. Reopen work only with the stated new input; do not repeat the completed audits.

| Issue | Blocker | Reopen only with |
|---|---|---|
| [#1](https://github.com/luisceb1/ela-research/issues/1) | Scale and parity of the GSE310723/GSE315972 uniqueCounts, and read-level QC. Matrix, GTF and mapping audits are complete. | A primary file or documentation that explains the count scale and supports read-level verification. |
| [#2](https://github.com/luisceb1/ela-research/issues/2) | Direct junction support, coverage and event identity for STMN2/UNC13A in the Iso-Seq data. | Reads, alignments or junction counts with verifiable metadata. |
| [#20](https://github.com/luisceb1/ela-research/issues/20) | Coverage, assignment and direct support for the global junction catalogue. The 821 keys without a match in limited references are not discoveries. | A new primary source resolving those points. |
| [#14](https://github.com/luisceb1/ela-research/issues/14) | Two separate blockers: the design and dependencies of a GSE121569 refit, and a primary file resolving four UNC13A aliases and two STMN2 strand conflicts in SH-SY5Y. | The matching new input for each part. |

#1, #2 and #20 concern the same GSE310723/GSE315972 data and the same missing input. The evidence is in [the GEO audit](../reports/geo-audit/REPORT.md), [isoform mapping](../reports/isoforms/REPORT.md) and [global junction geometry](../reports/global-junction-geometry/REPORT.md). These pointers add no analysis and no new conclusion. All four issue bodies point to STATE and BACKLOG for their operating state; this section provides it.

## Deferred / housekeeping

AGRN, CAMK2B, synthetic MEA and UNC13A post-deficit v0.4 remain deferred; see [archived backlog](history/BACKLOG-before-condensation-20261116-main-4dad800.md). Keep current pages concise; archive superseded versions. Correct current-document spacing only after checking numbers/identifiers. Do not rewrite sealed references, raw metadata, hash manifests or historical reports. Retention undecided. No outreach/spend/personal-data/laboratory/clinical/external distribution without specific authorization.
