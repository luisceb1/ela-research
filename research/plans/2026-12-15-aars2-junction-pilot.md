# Real-read check of AARS1 junction support (PRJNA644618): pre-registration draft

**15 December 2026 · Draft. Exploratory; one candidate library cannot generalise.** No server provisioned, no spend authorised, no reads downloaded. Supersedes nothing; it is a candidate reason to reopen the paused A1/C1 pilot only if the decision test below is accepted.

## Question
Do independent alignments of public reads from SRR12167460 (ALS, `STMN2_1` VF = 0) support both AARS1 junctions, and does the procedure recover the signal in SRR12165711 (ALS, positive control) and give none in SRR12165782 (control, negative control)? Roles were taken from the private table and the GEO/ENA labels; no per-sample counts are reproduced here. GEO groups were confirmed on 15 December 2026 (see Data).

## Decision test (why spend anything)
STATE says the real-read pilot is paused absent a decision-changing question. This is one: whether the 15 single-junction low-VF ALS signals can be treated as real (**read level evidence needed**) or discarded. Only continue if the owner accepts that one library is informative for method recovery and not for prevalence.

## Data
PRJNA644618, paired-end HiSeq 2500, post mortem (not i3N). SRR12167460 (GSM4659374, 35.4 M reads, 6.55 GB), SRR12165711 (GSM4659163, 49.7 M, 9.42 GB), SRR12165782 (GSM4659234, 48.2 M, 9.30 GB); 25.3 GB; ENA lists the MD5s, which have **not** yet been checked against a download (nothing has been downloaded). Order: positive, negative, candidate.

**GEO confirmation (15 December 2026, public GEO records).** All three are Spinal Cord Lumbar, project Target ALS PM core, series GSE137810 and GSE153960, library preparation "Manual KAPA Total", each from a different subject:

| Run | GSM | GEO group |
|---|---|---|
| SRR12167460 | GSM4659374 | ALS Spectrum MND |
| SRR12165711 | GSM4659163 | ALS Spectrum MND |
| SRR12165782 | GSM4659234 | Non-Neurological Control |

This confirms ALS/control membership and shared preparation only. The positive/negative control roles still rest on the private junction table; they are not a GEO label. Three libraries from three donors cannot estimate prevalence.

## Method
Same STAR/junction counting as the paired-region plan (inclusive coordinates; unique reads, `SJ.out.tab`); also count with concordant, uniquely mapped pairs and ≥1 base each side to match the authors' filter. Do not edit thresholds after viewing candidate counts.

## Prediction and failure criteria (fixed before data)
- Recovery gate (before opening the candidate): positive library ≥1 read at each of S0, AL, AR with STMN2 SB ≥30 and AB ≥100; negative library 0 at S0, AL and AR. Otherwise stop; the procedure is not valid.
- Candidate supported: ≥2 reads at each of AL and AR in the reproduced counts. Not supported: ≤1 at either, or the counts differ from the table by more than the filter difference can explain (document which).
- Support is detection only: no rescue, mechanism, prevalence or clinical claim.

## Alternatives
Alignment differences (STAR vs SGSeq's aligner), mismapping or paralogous sequence, RNA degradation, chance at count 2.

## Execution profile
`Profile.THREE` in `infrastructure/private-four` (inert draft workflow, manifest pinned by SHA-256, tests on synthetic data). Launch steps are in its README. The sealed output must be opened positive and negative first.

## Cost and approval gate
Cost reference EUR 0.4423/h for a CCX43 (not verified here); GPT estimated EUR 1.77–3.54 for 4–8 h with an 8 h/EUR 5 cap, IPv4 and retries extra. **Nothing here authorises spend or provisioning; owner approval is required.** The private package from the prior chat is not in the repository and was not audited.
