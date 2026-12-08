# Synaptosomal cryptic RNA partition — source admission (2026-12-08)

Status: pending; no target counts inspected. Scope approved on 8 December: subcellular localization. Zeng NMD source gate (#114) remains blocked pending external clarification; no concurrent NMD computation.

## Source and novelty
Published article, Acta Neuropathologica 152:41 (2026), DOI 10.1007/s00401-026-03084-5, PMID 42789089, PMCID PMC13615078. Public RNA accession GSE344875; proteomics PXD083082. GSE344875 was previously scope-rejected in reports/recount3-metadata-stageA-20261112/records.tsv for the matched TDP-43 depletion question. That decision is unchanged. Figure 8 and its homogenate comparison already describe cryptic junction detection in frontal cortex fractions; repeating presence or significance is not novelty. The iPSC-derived cortical neuron model is the only candidate for this new analysis; postmortem individual-level material is excluded. No individual genotype, clinical metadata, raw reads or personal data retrieval. The source distinguishes H0 homogenate and P2 synaptosome-enriched fractions, not pure soma versus presynaptic terminal.

## Question
Within matched iPSC neuronal preparations, is the change in cryptic-versus-canonical junction support from H0 to P2 different between STMN2 and UNC13A? Is the difference associated with the published disease-model versus control groups? This is a relative partitioning question, not proof of transport, local translation, NMD or TDP-43 causality.

## Prospective admission
- Confirm fraction-specific processed junction counts, genome/strand/convention, both UNC13A cryptic edges and their canonical competitor, STMN2 cryptic/canonical competitor, technical count unit, explicit zeros versus missing values.
- Require verified H0/P2 pairing from the same neuronal preparation, documented independent cell-line backgrounds and differentiation/batch hierarchy, at least three independent backgrounds per group for the group contrast. Do not equate aliquots, fractions or differentiations from one background to independent backgrounds. No personal data.
- Confirm fraction QC/enrichment and nuclear/cellular contamination controls, extraction/library protocol comparability, coverage and batch confounding. Gene-level counts and group PSI alone cannot answer the event-level question.
- Proteomics is secondary and deferred unless molecular samples and independent units can be reconciled. Protein abundance does not identify a cryptic peptide or local translation.
- Before any outcomes: fix exact estimator, minimum event-specific coverage, uncertainty/equivalence margins and missingness rules. Compare both UNC13A edges separately, do not add them as molecules. An eligible within-preparation change in junction-support odds between fractions can be compared across genes and groups; no pseudocount-driven evidence, pooling of incomparable counts or molecular PSI assertion. No inferential test from technical replicates.
- Directional differential partitioning robust to fraction QC and both edges supports a fraction-associated difference; a precise negligible difference weakens it; sparse counts, discordant edges, unmatched fractions, contamination or missing controls are indeterminate. Even a positive result cannot identify active RNA transport or causality.

## Bounded current task
Check only public series/project-level metadata and file inventories (GEO supplementary index, PRIDE file type counts). Do not download sample matrices, clinical records, or FASTQ in this mixed-source dataset. Return the inventory with source URL, byte size and SHA-256, or explicit errors. No target analysis, no spending, no external messages, no merge or public findings update. A successful inventory is not admission. If no suitable cell-culture-only processed junction source is identifiable, stop and request a concrete source or explicitly authorize a different scope.
