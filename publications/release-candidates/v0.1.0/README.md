# ELA Research v0.1.0 — curated deposit candidate

**Prepared on 16 December 2026; no DOI reserved, GitHub release or Zenodo record published.** Owner approved the MIT/CC BY 4.0 combination; see [scoped licensing notice](../../../LICENSE.md). The scientific evidence baseline is [a04cd2101561](https://github.com/luisceb1/ela-research/commit/5694718982c542464bae895e39a4efb8b2503c31).

## Candidate contents

- [Evidence note](EVIDENCE.md) and its rendered, reviewed two-page PDF in the curated archive.
- [Manifest](manifest.json): 13 already public catalogue entries, 22 resolved reference Git blob identities and successful baseline CI receipts.
- [Draft Zenodo metadata](zenodo-metadata.json): title, creator, version, report resource type, abstract, keywords and licence identifiers; no invented DOI, affiliation/ORCID or date of publication.
- [Verifier](verify_release.py) and [checksums](SHA256SUMS): an exact eight-file archive allowlist, seven payload hashes plus checksum file. This checksum manifest describes archive members, not the Git working directory. MIT and CC BY scope and full MIT license notice are included.

Archive: `ELA_Research_v0.1.0_Zenodo_candidate.zip` (48,204 bytes). SHA-256: `5015fb22ab5c7dd6cc270c6290a03dc30a1a2b290562ca2758c914388e11e51b`.

**The archive is stale as of 16 December 2026.** The pinned baseline was moved to [5694718](https://github.com/luisceb1/ela-research/commit/5694718982c542464bae895e39a4efb8b2503c31) at the owner's request, so `EVIDENCE.md` and `manifest.json` have changed and no longer match the checksums in `SHA256SUMS`. `SHA256SUMS` and `verify_release.py` were deliberately left untouched, so the verifier still describes the archive it was built for. Before any deposit the archive must be rebuilt: re-render the two-page PDF, regenerate `SHA256SUMS`, and re-test both the changed-payload and extra-file rejection cases. All 22 reference blob identities and all 13 entry report blobs were re-checked and are identical at both baselines.

Locally verified the exact archive contents and SHA-256 checks; both a changed-payload test and an extra-file test were rejected. The PDF was rendered and reviewed on both pages. A separate local copy has been retained for deposit. The repository does not include that ZIP or duplicate the rendered PDF; the source and archive verification receipts are here. The archive is not a full software release. No raw reads, private source tables, sample metadata, unsent communications, credentials, sealed archives, unreviewed full repository or Git history are included.

## Publication gates

- [x] Pin baseline; verify both successful baseline workflows and all 22 reference blobs.
- [x] Prepare original evidence note and source links with explicit limits and no new biological or clinical claim.
- [x] Owner approves licence choices for original materials only; third-party and uncertain rights are excluded.
- [x] Construct curated archive; inspect contents and test integrity and rejection cases.
- [ ] Review the exact release files, confirm rights and privacy scope, and approve final publication. No deposit or tag yet.
- [ ] Confirm intended Zenodo account. Manual report/evidence deposit recommended instead of auto-archiving the repository. Review final metadata, publish only after owner authorises publication, verify DOI landing page and update citation notes with the DOI.
- [ ] No external scientific review claimed; production website visual QA and outreach remain separate.

Technical reanalysis is not independent biological replication, a demonstrated new mechanism, neuronal rescue, diagnostic performance or clinical benefit. No new experiment or paid compute authorized by this editorial work.
