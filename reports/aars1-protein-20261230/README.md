# Replay the public protein comparison

Executed 30 December 2026 with Python 3.12.16 and the versions in [requirements.txt](requirements.txt). No stochastic steps. Use a fresh virtual environment. The workbook is about 45 MiB. No account or workspace files are needed for the primary comparison.

```sh
python -m pip install -r requirements.txt
curl -fL https://pmc-oa-opendata.s3.amazonaws.com/PMC12157639.2/media-1.xlsx -o media-1.xlsx
python -m unittest -v test_compare
python compare.py media-1.xlsx replay
diff -ru results replay
```

[Trautwig et al., bioRxiv v2](https://doi.org/10.1101/2025.05.30.656396), [PMC12157639.2](https://pmc.ncbi.nlm.nih.gov/articles/PMC12157639.2/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The script checks the SHA-256 in [PLAN.md](PLAN.md) before reading the workbook. Derived tables use sheets 6, 10 and 11. No source workbook is redistributed. Columns KD01–04 and CTL01–04, with .AVG for 5 min, are biological means or sample values from the same neuronal model. No patient-level data are used.

For each ordinary row use d = mean(KD) − mean(CTL) on the provided log2 scale and 100 × (2^d − 1) for the relative percentage. The omission columns show the extrema after dropping one observation per arm. Group separation requires strict inequality across all four values per group. No rank or separation is an identification. BH uses every finite workbook row in that gradient including labelled entries. Column min denotes gradient length in minutes. Reference counts exclude P49588 and use unique non-empty full keys. Numbered cryptic labels are kept grouped.

## Optional S1 check

Use the S1C and S1D results from [Seddighi et al.](https://doi.org/10.1126/scitranslmed.adg7162) exported to CSV, without introductory lines, with column names as in the tables. Run `Rscript s1_table_audit.R S1C.csv S1D.csv`. The public workbook was unavailable for a fresh byte-level check. No S1 input digest is claimed. This adaptation of the aggregate procedure stops on a schema or count mismatch. It checks the reference values and prints all 12 windows. No proprietary inputs or patient records are distributed. The primary Python analysis is independent of this optional step.

AARS and WARS denote AARS1 and WARS1. Require one normalized symbol per table, finite effects and positive baseMean and peptide count. Ambiguous symbols are dropped. Use the TDP-43 / Control numerator and denominator. Peptide count is a coverage proxy. The original window uses factor 2 and RNA tolerance 0.25. Infinite tolerance drops the RNA-change filter. Comparison counts always exclude AARS1.
