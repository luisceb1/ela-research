# E-MTAB-15433: complete descriptive junction audit — 8 December 2026

**Evidence category:** Technical reproduction within one deposited source study; not independent biological replication. All sixteen planned libraries completed. Original study: [Sensitivity to TDP-43 loss and degradation resistance determine cryptic exon biomarker potential](https://pmc.ncbi.nlm.nih.gov/articles/PMC12667841/); source accession [E-MTAB-15433](https://www.ebi.ac.uk/biostudies/arrayexpress/studies/E-MTAB-15433). WTC-11-derived lower motor neurons, control and TDP-43 knockdown. This reanalysis is not a new experimental cohort or independent validation of a therapeutic mechanism.

## Question and methods

The [prospective completion plan](COMPLETION_PLAN.md) asks whether the initial descriptive response persists across every deposited library, not whether a population effect is statistically significant. A1–A4/B1–B4 controls, C1–C4/D1–D4 knockdown; independent biological unit count and pairing not established. The extension was informed by the first four libraries. No p-values, assumed biological sample sizes, pooling of edges into unique molecules, or post-hoc threshold changes. PFKP excluded.

The [pilot](pilot_input_manifest.json), [follow-up](followup_input_manifest.json) and [completion](completion_input_manifest.json) manifests lock 32 original paired FASTQs (131,971,821,470 compressed bytes). All measured libraries used fastp 0.23.4 (same executable SHA-256), HISAT2 2.2.3 native (rebuilt executable hashes vary), PySAM 0.23.3, the same sealed hg38 index and event coordinates and identical normalized preprocessing/alignment commands. HISAT2 --no-mixed --no-discordant --fr -p 2 --seed 0 -k 2 --reorder --no-unal --no-temp-splicesite. Count unit: eligible contiguous paired query group per event per library, 15-base anchor. UNC13A edges are separate observations, not additive unique transcripts. See [sealed UNC13A targets](../../research/references/unc13a_targets_sealed.json), [sealed STMN2 targets](../../research/references/stmn2_targets_sealed.json), [counter](../../infrastructure/hetzner/emtab15433_counter.py). Artifact-level SHA-256 and CRC checked for all sixteen ZIPs; input receipts (32 mates) match sealed sizes/MD5 and recorded SHA-256; staged receipts match remote receipts for four staged libraries. Reference and counter hashes and normalized commands match across all plans; QC group partition reconciles. Original raw files deleted, so no independent raw-file rehash or new realignment in this audit. Zero marked duplicates is not proof of deduplication.

## Complete matrix

| Library | ENA run | Condition | UNC13A canonical | Left | Right | STMN2 canonical | Cryptic | Eligible groups |
|---|---|---|---:|---:|---:|---:|---:|---:|
| A1 | ERR15368327 | control | 87 | 0 | 0 | 8029 | 0 | 49343358 |
| A2 | ERR15368328 | control | 84 | 0 | 0 | 7637 | 1 | 45863057 |
| A3 | ERR15368329 | control | 86 | 0 | 0 | 6650 | 1 | 51208999 |
| A4 | ERR15368330 | control | 92 | 0 | 0 | 7165 | 1 | 42408756 |
| B1 | ERR15368331 | control | 103 | 0 | 0 | 8219 | 1 | 47836608 |
| B2 | ERR15368332 | control | 97 | 0 | 0 | 7968 | 4 | 43536700 |
| B3 | ERR15368333 | control | 91 | 0 | 0 | 8132 | 2 | 42697806 |
| B4 | ERR15368334 | control | 91 | 0 | 0 | 8431 | 1 | 45975846 |
| C1 | ERR15368335 | TDP43_KD | 11 | 17 | 24 | 449 | 2053 | 46664191 |
| C2 | ERR15368336 | TDP43_KD | 7 | 21 | 33 | 507 | 2199 | 53161390 |
| C3 | ERR15368337 | TDP43_KD | 8 | 24 | 29 | 406 | 1611 | 40778661 |
| C4 | ERR15368338 | TDP43_KD | 8 | 20 | 23 | 421 | 1763 | 43780714 |
| D1 | ERR15368339 | TDP43_KD | 9 | 24 | 26 | 355 | 1511 | 47009535 |
| D2 | ERR15368340 | TDP43_KD | 7 | 37 | 44 | 370 | 1582 | 49606556 |
| D3 | ERR15368341 | TDP43_KD | 8 | 21 | 35 | 376 | 1646 | 44425403 |
| D4 | ERR15368342 | TDP43_KD | 15 | 26 | 41 | 349 | 1501 | 43109450 |

Machine-readable [final_matrix.csv](final_matrix.csv) includes all five counts, QC, commit and artifact IDs and SHA-256. Total eligible groups: 737,407,030; group counts are not biological replicates.

## Prespecified diagnostic evaluation

- Canonical support in both genes: 16/16 libraries.
- STMN2 cryptic: controls 0–4; KD 1,501–2,199. All eight KD libraries exceed the maximum control and the fixed 20-group threshold.
- UNC13A: both cryptic edges zero in each of eight controls. KD left 17–37, right 23–44. Seven of eight KD libraries meet both fixed 20-group thresholds; C1 left=17, right=24 is partial and retained. Every KD library exceeds the observed control support on both edges. Canonical support ranges: UNC13A controls 84–103 vs KD 7–15; STMN2 controls 6,650–8,431 vs KD 349–507.
- Descriptive depth sensitivity: per million eligible groups, STMN2 cryptic controls 0–0.092 vs KD 31.891–43.995; UNC13A left controls 0 vs KD 0.364–0.746, right controls 0 vs KD 0.514–0.951. No overlap, but this denominator is sequencing eligibility, not gene-specific expression or PSI. No normalized causal effect estimate or inference.

## Operational closure and limits

D4 succeeded in [run 47907483445](https://github.com/luisceb1/ela-research/actions/runs/47907483445) after two recoverable timeouts; both staged FASTQs passed exact source identity before cloud admission, remote checks passed, and independent final cleanup passed at 22:40:22 UTC on 7 December. Completion-phase cumulative conservative nominal ledger EUR 7.814543, including failed leases, under approved EUR 8.50 cap; earlier two pilot phases are separate. Not a provider invoice. Previous failed acquisitions and recoveries retained in [first interruption](COMPLETION_INTERRUPTION.md), [second](COMPLETION_INTERRUPTION_2.md), [third](COMPLETION_INTERRUPTION_3.md), [staged recovery](STAGED_RECOVERY.md), [last two](LAST_TWO_RECOVERY.md) and [D4-only](D4_ONLY_RECOVERY.md). No missing libraries or additional paid analysis authorized.

Interpretation: consistency of technical splice support across deposited libraries strengthens reproducibility of the known pattern within this dataset. Not an independent biological replication, diagnostic validation, causal mechanism discovery or evidence of rescue, NMD mechanism, clinical benefit or treatment efficacy. Library-level independence/pairing and within-letter biological structure remain unresolved. Next discriminating test: independently sourced TDP-43 perturbation dataset with documented biological units and compatible event definitions, using a preregistered replicate-level analysis; do not extend the present study's inference by treating technical libraries as biological replicates.
