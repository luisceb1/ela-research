# Pre-tests for the definition audit — both executed, route redirected — 16 December 2026

**Zero cost: one public repository clone and one coordinate comparison. No reads, no server, no
spend, no outreach.** These are the two pre-tests the [novelty check](REPORT.md) required before any
pre-registration. Both are now done, and together they **answer the audit's question without the
audit**.

## Pre-test 1 — does a harmonised coordinate reference already exist?

`frattalab/junction_explorer` (public, cloned read-only at commit `82c385c`) is **not** a harmonised
definition reference: it is an R/Shiny app for plotting splice junctions, whose README directs users
to download NYGC and RiMOD parquet data from Zenodo record 15977268. No event coordinates are
hardcoded in `app.R`.

**But it ships something more directly relevant:** `data/possible_junctions.csv`, **18,113 rows**
(SHA-256 `ea5133910d3c0591…`), with per-junction `gene_name`, `junction_coords`, `strand`, the
tissue/cohort `group`, **AUC, false-positive and true-positive rates**, per-dataset detection
fractions, a `datasets_detected` column naming the studies each junction was seen in
(Brown-i3Cortical, Humphrey-i3Cortical, Klim-MotorNeuron, Melamed-SHSY5Y, Seddighi-i3Cortical,
Vargas-i3LMN, UPF1-i3Cortical, CHX-SHSY5Y, SMG1i-SHSY5Y), and NMD-rescue annotations.

So a public, cross-study table of exact cryptic-junction coordinates **with biomarker performance
attached** already exists. It is uniform reprocessing by one group, not a comparison of what each
paper published, so the audit's literal question stays unoccupied — but the practical need the audit
was meant to serve is largely already met.

## Pre-test 2 — do the coordinates agree?

Comparison script: [`compare_coords.py`](compare_coords.py); output:
[`coordinate_comparison.json`](coordinate_comparison.json); source table committed as
[`brown_possible_junctions.csv`](brown_possible_junctions.csv).

| Event | This project (STAR intron, 1-based) | Brown et al. 2025 | Difference |
|---|---|---|---|
| STMN2 cryptic | `chr8:79611215-79616821` | `chr8:79611214-79616822` (AUC 0.975 RiMOD) | start −1, end +1 |
| UNC13A cryptic, downstream edge | `chr19:17642542-17642844` | `chr19:17642541-17642845` (AUC 0.825 RiMOD) | start −1, end +1 |
| UNC13A cryptic, upstream edge | `chr19:17641557-17642413` | `chr19:17641556-17642414` (AUC 0.900 RiMOD) | start −1, end +1 |

**The coordinates are not literally identical, and they are not in disagreement.** Every difference
is exactly −1 at the start and +1 at the end: Brown reports the **flanking exon bases**, this project
holds the **intron bases**. They denote the same biological junction under two conventions. The
canonical junctions and the UNC13A cryptic *exon* in our contract have no counterpart in that file
and were excluded from the comparison; the naive nearest-match figures for them in
`coordinate_comparison.json` are artefacts of the matching and are not interpretable as offsets.

**The reuse hazard, stated carefully.** `possible_junctions.csv` documents **no coordinate
convention** — not in the README, not in `app.R`, and there is no convention column. A reuser who
copies a coordinate from that table into a STAR or Snaptron query gets **zero reads**, which looks
like a biological negative rather than a convention mismatch. This project knows that failure mode
first-hand: a one-base UNC13A error, exonic versus STAR-intron, was made here and caught only
against real run output.

The file also contains, for three UNC13A junctions, both the outer form and its exact −1/+1 inner
twin, with the inner twin always marked **"Never observed"** (`chr19:17641557-17642413`,
`chr19:17621871-17623117`, `chr19:17642592-17642844`). **This is not presented as an error.** The
file is named `possible_junctions` and plainly enumerates candidate junctions, so an implausible
candidate one base inside a real junction being never observed is the expected, correct outcome —
and no such twin exists for STMN2, which argues against a systematic convention mix-up. The honest
point is narrower: an undocumented convention plus enumerated near-identical candidates makes
picking the wrong row easy, and the penalty for picking it is a silent zero.

## Interpretation — the audit as framed is answered, and it is not a finding

The pre-registered question was whether published TDP-43 cryptic-event definitions are **correct and
mutually consistent**. On the best-documented events, against the most important source, the answer
is: **correct, and consistent up to a documented-by-us, undocumented-by-them coordinate convention.**
There is no scientific disagreement to expose, no numbers to correct, and no study to contradict.

**So the audit should not be pre-registered.** Had it been, it would have spent weeks to reach this
same negative. The two pre-tests cost one session and one clone.

What survives is smaller than an audit and more useful than a paper: a **convention-conversion and
validation step** — take a published coordinate table, convert between flanking-exon and intron
conventions, and verify each junction against a live index before any count is taken, so that a
silent zero is distinguished from a real absence. That is a tooling and reproducibility
contribution, and it is exactly the step this project already performs internally and has already
had to use once.

## Limitations

- **One source, two genes.** Only Brown et al. 2025 was compared, on STMN2 and UNC13A. Koide 2026's
  RT-qPCR primer design was **not** compared: it is an assay, not a coordinate table, and extracting
  its primer positions needs the full text, which was not read.
- No claim is made that Brown et al.'s coordinates or results are wrong. They are internally
  consistent; the hazard is on reuse.
- The 110 MB of parquet data in the cloned repository was not read, nor was Zenodo record 15977268
  (zenodo.org is not in this environment's allowlist and was not requested).
- `possible_junctions.csv` is a snapshot of a public repository at one commit, committed here for
  reproducibility of this comparison only.
- Whether other studies use yet other conventions is untested, and this check does not establish it.

## Next decision

The definition-audit route is **closed as a research question**. The residual engineering step
(convention conversion plus live-index verification) belongs with the instrument-publication work,
not with research, and needs no pre-registration. No spend, launch, outreach or publication is
proposed. Nothing here changes an existing count or gate.
