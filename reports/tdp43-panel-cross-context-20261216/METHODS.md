# Methods and audit trail

The 16 December analyses used processed public junction counts and source supplements. The reports are descriptive/exploratory; no software test proves biological independence or validates a clinical claim. Original local plans preceded the corresponding matrix queries according to preserved session records, not a public git timestamp. The SYT7 label diagnostic was added after the initial GTEx query. The original source reports and full outputs remain private; this public consolidation uses aggregate-only outputs.

## Replay of exact matrix extraction

Use Python 3 and a C compiler with zlib headers. For each human study create a separate working directory; download its three catalogue/matrix files from sources.tsv, verify their hashes, copy targets.json, map_rows.py and scan_mm.c, then run:

```sh
python map_rows.py
gcc -O3 scan_mm.c -o scan_mm -lz
./scan_mm study.MM.gz selected.tsv $(python -c 'import json;print(*[r["matrix_row_1based"] for r in json.load(open("row_map.json"))["targets"] if r["matrix_row_1based"] is not None])')
```

The scanner refuses to overwrite output. Missing catalogue rows stay null in the row map; local matrices may contain no reads for those targets, which is not biological absence. Compare against row_maps.json using coordinates, not ordering or SYT7 role strings: the original NYGC map retains historical names (its SYT7 normal = original cryptic_assay, and cryptic = original canonical). The corrected contract applies to Roche/HeLa. No raw read MAPQ or anchor-level QC.

Roche: also download metadata.gz, ena.tsv, processed.gz and GEO family SOFT (decompress as geo.soft; the manifest records the **decompressed** SOFT hash). Run roche_verify_counts.py and roche_analyze.py in the matrix directory (SciPy needed for QC). HeLa: work in a subdirectory hela/ with matrix, metadata and fpkm.gz, and place hela_runinfo.csv/hela.soft.gz in its parent; run hela_analyze.py there. Both scripts produce local per-culture counts and original sample-level intermediate JSON that are not committed. For aggregate outputs remove n, c, eligible_ratios and ratio_range arrays from each junction record, adding normal_sum and cryptic_sum; remove expression values from the HeLa output. The Roche supplementary means and correlations are retained.

Mouse: obtain luan2.xlsx and luan_runinfo.csv, run mouse_analyze.py (openpyxl); remove SRA_samples from metadata to produce the retained gene/bin-level table. This is extraction of official processed results, not differential model replay.

NYGC: for the original group analysis use the NYGC row map and original labels, map exact catalogue rows to matrix columns, then place the selected matrix output as selected_columns.tsv. The original group code is preserved as nygc_analyze_direct.py; reuse only with lawfully available exact study metadata in ../nygc_inputs as specified by the script (original matrix header and ST1/ST4 workbook are not redistributed). Do not execute it against personal data without appropriate authorization. Public aggregate omits demographic/clinical covariate summaries (age, RIN and PMI); no person IDs or individual rows. The primary cervical RAP1GAP unit/threshold and STMN2 positive reference, sensitivity and panel gate are documented in REPORT.md. Group p-values are exploratory. Full independent donor-linking reproduction cannot be claimed from this repository alone.

GTEx: use the original frozen panel and separately frozen SYT7 diagnostic panel, with their SHA-256 files; run query_gtex.py with the desired panel filename and output filename. The initial panel's SYT7 labels are intentionally historical, superseded by the diagnostic. Response hashes may change if upstream changes. No sample identifiers are retained.

The public scripts are preserved as executed (renamed for clarity, no logic edits); they may generate local sample-level intermediates. Do not commit generated intermediate files. The exact coordinate map and aggregate report were checked against existing local outputs; source data were not downloaded again at closure.
