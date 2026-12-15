# Private four-library pilot
One owner-triggered run from main. This provisions one CCX43 for a STAR technical replay. It requires the existing project-specific Hetzner secret and ELA_FOUR_MANIFEST with four lines of ENA metadata (run accession, pair count, semicolon-separated byte sizes and semicolon-separated MD5s). Only paired eight-digit SRR accessions are supported. Keep input files and private keys outside the repository. Supply a fresh X25519 public recipient key at dispatch and retain the private key separately. Only authenticated ciphertext is uploaded. Use package.unseal with the private key to recover the gzip tar archive. Inspect each STAR log and verify all four outputs before interpreting the data. Default splice-junction filtering applies.
The controller requests deletion on completion, failure or four-hour timeout. A second job checks deletion by run label. Neither guarantees a hard billing cap. Check the provider console after any interruption. No retry or scheduled provisioning.

## Reproduction boundary

The four-library baseline is commit `a87cf5eba0172f8c337a4fbd84c8a5eb3f770cee`.
The historical twenty-library extension is `c036f1abc15223ed2cdb75de239b83de39f45002`.
Use the original commits to reproduce their exact implementation. The extension adds
twenty libraries from sixteen donors to the four pilot libraries. Keep paired tissue
samples linked by donor in downstream analyses.

| Entry point | Inputs | Controller timeout |
| --- | --- | --- |
| `launch.py run` | Four ENA pairs from the private manifest | 14,400 s |
| `launch.py expand` | Twenty staged SRA archives, ordered CSV, verified ledger and first conversion receipt | 14,100 s |

| `launch.py paired` | Batch 1 of the paired cervical/lumbar plan: 20 staged SRA archives, 10 donors × 2 regions | 14,100 s |

Only the four-library path is connected to manual provisioning in GitHub Actions.
The expansion remains a separate explicit CLI mode. Staging requires a fresh workspace,
the original private manifest and an X25519 public recipient. The download stage verifies
cohort membership and archive digests. The conversion stage records the first accession,
MD5, pair count and base count. Older conversion receipts lack these fields and must be
regenerated. The controller checks all staged archives again before provisioning.
Use the same private workspace for each stage and never commit generated data.
The worker uses the same STAR binary, reference and junction flags for both profiles.
Encrypted checkpoints are local until an uploader collects them. The original owner
workflow uploads only the final sealed archive.

### Offline verification

Run `python -m unittest discover -s tests -p test_private_pilot.py` from the repository root.
This exercises synthetic data and mocked provisioning, transfers and alignment dependencies.
It does not establish equivalence on real reads or verify live provider cleanup.

### Paired batch (profile `paired`, not launched)

`profiles.Profile.PAIRED` reuses the staged-archive path of the expansion with a stricter contract: a six-field private manifest (`run pairs size md5 id region`) in canonical order (donor, then region), exactly ten donors with one cervical and one lumbar library each, and a SHA-256 pin of the whole manifest (`PAIRED_MANIFEST_SHA256`). The accessions stay private; `python paired.py <inventory.csv> 1` prints the canonical manifest and its hash for the owner to check. Stage with `sra_stage.py download paired`, then `convert paired`, in a fresh private workspace, and run `launch.py paired`. There is deliberately **no GitHub workflow** for this profile: enabling one is a spend decision that needs explicit owner approval. Tests (`test_profiles.py`) use synthetic data and mocked provisioning; they do not show equivalence on real reads or live provider cleanup. Batches 2–4 are not supported (sizes and counts are pinned to batch 1).

### Draft workflow for batch 1 (inert)

`workflow-drafts/private-paired.yml.disabled` runs `launch.py paired-remote`: the controller checks the private manifest against the pinned hash and the Hetzner host downloads and MD5-verifies the 20 SRA archives itself, because 54 GB does not fit on a hosted runner. This skips the local pre-staging check, so a bad archive would fail after provisioning (cost bounded by the four-hour lease). The file is not under `.github/workflows`, so nothing can run it. Before activating it with explicit approval: create the Environment `paired-batch1` (required reviewer, deployment branch `main` only), store `HETZNER_ELA_PILOT_TOKEN` and `ELA_PAIRED_MANIFEST` there, protect `main`, then `git mv` the file into `.github/workflows/private-paired.yml`. Tests simulate the controller and host with mocks only.

### Three-library pilot (profile `three`, workflow enabled, not yet run)

`Profile.THREE` replays three ENA paired libraries from PRJNA644618 in this fixed order: positive control SRR12165711, negative control SRR12165782, candidate SRR12167460. The manifest (`three-manifest.txt`, public ENA metadata fetched on 15 December 2026) is pinned by SHA-256 (`THREE_MANIFEST_SHA256`); a changed accession, order, size, count or MD5 fails before any server exists. FASTQ files up to 6 GB are allowed for this profile only (the four-library cap is 4 GB). It reuses the four-library worker: same STAR binary, reference and junction flags, sealed output only. Preparation in `launch.py three` reads the manifest from the `PRIVATE_MANIFEST` environment variable, which the draft workflow takes from the secret `ELA_THREE_MANIFEST`.

**Spend bound.** The workflow is `.github/workflows/private-three.yml`. It runs only from `main`, only for the repository owner, only on the first attempt, and only if `confirm` is `RUN-THREE`. The controller refuses to create anything if the gross hourly CCX43 price in nbg1 is above EUR 0.56 (`cloud.check_price`), and the lease/worker limit is 4 hours: at most EUR 2.24 plus IPv4, below the EUR 5 ceiling approved for this pilot. This is a code check and a lease, not a provider billing cap; the Hetzner console is the final check. Reference: EUR 0.4423/h net, not verified here.

To launch (owner only):
1. Create the repository secret `ELA_THREE_MANIFEST` with the exact contents of `three-manifest.txt` (the tests check it against the pin). `HETZNER_ELA_PILOT_TOKEN` must already exist and belong to the ELA Research project only.
2. Generate an X25519 key pair; keep the private key offline. The public key (64 hex characters) is entered at dispatch.
3. Actions > "Private three-library pilot" > Run workflow on `main` with `confirm` = `RUN-THREE`.
4. Download the `sealed-three` artifact (kept 7 days) and open it with `package.unseal` and the private key. **Check the positive and negative libraries first** (recovery gate in the plan) before looking at the candidate.
5. Confirm in the Hetzner console that no server, primary IP or SSH key from the run remains. The workflow's cleanup job checks by label but is not a billing cap.

Run 49511117506 (15 December 2026) failed in transport, before any alignment: after the 27-minute index build, all five attempts at the first 4.7 GB mate ended in connection refused or a dropped transfer (one at 84 %), and each attempt restarted from zero. The worker now keeps partial bytes between attempts and resumes with `curl -C -` (restarting only on a wrong size or digest, or a server that cannot resume), and it fetches and verifies the first library before building the index. The same `download` is shared by the other ENA profiles; use the commits named above to reproduce their original behaviour. Nothing here was run against ENA or a paid host.

Diagnostics and canary. Before any large transfer the worker probes the first library on the real network path with a 1 MiB range request per mate (HTTPS, then FTP; three rounds, about 90 s of waiting at most). An HTTPS probe must return a Content-Range total equal to the manifest size, which also shows that ranges are honoured so resume can work. A failed probe stops the run within minutes instead of after the index build. The worker prints whitelisted marker lines (`STAGE`, `CANARY`, `FAILURE <exception class> [rc=<curl exit>]`, and `Download mate<N>.gz <attempt> <scheme> from <bytes>`). The controller copies only lines that match that exact whitelist (`diagnostics.py`) to `safe-status.txt`, and the three-library workflow prints that file in the job summary even when the pilot fails. URLs, accessions, paths and all other log text stay in the encrypted `worker.log`. This shortens diagnosis; it does not make ENA reliable, and it was not run against ENA or a paid host.

Limits: the lease and worker timeout are the four-hour ones; each ENA download attempt has a 1200 s ceiling, and since partial bytes now persist, progress accumulates across the five attempts. Tests use synthetic data and mocks; they do not show equivalence on real reads or live cleanup.

Chunked ENA downloads (16 December 2026 run 49532808725 follow-up). Run 49532808725 failed at `prefetch` with curl exit 18 (connection closed with data outstanding) after the five whole-file attempts, the same symptom as run 49511117506. The cause is not confirmed: the sealed log was not read. Files of at least 256 MiB with an HTTPS+FTP source are now fetched in 64 MiB ranges (`worker.download_chunked`): each chunk is checked for length, appended only when complete, retried up to eight times alternating HTTPS and FTP, and `--max-filesize` stops a server that ignores ranges from sending the whole file. A resumed run truncates the partial file to a chunk boundary; the whole file keeps the MD5 check and a 3,000 s budget. Tests simulate curl and one ad hoc check used real curl against a local range server; neither shows that ENA behaves better, and a launch may still fail.

Correction to the chunked download (run 49541962870, 15 December 2026). The first chunked launch failed at `prefetch` with curl exit 63 (maximum file size exceeded): over FTP curl compares `--max-filesize` with the size of the whole file, not the range, so every FTP chunk was refused (confirmed against a local FTP server). `--max-filesize` is now sent only on HTTPS sources. The offline test used a simulated curl that did not reproduce this, and the earlier check with real curl covered HTTP only. The chunked path has still not completed a real ENA transfer.

Target junction counts in the worker (15 December 2026). The worker now populates the
`targets` field of each library's `summary.json`, which was previously an empty object.
`worker.count_targets` reads the raw `align.SJ.out.tab` and reports, per gene, the
uniquely- and multi-mapped read counts (plus STAR strand/motif/annotation flags) for a
frozen set of hg38 junctions: the STMN2 cryptic and full-length junctions and the UNC13A
cryptic-exon flanking and canonical junctions. The coordinates are embedded in
`worker.TARGET_JUNCTIONS` (kept in step with the version-controlled freeze
`research/plans/three-pilot-expansion/junctions.json`; `test_worker_targets.py` fails on
drift) so the host needs no extra file. `cryptic_uniq` is the STMN2 cryptic count, and for
UNC13A the smaller of the two cryptic-flank counts (an inclusion needs both splices). The
counts reproduce run 49572433497 (STMN2 cryptic 79/0/0, UNC13A canonical 13/23/9, UNC13A
cryptic 0/0/0). This only adds a field to the sealed output; it changes no transport,
alignment or control flow, and the recovery/inclusion gate is still judged after
decryption, not on the host.

Powered-cohort expansion (profile `cohort-sra`, no workflow enabled). `Profile.COHORT_SRA`
generalises `three-sra` to a bounded number of libraries (`COHORT_MIN_LIBRARIES` =
4..`COHORT_MAX_LIBRARIES` = 12, the exact count fixed by the owner's pinned manifest). It
reuses the `three-sra` host path unchanged: SRA archives read from the NCBI AWS open-data
bucket, the same STAR binary, reference, junction flags, price cap (EUR 0.56/h gross,
CCX43, nbg1) and four-hour lease; `check.py` and `cloud.check_price` are unchanged. The
six-field private manifest (`run_accession read_count size md5 read_length role`) carries
exactly one `anchor_pos` and one `anchor_neg` — a known STMN2-cryptic-positive library and
a non-neurological control that re-confirm the recovery gate every run — ordered anchors
first (so the host canary/prefetch hits the positive anchor first) then cohort rows by
accession, and is pinned by SHA-256 (`COHORT_SRA_MANIFEST_SHA256` once frozen, else the
per-launch secret `COHORT_MANIFEST_SHA256`). The accessions never enter the repository;
`python3 cohort_select.py <inventory.csv>` builds the canonical manifest offline, validates
it with the launch-time contract, and prints the manifest and its pin for the owner to
stage. There is deliberately **no GitHub workflow**: `workflow-drafts/private-cohort.yml.disabled`
is inert and launching it is a spend decision beyond the EUR 5 pilot that needs the
AGENTS.md "powered cohort expansion" amendment (EUR 15 envelope) **merged** and explicit
owner approval. Tests (`test_profiles.py`, `test_worker_targets.py`, `test_cohort_select.py`)
use synthetic data and mocked provisioning only; nothing here was run against a paid host.

SRA route (profile `three-sra`, 15 December 2026). Runs 49511117506, 49532808725, 49541962870 and 49544649742 all failed fetching ENA FASTQ files from the Hetzner host. The worker log of the last one shows HTTPS to `ftp.sra.ebi.ac.uk` refused on nearly every attempt and FTP dropping transfers; the chunked download completed both mates of the first library, and mate 2 still failed its MD5. The workflow now runs `launch.py three-sra`: the same three libraries, read by the host as SRA archives from `sra-pub-run-odp.s3.amazonaws.com` in 32 MiB ranges with a checked Content-Range (`archive.fetch`), then MD5-checked against the NCBI value in the committed, pinned `three-sra-manifest.txt` (run, pairs, archive bytes, archive MD5, read length 125; NCBI SRA metadata fetched on 15 December 2026, pair counts equal to the ENA manifest). Before the index build the worker probes S3 (`CANARY sra`) and fetches the first archive (`STAGE prefetch`); conversion with `fastq-dump` checks 125-base reads and exact pair and base counts. The archive bound is raised from 6 to 7 GB for two 6.7 GB archives. The earlier successful paired batches fetched SRA archives on the GitHub runner and copied them to the host; the host fetching from S3 (`paired-remote` design) had not been run before this profile. The `three` ENA profile is kept but no longer launched by the workflow, and the `ELA_THREE_MANIFEST` secret is no longer read.

