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
