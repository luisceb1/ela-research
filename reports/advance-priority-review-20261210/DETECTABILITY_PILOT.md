# Paired-end depth pilot: prospective technical comparison

10 December 2026. Proposed pilot only; no new FASTQs, alignments or counts generated.
This is a distinct pipeline question, not reopening the completed descriptive measurement.

## Question and prediction

Does retaining raw read pairs before the complete frozen pipeline change selected junction support relative to applying the identical pair mask to eligible groups from the full-depth alignment?

Working prediction: at 50% raw-pair retention the two procedures yield identical per-event counts and threshold classifications. Any nonzero difference falsifies exact equality for that event and library. This is a technical prediction informed by existing full-depth counts, not a blinded biological hypothesis or a test of NMD.

## Fixed pilot and admission

Use A1/ERR15368327 and C1/ERR15368335 from E-MTAB-15433, selected by first declared label within control and KD. Selection is informed by the known dataset; C1's partial UNC13A support is preserved, not repaired by choosing a stronger library. The pilot cannot estimate population performance or independent biological uncertainty.

Before execution require the exact paired inputs, complete size/MD5/SHA-256 identities, full frozen counter and reference, validated environment, free disk and resource ceiling. Pin these in a new execution manifest. The existing final report's original files were deleted. No whole-study reacquisition, paid lease or additional resource authorization follows this proposal.

## Comparison

1. Reproduce the two full-depth libraries with the frozen pipeline; all five event counts and named QC fields must match the archived baseline before reduced-depth interpretation. A mismatch stops the pilot for provenance review.
2. For each of five predetermined seeds (101, 102, 103, 104, 105), retain pairs at fraction 0.5 using a deterministic, versioned pair-identity hash and seed. Retain both mates together, original order and all qualities. Validate complete pairing and reject duplicate or ambiguous pair identifiers. Record input hashes, retained-pair count and mask identity.
3. Run fastp, HISAT2 and the original counter with unchanged parameters on each reduced FASTQ pair.
4. Apply exactly the same raw pair mask to eligible query groups of the corresponding full-depth alignment, then use the unchanged counter. Do not substitute independent Bernoulli draws on aggregate counts.
5. Report reduced-pipeline count minus masked-full-alignment count for STMN2 canonical/cryptic and UNC13A canonical/left/right, separately by library and seed. Also record each event's threshold classification and all declared QC fields.

Raw pairs and post-alignment eligible groups are different units. Identical masks, traceable name handling and a full-depth baseline distinguish this comparison from the existing binomial calculation. The pair sampler, baseline-mask adapter and count comparator are implemented in [depth_pair_mask.py](../../scripts/depth_pair_mask.py), with [component instructions](SOFTWARE.md). The resource-bounded fastp/HISAT2 executor, input admission and real-data run remain pending; this is not yet an end-to-end runnable pilot.

## Interpretation and stop

Exact agreement is a useful technical validation of this frozen pipeline at this depth, not a new disease mechanism or proof for other pipelines. A difference requires inspection of the affected pair identities and stages before attributing it to preprocessing or alignment. Report every event and seed; no alternative fractions, aligners or thresholds chosen after outcomes.

Report all per-event results rather than ranking genes under unequal one-edge/two-edge rules. Preserve the original separate 20-group diagnostics and report both UNC13A edges; they are not additive molecules. No clinical false-positive rate is estimated from these two controls/KD libraries. Seeds are technical perturbations of the same inputs, not independent samples; five seeds do not support a precise probability estimate.

If a complete, verified run reproduces full-depth baselines and no pipeline discrepancy appears, close the pilot. If discrepancies are reproducible and materially change the documented use decision, propose an independently sourced validation study before expanding. A broader depth curve, optimal threshold, universality claim or publication requires additional design and evidence.

## Execution status

Protocol and offline mask/count/compare components defined; 26 synthetic controls pass, including original-counter integration on generated BAM fixtures. The fixtures were not aligned from FASTQ and are not biological measurements. Acquisition, full executor, runtime, disk, executable versions/hashes and compute ceiling remain unresolved. No raw-data execution scheduled. Existing aggregate probabilities remain mathematical results. The [scientific decision](REPORT.md) explains why this optional pilot must not displace a collaborator-enabled biological study.
