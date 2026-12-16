# SRSF3 is unchanged by TDP-43 knockdown in human i3 motor neurons — gene-level follow-up, 16 December 2026

**Pre-registered, executed, negative — and it corroborates the earlier negative in a far better cell
type.** Public processed data only: 16 Salmon gene-level files, no reads, no alignment, no server,
no spend, no outreach, no personal data. Predictions fixed and committed **before the data were
downloaded**: [addendum to the pre-registration](../../research/plans/2026-12-16-srsf3-autoregulation-tdp43.md#addendum-e-mtab-15433-follow-up--written-before-the-data-were-downloaded-16-december-2026).
Scripts, input hashes and provenance: `research/plans/srsf3-autoregulation/emtab15433/`.

This follows the [ENCODE cell-line test](../srsf3-autoregulation-20261216/REPORT.md), whose main
limitation was that HepG2 and K562 are not neurons.

## Feasibility, established before any analysis

- **E-MTAB-15433 is not in the srav3h compilation**: that snapshot holds 49,255 ERR runs but none
  above `ERR999705`, while this study's runs are `ERR15368327`–`ERR15368342`. The frozen
  junction-level poison-exon reporter **cannot** be applied.
- **The deposit contains only gene-level Salmon quantification** (16 × `*_quant.genes.sf`) plus
  IDF/SDRF — no junction files, no BAMs, no transcript-level `quant.sf`.
- Recomputing junctions from the 32 FASTQs (131,971,821,470 compressed bytes) would need a paid
  host and is **not authorised**.

So the test actually run is **weaker and different** from the pre-registered one: total SRSF3
abundance, not poison-exon inclusion. This was written down before downloading, not afterwards.

## Evidence

Design per the deposited SDRF: all 16 libraries WTC-11, wild-type genotype, 7 days in vitro;
8 `control` and 8 `TDP-43 KD with CRISPRi`, in **human i3 lower motor neurons**. Statistics are
exact two-sided permutation tests on the difference of medians, all 12,870 splits enumerated.

**P4, knockdown efficacy: passes decisively.**

| Gene | Control median TPM | Knockdown median TPM | Ratio | Exact p |
|---|---|---|---|---|
| TARDBP | 105.68 | 9.84 | **0.093x** | 0.0031 |
| STMN2 | 1389.10 | 76.77 | **0.055x** | 0.0031 |

Every knockdown library falls below every control library for both genes. TARDBP is reduced about
eleven-fold and STMN2 about eighteen-fold, the latter being the expected consequence of the cryptic
exon truncating the transcript. These are real TDP-43-loss libraries.

**P5, main test: no difference in SRSF3.**

| | A1 | A2 | A3 | A4 | B1 | B2 | B3 | B4 |
|---|---|---|---|---|---|---|---|---|
| **Control SRSF3 TPM** | 112.8 | 112.3 | 120.2 | 112.9 | 116.6 | 113.8 | 107.7 | 109.3 |

| | C1 | C2 | C3 | C4 | D1 | D2 | D3 | D4 |
|---|---|---|---|---|---|---|---|---|
| **Knockdown SRSF3 TPM** | 99.2 | 102.5 | 109.2 | 97.5 | 116.5 | 126.9 | 116.6 | 125.0 |

Median 112.885 versus 112.843 — a **ratio of 1.000**, exact **p = 0.98**. The arms overlap
completely. In the same libraries where TDP-43 falls elevenfold and STMN2 eighteenfold, SRSF3
abundance does not move at all.

**P6, specificity, and why the apparent SR-family movements are not real.** Several SR genes showed
nominal differences: SRSF1 1.158x (p = 0.0031), SRSF11 1.228x (p = 0.026), SRSF7 1.133x (p = 0.023).
**These do not survive inspection.** Splitting each arm by the letter groups in the sample names
shows the knockdown arm separating into C and D:

| Gene | Control A | Control B | Knockdown C | Knockdown D | D/C |
|---|---|---|---|---|---|
| TARDBP | 106.5 | 106.8 | 9.9 | 11.2 | 1.12 |
| STMN2 | 1338.9 | 1406.6 | 74.4 | 78.3 | 1.05 |
| SRSF3 | 114.6 | 111.9 | 102.1 | 121.3 | **1.19** |
| SRSF1 | 84.9 | 86.6 | 92.4 | 110.4 | **1.19** |
| SRSF11 | 125.1 | 121.6 | 120.4 | 177.5 | **1.47** |

The genuine knockdown effects (TARDBP, STMN2) are consistent across C and D. The SR-family
"differences" are driven by a C-versus-D split — unmodelled structure in the knockdown arm, not a
TDP-43 effect. The same structure inflates the spread of SRSF3 in the knockdown arm while leaving
its median untouched. By failure criterion, these are reported as a family-level or batch-level
pattern, **not** as SRSF3 or SR-protein findings.

## Interpretation

**The pre-registered negative is corroborated in human motor neurons.** The earlier test could be
dismissed as carcinoma-line biology; this one cannot. In a system where TDP-43 loss of function is
unambiguous — an elevenfold TARDBP reduction and the signature STMN2 collapse — total SRSF3
abundance is identical between arms, with a ratio of 1.000.

Combined with the ENCODE result, the answer to the question is **no**: TDP-43 loss does not
detectably alter SRSF3, by a validated junction-level autoregulation reporter in two cell lines or
by total abundance in human motor neurons. The feedback-loop hypothesis is not supported. The
asymmetry reported by Sinha et al. 2025 stands: SRSF3 loss affects cryptic exons, the reverse is not
seen.

**What this does not establish.** Gene-level abundance is not the autoregulation reporter. Poison-exon
inclusion could in principle shift with total abundance held constant — NMD would usually move the
total, but "usually" is not a measurement. The junction-level test in neurons remains undone, and
these data cannot do it.

## Limitations

- **The number of independent biological units is not established.** This repository's own
  [earlier audit](../emtab15433-metadata-intake-20261126/FINAL_REPORT.md) of the same study records
  "independent biological unit count and pairing not established" and warns against treating
  technical libraries as biological replicates. The SDRF confirms it: beyond the A/B and C/D letters
  it records no replicate, batch or pairing structure. **The exact p-values here assume the 16
  libraries are exchangeable units, which is not established, so they overstate confidence.** This
  matters little for the SRSF3 null, whose point estimate is a ratio of 1.000 and does not depend on
  the assumption, and it matters a great deal for the nominal SR-family positives, which are
  therefore not interpreted.
- **Gene-level, not junction-level**, as set out above.
- **One study, one cell line, one timepoint** (WTC-11, 7 days in vitro), CRISPRi knockdown — not
  TDP-43 pathology: no nuclear clearance, no aggregation, no patient tissue.
- **Not independent biological replication** of anything; it is a new readout computed from an
  already-deposited quantification.
- The 16 `.sf` files are not committed (~37 MB); their SHA-256 hashes are, in
  `input_sha256.json`, so the download can be checked.
- `ftp.ebi.ac.uk`, to which the BioStudies download redirects, was added to this environment's
  network allowlist with the owner's approval to make the download possible.

## Next experiment

The question is now answered twice, in two systems, by two readouts, both negative, and it is
closed. The only remaining version — poison-exon PSI in TDP-43-depleted human neurons — needs
junction-level data this deposit does not contain, and is **not authorised** here: it would require
realignment on a paid host, or a deposited junction-level dataset that does not currently exist for
this study.

No spend, launch, outreach, publication or clinical interpretation is proposed or authorised. No
existing count or gate in this repository is changed.
