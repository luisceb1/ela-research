# GSE307054 design audit for the TDP-43 × NMD interaction

**10 December 2026. Decision: exclude the deposited roster from the primary factorial contrast.** This is an analysis of public cell-culture metadata. No expression or splice-junction outcomes were examined.

## Question and evidence

Could the Sinha dataset supply an independent contrast for whether NMD inhibition increases cryptic junction support more for UNC13A than for STMN2 under TDP-43 depletion? The four conditions must permit an interaction that can be distinguished from sequencing batch, with verified independent units and compatible event counts. The earlier GSE307054 screen addressed a different question about genetic backgrounds and simple TDP-43 depletion. This audit examines the four deposited NMD regimens individually. [Earlier screen](../recount3-metadata-stageA-20261112/INTERPRETATION_REVIEW.md) · [Sinha et al., preprint](https://doi.org/10.1101/2025.06.28.661837) · [GEO GSE307054](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE307054)

The deposited sample metadata and GEO sample titles account for all 22 libraries. The shared controls (`CON`, GSM9214870–GSM9214871) and all four NMD-only pairs are in `batch1`. The TDP-43-only pair (`TDPKD`, GSM9214882–GSM9214883) and all four combined pairs are in `batch2`. The extra guide controls (`SgC`, GSM9214880–GSM9214881) are also in `batch2`. The file supplies replicate labels `1` and `2`; no independent differentiation or pairing is established by those labels. [Deposited metadata](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE307nnn/GSE307054/suppl/GSE307054_meta.csv.gz) · [GEO sample records](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE307054&targ=gsm&form=text&view=brief)

| NMD regimen | NMD-only, batch 1 | TDP-43 KD + NMD inhibition, batch 2 | Rank of 6 columns | Rank including guide controls |
|---|---|---|---:|---:|
| XRN1 | `CX`, GSM9214872–GSM9214873 | `TX`, GSM9214884–GSM9214885 | 4 | 5 |
| XRN1 + UPF1 | `CXU`, GSM9214878–GSM9214879 | `TXU`, GSM9214890–GSM9214891 | 4 | 5 |
| XRN1 + SMG6 | `CXS`, GSM9214874–GSM9214875 | `TXS`, GSM9214886–GSM9214887 | 4 | 5 |
| UPF1 + SMG6 | `CUS`, GSM9214876–GSM9214877 | `TUS`, GSM9214888–GSM9214889 | 4 | 5 |

## Interpretation

For each fixed regimen the four-arm design contains two libraries per arm. With binary indicators `T` for TDP-43 depletion, `N` for NMD inhibition, and `B` for batch 2, the terms evaluated are `1, T, N, T×N, B, B×N`. In the four-arm comparison `T = B` and `T×N = B×N`. Adding the guide controls breaks the first equality and leaves the second exact, because `batch2` has no NMD-only library. The guide-control calculation deliberately tests the most permissive design using those controls. It does not assert that the controls are interchangeable.

A difference-in-differences can be calculated under an additive batch assumption. In these data it cannot establish that the NMD contrast differs by TDP-43 status rather than by batch. A difference between genes would in turn require ruling out different batch-by-NMD shifts for the two genes. Adjustment for an additive batch term, processing more reads from the same libraries, or pooling regimens cannot resolve the exact interaction alias. The numerical rank check uses the design matrix only and gives no evidence that a batch effect actually occurred.

## Reproduction and limits

- The [deposited metadata](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE307nnn/GSE307054/suppl/GSE307054_meta.csv.gz) returned HTTP 200, 501 bytes and SHA-256 `9ecfe4771b2941ab384fa832108768767a3d22e8a792e83fb38d2c117eaf7952`. Run `python reports/sinha-nmd-design-20261210/audit_design.py /path/to/GSE307054_meta.csv.gz` from the repository root. The script verified the source hash, 22 unique sample names, arm counts, guide-control placement, exact aliases and ranks for all four regimens. It uses standard-library Python and exact rational elimination.
- The [GEO sample response](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE307054&targ=gsm&form=text&view=brief) returned HTTP 200, 69,972 bytes and SHA-256 `97cea72dd74459139b0106efa2707817743a82505039f9207f44c2b98c4f3f7c`. The first 64 KiB attempt hit its cap; a metadata-only request capped at 256 KiB recovered all 22 titles. The titles were used to confirm the treatment identities and accessions listed above. The GEO inventory names a counts CSV and a DESeq2 RDS. Neither was downloaded and their event-level suitability was not assessed. [Supplement inventory](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE307nnn/GSE307054/suppl/)
- The [Zeng source check](https://github.com/luisceb1/ela-research/actions/runs/48047697463/job/147413026348) executed successfully and recorded a pending decision. Its PubMed and GEO queries returned no accession for the new factorial libraries, and the article and supplement steps timed out. The published preprint identifies its four arms and reports differential NMD sensitivity of the UNC13A and STMN2 products. The proposed project contribution is a direct, replicate-level RNA-seq interaction estimate with matched event counts and safeguards against batch effects. The manuscript's availability statement does not give the new accession. [Zeng et al., preprint](https://doi.org/10.1101/2025.07.09.664014) · [PR #114](https://github.com/luisceb1/ela-research/pull/114)

## Next discriminating input

For Zeng, require the exact accession or the event-level matrix, sample-to-preparation mapping, and batch-by-arm map. Proceed to a prospective effect analysis if the four arms identify the interaction, with adequate coverage and validation of independent units. For Sinha, reconsider the primary contrast only on corrected batch metadata or additional eligible units that break the interaction alias. Dattilo paired temporal values and the Zhu supplements remain separate pending inputs for the circular-RNA question.
