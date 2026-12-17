# Feasibility gate: a dataset with truth independent of the reads

**17 December 2026. Zero cost; metadata only, no reads downloaded and no outcome seen.**

## Admission criteria (from the novelty report, fixed before this search)

1. Per-library junction counts, or raw reads, retrievable at zero monetary cost.
2. Independent units: replicate cultures or donors, not technical splits of one library.
3. Truth that does not come from the reads being tested.

## What a test of the value question needs

The value question is whether a binomial bound is already calibrated. If it is, the route is "novel but trivial" and stops. The decisive quantity is **overdispersion**: whether the cryptic fraction varies between replicate libraries of one condition more than binomial sampling allows. In silico thinning of one library's counts is binomial by construction, so it **cannot** answer this. It is excluded as a truth source. (The novelty report listed it as a candidate; it is withdrawn here for that reason.)

## Candidates

| Source | 1. Counts | 2. Units | 3. Truth independent of reads | Verdict |
|---|---|---|---|---|
| **PRJNA1256902**, Brown doxycycline titration ([ENA run list](prjna1256902_ena_runs.tsv), sha256 `7e909431…310e5`) | Raw paired FASTQ on ENA. SH-SY5Y: 6 doses (0–75 ng/ml) × 3 = 18 libraries, 90.2 GB. SK-N-BE(2): 8 doses (0–1000 ng/ml) × 3 = 24 libraries, 258.7 GB. The GEO subseries (GSE296711/GSE296712) hold only top dose vs control, 6 samples each; their supplements are listed as CSV, unread (host not allowed). | 3 replicates per dose. Whether these are independent cultures or splits of one culture is **not verified**. | Doxycycline dose (design), plus TARDBP RT-qPCR (in Brown Fig. 3A, figure only). For each library, the other two replicates at the same dose give a leave-one-out estimate from different reads. | **Passes conditionally**: replicate independence and supplement content must be verified. |
| E-MTAB-15433 (counts already in this repository) | Yes: STMN2 cryptic/canonical per library. | 16 **technical** libraries; independent units not established (8 December audit). | Design only (CRISPRi vs control). | **Fails criterion 2.** Usable only as a method pilot. Technical replicates give the *minimum* overdispersion, so a binomial-consistent result there would not settle the question. |
| GSE77072 (sequins, synthetic spike-ins) | 10 samples. | Not assessed. | Known spike-in ratios. | **Off target**: artificial chromosome, no TDP-43 event. It could calibrate junction counting in general, but that is MRSD-deep territory. |
| In silico thinning of deep libraries | — | — | Truth is the same reads. | **Excluded** (see above). |
| NYGC / Genentech postmortem | Counts exist. | Donors. | No external truth per sample. | Fails criterion 3. |

## Verdict

**The gate passes conditionally, on PRJNA1256902 SH-SY5Y** (STMN2 is expressed there; its cryptic exon was first described in this line). Two checks come before any pre-registration of outcomes:

1. **GEO supplements of GSE296711/GSE296712.** If they contain per-sample junction counts, no reads are needed. Reading them needs `ftp.ncbi.nlm.nih.gov` allowed in this environment, which it currently is not.
2. **Replicate independence** for the three replicates per dose, from GEO sample characteristics or the paper's methods.

If both supplements lack counts, the fallback is to stream the 18 SH-SY5Y FASTQ pairs (90 GB) from ENA, already allowed, and count exact STMN2 junction-spanning sequences. That costs nothing in money but takes hours of container time, and needs its own pre-registration first.

## Value test to pre-register next (draft, not yet frozen)

For each dose with STMN2 cryptic reads, compare the between-replicate variance of the cryptic fraction with its binomial expectation (dispersion ratio; beta-binomial fit). Draft decision rule: if the dispersion ratio is ≤ 1.5 at every dose, the binomial bound is treated as calibrated and the route stops as "novel but trivial". Otherwise, the abstention rule needs an overdispersion correction, and the route continues. The threshold of 1.5 is a proposal to be fixed before any count is seen.
