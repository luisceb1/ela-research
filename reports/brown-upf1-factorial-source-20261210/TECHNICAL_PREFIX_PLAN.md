# Four-library junction-prefix screen

**Frozen before target screening, 10 December 2026.** The operational question is whether a small public-read prefix contains high-quality exact matches spanning the five already sealed UNC13A and STMN2 junctions. Biological preparation and batch assignments are not required for a library-level detection check. They remain unresolved for an interaction estimate with biological uncertainty.

| Condition | Fixed library |
|---|---|
| Control | SRR33375004 |
| UPF1 KD | SRR33374948 |
| TDP-43 KD | SRR33374959 |
| Double KD | SRR33375008 |

Use the first deposited label in each condition. The common label is a selection rule and does not imply pairing across conditions. Use the same first **1,000,000 synchronized read pairs** from each library, with a compressed HTTP range cap of 128 MiB per mate. Each mate is read from the pinned ENA URL. Establish the exact response range and match the SRA read-pair identifiers. Retain byte receipts and aggregate counts, without complete FASTQs. The known source prefix data place these four libraries on the same instrument run, flow cell and lane for the headers inspected.

Construct the exact junction-spanning string from the sealed hg38 intervals and 20 exonic bases on either side. Use the pinned UNC13A reference window from the repository and a separately verified UCSC hg38 window for STMN2. Search the forward genomic representation and its reverse complement. Require all 40 matched bases to have Phred ≥20. Count a pair once per junction even when both reads match. Preserve the two UNC13A cryptic edges separately. The check targets exact strings without a genome-wide mapping, multimapper estimate or sensitivity calibration. A match is screening evidence compatible with the specified junction. It does not carry the existing alignment counter's MAPQ, NH, strand or CIGAR guarantees.

Expect at least one exact canonical match per gene in each technically informative library. A cryptic match supports proceeding to a genome-wide alignment check if a resource window is available. If no qualifying cryptic match is seen, report the observed prefix and its size without asserting absence. If a library fails acquisition, pairing or the fixed prefix limit, report it as incomplete. No alternate library, threshold adjustment, condition contrasts, p-values, or biological replicate counts in this screen.
