# Real-read check of AARS1 junction support in a STMN2-cryptic-negative ALS lumbar cord — 16 December 2026

## Question

In SRR12167460 — an ALS-spectrum lumbar spinal cord library whose published `STMN2_1` variant
fraction is 0 and whose `AARS_2` variant fraction is non-zero in the Newton et al. 2026 private
table — do independent alignments of the public reads support **both** AARS1 junctions, or is the
published signal carried by one junction only? Pre-registration:
[`research/plans/2026-12-15-aars2-junction-pilot.md`](../../research/plans/2026-12-15-aars2-junction-pilot.md).

The [aggregate-only record](../aars2-junction-support-20261215/REPORT.md) of 15 December established
that, among the 47 ALS and 44 control `STMN2_1`-zero lumbar profiles, 18/47 ALS and 0/44 controls
have `AARS_2` > 0, but only 3 of those 18 have ≥1 read at both junctions in the authors' own table.
That is a table-level observation with no minimum count; this report asks whether an independent
alignment reproduces co-detection in one selected library.

## Run and cost

- Run [49783689915](https://github.com/luisceb1/ela-research/actions/runs/49783689915), profile
  `three-sra`, dispatched by the owner from `main` with `confirm = RUN-THREE` and recipient key
  `launch-7`. 63 min 27 s (11:15:27–12:18:54 UTC).
- Public-safe status passed every stage: `canary` (`CANARY sra range 1048576`), `prefetch`, `index`,
  `align 1/3`, `2/3`, `3/3`.
- Estimated cost EUR 0.59 (elapsed time × the code's EUR 0.56/h gross cap; not an invoice). Remaining
  envelope EUR 2.09, **below the EUR 2.34 launch rule**
  ([ledger](../../research/SPEND_LEDGER.md)).
- **Cleanup verified twice**: the `verify-cleanup` job succeeded, and the agent then confirmed
  through the Hetzner API that zero servers, primary IPs and SSH keys remain. The owner must still
  check the Hetzner console, which the agent cannot see.
- Why this run existed at all: the sealed package of the equivalent run 49572433497 became
  unreadable because its `launch-6` private key was generated inside an agent session's scratchpad,
  was never printed, and was destroyed when that session was archived and its container reclaimed.
  The relaunch recovered the same measurement. See Limitations.

## Method

Same pinned manifest as the completed run (`three-sra-manifest.txt`, SHA-256
`9b4d388daad7437c46fbc0df5a7ce095674924bc817f6f51dd69e8a1f519fe84`), same STAR binary, hg38
reference and junction flags; the host returned only a sealed archive of `Log.final.out`,
`SJ.out.tab.gz` and `summary.json` per library. The agent decrypted it with the owner's `launch-7`
private key, **read the two controls before the candidate**, and counted STAR uniquely-mapping reads
at frozen junctions with [`count_junctions.py`](count_junctions.py); counts in
[`junction_counts.tsv`](junction_counts.tsv).

Coordinate convention. The authors' table gives exon-inclusive coordinates (AARS1
`chr16:70271972-70272796`, `70272882-70276486`, `70271972-70276486`). STAR `SJ.out.tab` reports the
first and last **intron** base, so each target is start + 1 / end − 1. The whole window
`chr16:70,271,000-70,277,000` was also listed per library, so a coordinate error would show up as
support at a neighbouring junction rather than as a false zero. AARS1 is on the minus strand, and
every AARS1 junction found carries motif code 2 (CT/AC, i.e. GT/AG read on the minus strand), as
expected.

## Evidence

STAR uniquely-mapped rates 91.85% / 89.46% / 91.77%; 49.7 M, 48.2 M and 35.4 M input reads.

### Recovery gate (checked first, before any AARS1 count)

| run | role | STMN2 cryptic | STMN2 canonical |
|---|---|---|---|
| SRR12165711 | positive control (ALS) | **79** | 332 |
| SRR12165782 | negative control (non-neurological) | **0** | 306 |
| SRR12167460 | candidate (ALS) | **0** | 191 |

The gate **passes** and reproduces run 49572433497 exactly: 79 / 0 / 0 cryptic and 332 / 306 / 191
canonical. The candidate remains STMN2-cryptic-negative with good STMN2 coverage.

### AARS1

| run | role | cryptic j1 | cryptic j2 | skip j3 | inclusion* |
|---|---|---|---|---|---|
| SRR12165711 | positive control (ALS) | **11** | **10** | 319 | 3.2% |
| SRR12165782 | negative control (non-neurological) | **0** | **0** | 247 | 0% |
| SRR12167460 | candidate (ALS), STMN2-cryptic 0 | **2** | **1** | 248 | 0.6% |

\* mean(j1, j2) / (mean(j1, j2) + j3), the authors' own `AARS_2` formula.

Both AARS1 junctions are supported by uniquely-mapping reads in the candidate: **2 and 1**. The
negative control has zero at both with 247 reads of skipping support, so the locus is covered and
expressed there. A minor alternative donor 84 bp upstream (`chr16:70271889-70276485`) carries 2 reads
in the positive control and 1 in the candidate, and 0 in the negative control.

### UNC13A (added 16 December 2026, same sealed package)

Counted at the owner's request from the same package, with the frozen definitions in
`research/plans/three-pilot-expansion/junctions.json` (UNC13A cryptic exon lifted from hg19
chr19:17753223-17753350).

| run | role | cryptic up | cryptic down | canonical skip |
|---|---|---|---|---|
| SRR12165711 | positive control (ALS) | 0 | 0 | 13 |
| SRR12165782 | negative control (non-neurological) | 0 | 0 | 23 |
| SRR12167460 | candidate (ALS), STMN2-cryptic 0 | 0 | 0 | 9 |

The counts reproduce run 49572433497 exactly (13 / 23 / 9 canonical). Listing every junction in
`chr19:17,641,000-17,643,500` returns **exactly one junction per library** — the annotated skip — so
there is no cryptic support anywhere in the window and no coordinate near-miss.

**This is insufficient support, not biological absence, and the depth makes it uninformative.** With
0 observed reads the one-sided 95% Poisson upper bound on the expected count is 3.0, so the inclusion
fraction is only bounded above at **18.7%** (positive control), **11.5%** (negative) and **25.0%**
(candidate). Put the other way: if UNC13A behaved in the positive control like STMN2 does there
(79 / (79 + 332) ≈ 19% inclusion), about 3.05 cryptic reads would be expected and the chance of
observing zero is 4.7%. A UNC13A inclusion fraction below roughly 10% is entirely compatible with
these data. Bulk lumbar cord simply does not express UNC13A deeply enough here to test it, which is
why the expansion pre-registration treats UNC13A as a secondary marker.

## Interpretation

**Co-detection is confirmed at read level in this one library, at very low support.** The published
non-zero `AARS_2` value for SRR12167460 is not an artefact of single-junction counting: an
independent alignment finds reads at both junctions, with the expected minus-strand canonical motif,
and none in the non-neurological control.

Two further observations, both descriptive:

- The candidate carries AARS1 cryptic support while being STMN2-cryptic-negative. If that holds in
  more libraries, STMN2 would be an insensitive single marker in bulk lumbar cord. **One library
  cannot establish that**, and the pre-registration fixed prevalence as out of scope.
- The positive control carries both the STMN2 cryptic junction (79 reads) and AARS1 cryptic support
  (11 and 10), consistent with coordinated TDP-43-dependent cryptic splicing, which Ikegami et al.
  2026 report for STMN2 and UNC13A by qPCR (ρ = 0.58) in motor cortex.

## Limitations

- **n = 1 per arm.** No replicate structure, no prevalence estimate, no statistical test; none is
  warranted at this depth.
- **2 and 1 reads.** Co-detection at both junctions does not show that both junctions lie on the
  same molecule, which needs read-pair or long-read evidence. The 20-group descriptive support
  diagnostic used elsewhere in this project is not met.
- This does not establish an AARS1 cryptic exon, TDP-43 dependence, protein consequence or any
  clinical meaning. The event itself is already published by Newton et al. 2026; this is a
  quality-control check of their table, not a discovery.
- The candidate's STMN2-negative status is a property of this tissue block; bulk postmortem cord
  dilutes focal TDP-43 pathology.
- Costs are estimates from elapsed time and the code's rate cap, not provider invoices.
- Raw reads and the decrypted archive are not committed; only derived junction counts are. The
  decrypted copy was deleted from the scratchpad after reading, and the `launch-7` private key is
  spent and must not be reused.

## Next experiment

The pre-registered question is answered and the task is closed. Extending it to the 18 ALS profiles
with non-zero `AARS_2` would be a prevalence question: it needs a new cohort decision and a new
envelope, since EUR 2.09 remains and the launch rule requires EUR 2.34. Before that, note that the
[novelty check](../cryptic-panel-novelty-20261216/REPORT.md) found multi-event cryptic panels in
NYGC spinal cord already published (Brown et al. 2025; Kanagawa et al. 2026), so a cryptic-panel
extension would be replication unless it asks something those papers do not.

**Process finding worth more than this result:** the first run's output was lost because an agent
session generated and held the private key. The current AGENTS.md rule — the owner generates and
keeps every private key — is the correction, and this run is what it cost to recover from the single
breach of it.
