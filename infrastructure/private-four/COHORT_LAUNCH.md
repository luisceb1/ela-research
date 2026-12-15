# Cohort expansion — owner runbook (build the manifest, stage secrets, enable the run)

This is the owner's checklist for the `cohort-sra` profile. It assumes the spending
amendment (AGENTS.md "powered cohort expansion", EUR 15 envelope) is merged. Every step here
is an **owner action**; the agent launches nothing until a manifest secret is staged and a
fresh X25519 public key is supplied per run. All commands run on the owner's own machine, in a
fresh private working directory outside the repository.

Reference: [profiles.py](profiles.py), [cohort_select.py](cohort_select.py),
[README.md](README.md) ("Powered-cohort expansion").

## 1. Build the private inventory (not committed)

Choose the libraries per the deterministic rule in
[research/plans/2026-12-15-three-pilot-expansion.md](../../research/plans/2026-12-15-three-pilot-expansion.md):
the two anchors plus the selected NYGC GSE153960 (PRJNA644618) lumbar-cord libraries, 4–12
libraries in total (`COHORT_MIN_LIBRARIES`..`COHORT_MAX_LIBRARIES`). Write a CSV with exactly
these columns:

```
run_accession,read_count,size,md5,read_length,role
```

- `role` is `anchor_pos`, `anchor_neg` or `cohort`; exactly one `anchor_pos` and one
  `anchor_neg`. The anchors are the pilot's validated controls: `SRR12165711` (positive,
  recovers the STMN2 cryptic junction) and `SRR12165782` (non-neurological negative).
- `read_count`, `size` (archive bytes), `md5` (archive MD5) and `read_length` come from the
  public NCBI SRA metadata for each run. `roster.py` fetches a project's metadata if useful;
  `size` must be below `MAX_SRA_BYTES` (7 GB) and `read_length` 50–300.
- Any extra columns you keep for your own notes are ignored.

## 2. Freeze the manifest and its pin

```bash
python3 cohort_select.py inventory.csv
```

This validates the inventory with the same contract the controller enforces at launch and
prints, to stdout, the canonical manifest and one line `# SHA-256 (pin): <64 hex>`. It writes
no accession to disk. If it raises, fix the inventory and re-run.

Record the pin as `profiles.COHORT_SRA_MANIFEST_SHA256` (edit the constant from `None` to the
printed value and commit — the pin reveals nothing). Alternatively keep the constant `None`
and supply the pin per launch as the secret `COHORT_MANIFEST_SHA256`.

## 3. Stage the secrets on a protected Environment

The manifest is private: store it as a secret, never in the repository.

1. Create a GitHub Actions **Environment** named `cohort-expansion` with the owner as a
   required reviewer and the deployment branch restricted to `main`.
2. On that Environment, store:
   - `HETZNER_ELA_PILOT_TOKEN` — the existing project token.
   - `ELA_COHORT_MANIFEST` — the canonical manifest text from step 2 (the lines only, not the
     `# SHA-256` line).
   - `ELA_COHORT_MANIFEST_SHA256` — the pin, only if you left the constant `None`.

## 4. Enable the workflow (one explicit step)

The run workflow is inert on purpose
([workflow-drafts/private-cohort.yml.disabled](workflow-drafts/private-cohort.yml.disabled)).
To enable it, move it into place and commit:

```bash
git mv infrastructure/private-four/workflow-drafts/private-cohort.yml.disabled \
       .github/workflows/private-cohort.yml
```

It runs `check.py` and the offline tests, then `launch.py cohort-sra`, uploads only the sealed
result, and always runs the cleanup-and-verify job.

## 5. Per run

For each run, the owner:

1. Generates a fresh X25519 key pair, keeps the private key, and gives the agent the 64-hex
   **public** key (or dispatches the workflow directly). A public key is used for one run only.
2. Dispatches `Private powered-cohort expansion` from `main` with `confirm` = `RUN-COHORT` and
   the fresh public key, approving the Environment when prompted.
3. Checks `safe-status.txt` / the job summary and the **Hetzner console** (the agent cannot see
   it) to confirm no server, IP or key remains.
4. To let the agent read the sealed result, pastes that run's private key in chat once; the
   agent lists the package, reads the worker log, checks the two anchors' recovery gate first,
   then reports, updates the ledger by PR, and deletes any decrypted copy. That key is then
   spent.

Launch only if the ledger's remaining envelope is at least EUR 2.34, and stop at once if the
envelope is exhausted, the recovery gate fails, a resource may remain, or any rule in the
amendment cannot be met.
