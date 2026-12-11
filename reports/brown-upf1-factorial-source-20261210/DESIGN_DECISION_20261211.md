# Brown TDP-43 × UPF1: factorial admission decision

11 December 2026. **Pending biological-unit and batch map; no raw-read screen or target-outcome analysis authorized by this decision.** This note extends the 10 December source audit without repeating the source search.

## Question and originality

The published Brown study already describes the differential NMD sensitivity of UNC13A and STMN2 ([primary article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12667841/), Fig. 2). A source-level junction reanalysis can quantify a method-specific contrast; it does not discover that general difference or independently replicate Brown. A distinct measurement could be useful only if it resolves a specified question not answered by the published group summaries.

## Design-only check

The archived libraries.tsv was read without inspecting outcomes. All 16 run and 16 BioSample identifiers are unique, with four labels per arm. This is not a verified biological replicate count. For each fixed event, define a prospective interaction on a prespecified common junction-support scale:
I = (Y11 - Y01) - (Y10 - Y00), with TDP-43 status first, UPF1 status second. A differential interaction across the two genes requires a defined comparable scale, handling of zeros/denominators and an independently supported experimental-unit model before outcomes.

Gaussian elimination (tolerance 1e-10) on the sixteen design rows gives:

| Illustrative design (not inferred metadata) | Columns | Rank | Rank without T×U | T×U identifiable in this model |
|---|---:|---:|---:|---|
| Intercept, T, U, T×U | 4 | 4 | 3 | Yes |
| Above plus three indicator columns for hypothetical balanced blocks 2–4 | 7 | 7 | 6 | Yes |
| Above plus three block×U columns | 10 | 10 | 9 | Yes |
| Four-arm model plus batch=T and batch×U | 6 | 4 | 4 | No |

To reproduce, expand the four treatment combinations using the four recorded labels, set T=1 for TDP43_KD and double_KD, U=1 for UPF1_KD and double_KD, and construct the columns as above. Remove the T×U column and recompute rank. These are sensitivity scenarios for identifiability, not observed assignments. A shared sequencing run/lane among sampled headers does not eliminate biological or preparation-batch confounding. The recurring labels 1–4 cannot be promoted to blocks without evidence. Unlike Sinha, no actual batch alias has been established here.

## Resource and value decision

- Full compressed roster: 166,271,288,934 bytes.
- Four fixed label-1 libraries: 38,710,613,094 bytes compressed.
- Fixed prefix screen cap: 8 mates × 128 MiB = 1,073,741,824 bytes (1 GiB). No target outcomes were read. The prefix plan samples one library per arm, tests exact 40-base motifs, and is not an alignment-based or biological interaction estimate.
- Existing accessible group PSI summaries and gene counts cannot substitute for sample-level junction measurements.

A positive prefix detection would establish limited library-level technical feasibility only. A negative result would remain ambiguous because of sampling, exact-match sensitivity and support. Neither changes the biological admission decision, and the published direction is already known. Do not execute it now simply because it is cheaper; retain the frozen plan for a concrete, separate technical decision. Do not acquire the full roster or incur costs.

## Next discriminating input

A run-to-differentiation / preparation-batch map, confirmation of what labels denote across arms, and preferably per-library junction counts or an eligible existing alignment resource. If the design passes, predefine the estimand, count handling, independent-unit uncertainty and originality question before any outcome screening. If the interaction is aliased or the source cannot support uncertainty, close it for the primary biological objective. No new author contact, downloads, experiments, publication or website update by this change.
