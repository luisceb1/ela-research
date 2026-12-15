# Three-library pilot, first successful run: STMN2 recovery gate passes on real spinal-cord reads — 15 December 2026

## Question

Does the private three-library pilot (`.github/workflows/private-three.yml`, profile `three-sra`)
run end to end on a paid host and recover the STMN2 cryptic splice junction — the TDP-43 nuclear-
loss signature — in a known-positive postmortem library while showing none in a known-negative one,
before anything is read from the candidate library?

## Run and cost

- Run [49572433497](https://github.com/luisceb1/ela-research/actions/runs/49572433497), dispatched
  from `main` with `confirm = RUN-THREE`, fresh X25519 recipient key (`launch-6`). About 64 minutes
  (15:11:00–16:14:33 UTC; server lifetime shorter).
- **First completed run.** The SRA-route plus chunked-download changes resolved the transport
  failures that ended the previous three attempts (ENA rc=18, FTP `--max-filesize` rc=63, mate-2
  MD5 mismatch).
- Public-safe status passed every stage: `canary` (`CANARY sra range 1048576`) → `prefetch` →
  `index` → `align 1/3` → `2/3` → `3/3`; worker log ends `ALL DONE!`.
- Estimated cost EUR 0.59 (the code's EUR 0.56/h gross cap × ~64 min; IPv4/traffic excluded;
  estimate, not an invoice). Remaining envelope EUR 2.68 of 5.00 ([ledger](../../research/SPEND_LEDGER.md),
  PR [#169](https://github.com/luisceb1/ela-research/pull/169)).
- **Cleanup verified.** Controller cleanup and the verify-cleanup job succeeded; the agent then
  confirmed through the Hetzner API that zero servers, primary IPs and SSH keys remain.

## Method

The three libraries are from the NYGC ALS/FTD cohort (GEO GSE153960 / SRA SRP270799 / PRJNA644618;
Prudencio et al. 2020, "Truncated stathmin-2 is a marker of TDP-43 pathology in frontotemporal
dementia"), all **postmortem lumbar spinal cord**:

| role | run | sample | group |
|---|---|---|---|
| positive control | SRR12165711 | CGND-HRA-00027 | ALS Spectrum MND |
| negative control | SRR12165782 | CGND-HRA-00035 | Non-Neurological Control |
| candidate | SRR12167460 | CGND-HRA-00426 | ALS Spectrum MND |

The worker aligned each with STAR (shared binary, reference and junction flags) and returned only a
sealed archive of `Log.final.out`, `SJ.out.tab.gz` and `summary.json` per library. The agent
decrypted it with the run's private key, read the two controls first, and counted STAR uniquely-
mapping reads at the frozen STMN2 junctions (hg38, `+` strand, STAR intron coordinates): the
**cryptic** junction `chr8:79611215-79616821` (exon-1 donor to the cryptic exon;
`exact_junction_in_gencode_v47 = False` in `reports/isoforms/junctions.tsv`) and the **canonical**
exon-1→exon-2 junction `chr8:79611215-79636801`. Counts: [`gate_counts.tsv`](gate_counts.tsv).

## Evidence

STAR uniquely-mapped rates were 91.85% / 89.46% / 91.77% — all libraries aligned well.

| run | role | STMN2 cryptic (uniq) | STMN2 canonical (uniq) |
|---|---|---|---|
| SRR12165711 | positive control | **79** | 332 |
| SRR12165782 | negative control | **0** | 306 |
| SRR12167460 | candidate | **0** | 191 |

In the positive control the cryptic junction is a confident call: canonical **GT/AG motif**, **novel**
(not annotated), **79 uniquely-mapping reads, 0 multimapping**, maximum spliced overhang 61 bp. Its
fraction of exon-1 donor usage is 79 / (79 + 332) ≈ 19%. The negative control has zero cryptic
reads with strong canonical splicing (306), and the candidate has zero cryptic reads with 191
canonical.

## Interpretation

**The recovery gate passes on real human reads.** A sample with established TDP-43 pathology
recovers the STMN2 cryptic junction at a confident, canonical-motif, uniquely-mapped level, and a
non-neurological control shows none. The end-to-end pipeline — SRA fetch, chunked download, STAR
alignment, junction counting, sealed delivery, host cleanup — therefore reproduces the expected
TDP-43-loss signature and does not manufacture it in a control.

The candidate (a second ALS-spectrum lumbar cord) shows **no** STMN2 cryptic junction despite good
STMN2 expression (191 canonical reads). Within the authorised pilot boundary this is reported as a
measurement, not a conclusion: STMN2 cryptic splicing tracks regional and cell-type-specific TDP-43
nuclear loss, which is not uniform across ALS cases or tissue blocks, so a cryptic-negative bulk
lumbar-cord ALS sample is consistent with the known heterogeneity of TDP-43 pathology. This single
library does not establish the candidate's TDP-43 pathology status.

## Limitations

- One library per arm. This is a technical recovery replay, not a cohort; no replicate structure is
  implied or simulated.
- Bulk postmortem spinal cord dilutes any focal TDP-43 pathology; a cryptic-negative result does not
  mean the donor lacked TDP-43 pathology elsewhere.
- Counts are STAR uniquely-mapping reads at two frozen junctions; no PSI model, coverage
  normalisation or statistical test was applied, and none is warranted at n=1.
- Cost is an estimate from elapsed time and the code's rate cap, not a provider invoice; the owner
  must confirm the Hetzner console.
- Raw reads and the decrypted archive are not committed; only the derived junction counts are.

## Next experiment

The authorised pilot boundary is this recovery gate. Anything beyond it — adding libraries, a
cohort-level ALS-versus-control contrast, or UNC13A cryptic-junction counting — is a new scope and a
new spend decision that needs explicit owner approval. If approved, the natural next step is to add
the frozen UNC13A cryptic junction to the same per-run counting and to select cord samples with
orthogonal TDP-43-pathology annotation so a cryptic-negative candidate can be interpreted.
