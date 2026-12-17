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

## Addendum, same day: supplements checked, and the draft value test withdrawn before any count was seen

**Supplements.** With `ftp.ncbi.nlm.nih.gov` allowed (owner approved the environment change), GSE296712 holds a single gene-level count table: `GSE296712_cryptic-apa-samples.gene_counts.shsy5y_curve.csv.gz`, sha256 `71c78ca8…d4f61a`, 61,126 genes × 6 samples (dose 0 and 75 only). It has **no junction counts** and does not cover the intermediate doses. GSE296711 likewise holds a gene-count table only (file listed, not downloaded). So junction counts would need the FASTQ.

**Replicate independence.** GEO sample records (GSM8975186–91) and Brown's methods describe a clonal line and give no culture, batch or pairing structure for the three replicates per dose. **Not verified.**

**Why the draft value test is withdrawn.** Between-replicate dispersion cannot decide whether a *per-sample* bound is calibrated, for two reasons found on reflection, before any data:

1. At STMN2 depths (hundreds to thousands of junction reads), the binomial variance is tiny. Any real culture-to-culture biological variation therefore yields a dispersion ratio far above 1.5. "Overdispersed" would be almost guaranteed, and would say nothing about whether one library's bound covers *that library's own* fraction.
2. A per-sample bound concerns sampling molecules from that sample's RNA. Within one library, the main source of non-independence is PCR duplication, and deduplicated fragment counts handle it by standard practice. Degradation, NMD and mapping are **biases** that shift what the fraction means. They do not make sampling wider, and they are already studied (Brown 2025; the 11 December review).

**Consequence for the route (analytical, not empirical).** The per-sample statistical call reduces to a binomial (or Clopper–Pearson) bound on deduplicated junction fragments, which is textbook. This meets the pre-specified **"novel but trivial"** condition in substance. It does not meet it by the planned empirical test, because no admissible test of it was found. What remains is an *application*, not a method: re-scoring published tissue TPR/FPR (e.g. Brown's) with uninformative zeros set aside. That needs per-sample counts plus competing-junction counts, which the private Genentech table has and public deposits generally do not.

**Recommendation:** close the statistical-method route as novel but trivial. Keep the application, re-scoring published sensitivity with abstention, as a candidate, subject to the admission rules, if a decision depends on it. No FASTQ download is proposed.
