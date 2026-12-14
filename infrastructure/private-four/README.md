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
