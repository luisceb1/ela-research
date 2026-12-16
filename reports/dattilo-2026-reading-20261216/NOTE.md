# Reading note: Dattilo et al. 2026, cryptic circular RNAs — what it leaves open for this project — 16 December 2026

**Literature reading only. No data downloaded, no analysis, no spend, no contact.** Source: Dattilo,
Pellegrini, …, Ward, Fratta. "TDP-43 dysfunction induces cryptic circular RNAs in ALS/FTD."
bioRxiv, 17 September 2026, DOI 10.64898/2026.09.17.752342, PMID 42779765, PMC13596441 (a
preprint, not peer-reviewed). The text was read from the PMC open-access BioC export on
16 December 2026 and searched by keyword plus the relevant Results/legend passages; it was not read
end to end. Earlier repository readings (8–10 December) cited the same PMC record, Discussion
page 11.

## What the preprint already does (claims as stated by the authors)

| Area | Reported | Consequence for this project |
|---|---|---|
| Cell models | circRNAs found with CIRI2 in four neuronal TDP-43 knockdown datasets (SH-SY5Y, SK-N-BE(2), i3LMN, i3N). TDP-43 loss creates *de novo* "cryptic circRNAs" (c-circRNAs). | Discovery of c-circUNC13A is theirs. |
| Postmortem tissue | NYGC ALS Consortium, **1,863 samples, five CNS regions including cervical and lumbar spinal cord**; CIRI2 back-splice counts; 466 c-circRNAs (in <5% of controls), 65 with ≥3-fold ALS-TDP enrichment; c-circRNAs compared between the lowest and highest quartiles of the TDP-43 cryptic burden score. | **Counting c-circUNC13A in NYGC cord ourselves would be a replication.** That includes adding back-splice detection to the cohort pipeline. |
| Targeted assay | Rolling-circle RT (Induro) assays; combined model AUC 0.99 for TDP-43 pathology in tissue; frontal cortex RT-qPCR in 21 controls, 56 FTD-TDP and 12 FTD-non-TDP. | Biomarker performance is already claimed. |
| Detectability | c-circRNAs resist NMD, are mostly cytoplasmic, are "more stable and readily detectable" than linear cryptic exons; STMN2 cryptic is "often undetected or supported by only a few reads" in bulk. | In tissue, a sample that is circ-positive but linear-negative **cannot be separated** into "past dysfunction (footprint)" and "simply better detectability". Tissue data cannot test the history hypothesis. |
| Kinetics (Fig. 4C) | Halo-TDP i3 neurons, PROTAC depletion: linear UNC13A cryptic exon plateaus by 24 h; c-circUNC13A keeps rising to 72 h. Recovery after 14 days of depletion (switch to inactive PROTACi): linear about 40% and circular about 80% of initial at 24 h. RT-qPCR, relative to the time-0 value of each arm, **n = 3**. | Persistence is shown **relative to its own starting level only**. No never-depleted sister arm and no matched measurement of current nuclear TDP-43 function at the checkpoint are reported in the passages read. |
| Co-regulation | Deleting the UNC13A cryptic exon (ΔCE, SH-SY5Y) abolishes c-circUNC13A. UNC13A cryptic-exon ASOs lower c-circUNC13A by up to 80% in a dose-dependent way; c-circUNC13A correlates positively with the linear cryptic exon and negatively with correct UNC13A splicing. Also shown in a human UNC13A BAC mouse with Tardbp knockdown. | The target-engagement biomarker idea is theirs. |
| Data availability | Public: E-MTAB-15433 (i3LMN knockdown; already audited in this repository), PRJNA1256902 (SH-SY5Y knockdown + NMD inhibition), NYGC GEO series. | **The recovery time course is RT-qPCR and is not deposited.** No public reads let this project test the history contrast. |

## Interpretation

1. The [history-contrast brief](../../research/plans/2026-12-10-unc13a-history-contrast.md) still
   targets the gap left by Fig. 4C. Fig. 4C shows decay relative to each arm's starting value. It
   does not compare recovered cultures with never-depleted cultures at equal current TDP-43
   function. The brief already says this. The note confirms it with the legend: both panels are
   normalised to their own time 0, n = 3.
2. The authors' own Halo-TDP PROTAC/PROTACi system is the obvious place to run that contrast. It
   would add a never-depleted sister arm and current-function measurements at the 24-hour recovery
   point. That makes this a **collaborator experiment, not public-data work**.
3. Tissue-based routes on c-circUNC13A are closed for this project. Back-splice counting in NYGC
   cord is already published (replication only). Circ/linear discordance in tissue is not
   identifiable as history because the authors attribute it to detectability.
4. Remaining public-data option, low novelty: E-MTAB-15433 is total RNA. Back-splice counts for
   c-circUNC13A could be added to the sixteen-library audit as an assay check, alongside the
   linear-junction counts already reported. This would reproduce the authors' knockdown observation;
   it is not a new finding and is not recommended unless it changes a decision.

## Limitations

- Preprint; claims not independently verified here; no figure source data were inspected.
- Not read end to end; passages were found by keyword. Methods for current TDP-43 measurement during
  recovery may exist in supplementary material that was not inspected.
- The note is not a review of the preprint and adds no analysis.

## Decision for the owner

The only route from this preprint that would add new evidence is the matched-history experiment,
which needs the authors' lab. The Dattilo request thread had no reply when last checked on
10 December 2026. Any reminder or new message needs explicit owner approval; none was sent.
