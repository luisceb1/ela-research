# Frozen cryptic/canonical junctions for the pilot expansion (hg38) — 15 December 2026

These are the target junctions the expansion counts in every library, in STAR `SJ.out.tab`
intron coordinates (1-based; start = first intron base, end = last intron base). Machine-readable:
[`junctions.json`](junctions.json). Counter: [`count_cryptic.py`](count_cryptic.py), tested offline
by [`test_count_cryptic.py`](test_count_cryptic.py).

## STMN2 (chr8, `+`)
- **cryptic** `chr8:79611215-79616821` — exon-1 donor to the cryptic exon (truncated STMN2).
  Source: `reports/isoforms/junctions.tsv` BambuTx9249 / `reports/event-reference/event_matches.tsv`,
  DOI 10.1186/s13024-025-00820-5.
- **canonical** `chr8:79611215-79636801` — exon-1 to exon-2 (full length). GENCODE v47.

## UNC13A (chr19, `-`)
- cryptic exon (hg38, exonic) `chr19:17642414-17642541` (128 bp) — UCSC liftOver of the published
  hg19 region `chr19:17753223-17753350` (Almeida/Quadros 2024; Koike 2023, DOI
  10.1007/s00401-023-02655-0), via `pyliftover` with the `hg19ToHg38.over.chain` file.
- **cryptic_up** `chr19:17641557-17642413`, **cryptic_down** `chr19:17642542-17642844` — the two
  junctions that flank the cryptic exon (inclusion needs both).
- **canonical** `chr19:17641557-17642844` — annotated intron that skips the cryptic exon. GENCODE v47.

## Validation against real STAR output (run 49572433497)
The counter was run on the three decrypted libraries (copy deleted afterwards):

| library | group | STMN2 cryptic | STMN2 canon | UNC13A cryptic | UNC13A canon |
|---|---|---|---|---|---|
| SRR12165711 | ALS (positive) | 79 | 332 | 0 | 13 |
| SRR12165782 | control (negative) | 0 | 306 | 0 | 23 |
| SRR12167460 | ALS (candidate) | 0 | 191 | 0 | 9 |

STMN2 reproduces the manually counted recovery gate exactly. The UNC13A **canonical** junction is
present in all three (gene expressed), confirming the coordinates; the UNC13A **cryptic** junction
is absent in all three, including the STMN2-cryptic-positive library. This is consistent with UNC13A
cryptic inclusion being a rarer, lower-abundance event than STMN2, and with the low UNC13A junction
depth here (9-23 canonical reads). It sets a concrete design constraint for the expansion:
**STMN2 is the sensitive primary marker; a UNC13A readout needs higher depth and cannot be assumed
positive even in a TDP-43-pathology sample.**

A one-base error (exonic boundaries used instead of STAR intron coordinates) was caught and fixed
here by checking the real UNC13A junctions in the run output; the STMN2 coordinates were correct
from the start.
