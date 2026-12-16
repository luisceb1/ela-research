# Repository architecture

[README](../README.md) · [Agent mandate](../AGENTS.md) · [Test import conventions](TEST_IMPORT_CONVENTIONS.md) · [Script freeze index](../research/catalog/SCRIPT_FREEZE_INDEX.md)

This note describes how the repository is organised and where new work belongs. It is based on PR #164 and reconciled with the 16 December documentation closure; it changes no existing script bytes.

## Layers

| Layer | Paths | Role |
|---|---|---|
| Governance and record | `AGENTS.md`, `research/` (`STATE.md`, `BACKLOG.md`, `PROTOCOL.md`, `SPEND_LEDGER.md`, `decisions/`, `plans/`, `history/`, `catalog/`) | What the project may do, what is currently believed, what is pending. `history/` preserves superseded versions and authorises nothing. |
| Analysis | `scripts/`, `tests/`, `reports/` | One script family per question; one dated report directory per analysis, with tables, hashes and the command that reproduces them. |
| Integrity audit | `integrity/` | Separate sub-project (SIA): source registry, image scanner, its own protocol, CI policy and tests. |
| Paid remote execution | `infrastructure/private-four/` (current), `infrastructure/hetzner/` (historical) | Provisioning, worker, status contract and cleanup for owner-approved cloud runs. |
| Reproduction archive | `reproduction/` | Frozen copies of spent workflows and their checksums, kept so old reports remain reproducible. |
| Publishing and watchers | `docs/`, `publications/`, `state/`, `.github/workflows/daily.yml` | Public-facing summaries, the publication catalogue, and the daily PubMed/GEO watcher (`state/seen_pubmed_ids.json`). |

## Data flow

```
public source (GEO / ENA / SRA / paper supplement)
  -> scripts/<family>_*.py          (pinned URLs and hashes; no private data)
  -> reports/<topic>-<date>/        (tables, REPORT.md, sources.json, hashes)
  -> research/catalog/              (generated; status is manual, never inferred)
  -> research/STATE.md, BACKLOG.md  (condensed, links back to reports)
  -> docs/CURRENT_FINDINGS.md, README, docs/MILESTONES.md
  -> explicit editorial review -> publications/catalog.json -> bilingual website
```

Paid runs insert one stage between source and report: `infrastructure/private-four` produces a sealed archive and a public-safe `safe-status.txt`; analysis then starts from the unsealed outputs. Results from that path are technical replays unless a report states otherwise.

## The freeze rule

143 of the 205 scripts in `scripts/` have their exact bytes recorded in reports, so editing them would break the link between a report and the code that produced it. Consequences:

- Do not edit a script that the [freeze index](../research/catalog/SCRIPT_FREEZE_INDEX.md) lists as hash-referenced. Write a new script and cite the old one.
- "Unreferenced" is not "safe to edit": 60 of the 62 unreferenced scripts are still cited by name or path elsewhere.
- Do not rename data keys, identifiers or existing executors only for consistency (see `AGENTS.md`).
- New helpers for hashing and JSON go in `scripts/ela_common.py`. Existing scripts were deliberately not migrated.
- Git history starts on 4 December 2026, so commits cited in older reports cannot be resolved. Recorded hashes are the traceability, not commit order.

## Remote execution

- **`infrastructure/private-four/`** is the only place for new remote-execution code. Flow: `profiles.py` (declarative profile) -> `launch.py` (controller) -> `cloud.py` (provider, price cap, lease) -> `worker.py` (runs on the server) -> `package.py` / `archive.py` (sealed output). `diagnostics.py` reduces the worker log to whitelisted `STAGE` / `CANARY` / `FAILURE` lines, which is the only text written to `safe-status.txt`.
- **`infrastructure/hetzner/`** is historical. Its `emtab15433_*` and `prjdb19918_*` files are one-off launch kits (about 45 files with a repeating stage/transport/final/remote/contract pattern). Do not copy that pattern. Add a profile instead.
- **Spending** is allowed only where `AGENTS.md` authorises it, currently the `three` profile through `.github/workflows/private-three.yml`, tracked in `research/SPEND_LEDGER.md`. A profile or workflow without an authorisation covers no spend.
- **Keys:** the owner holds private keys; the repository and the agent handle public keys only.

## Tests and CI

| Suite | Location | Runner | CI |
|---|---|---|---|
| Offline research controls | `tests/` | `scripts/run_offline_tests.py --fail-on-skip` | `tests.yml`, every PR, Python 3.11 and 3.12 |
| Private-pilot infrastructure | `infrastructure/private-four/test_*.py` | `scripts/run_offline_tests.py --start-dir infrastructure/private-four --fail-on-skip` | Separate CI PR #164 (not merged; failed in CI because cryptography is missing from the runner dependency set) |
| Integrity audit | `integrity/tests/`, `integrity/image_scanner/` | `python -m unittest discover` | `scientific-integrity-*.yml`, path-filtered to `integrity/**` |

Known gaps, none changed here:

- Private-pilot CI dependency failure: #164 run 49543847932 fails to import cryptography on both Python versions. Repair and test in a separate PR before making this new suite required.

- `scientific-integrity-image-v04.yml` is manual only, so `integrity/image_scanner/test_scanner_v04.py` does not run on pull requests.
- Integrity tests run only on PRs that touch `integrity/`. A change in `scripts/` or `scripts/ela_common.py` is not checked against them.
- The suite is `unittest`-only; per-file `sys.path` inserts are intentional (see [TEST_IMPORT_CONVENTIONS](TEST_IMPORT_CONVENTIONS.md)).
- CI never exercises live provisioning. Offline tests use mocks and synthetic data and do not verify provider cleanup.

## Where new work goes

| You are adding | Put it in | Notes |
|---|---|---|
| An analysis | new `scripts/<family>_*.py`, `tests/test_<name>.py`, `reports/<topic>-<YYYYMMDD>/` | Pre-register question, controls and failure criterion in the report before running. Use a family from [script_families.tsv](../research/catalog/script_families.tsv). |
| A remote run | a profile in `infrastructure/private-four/profiles.py` plus tests beside it | Needs explicit spending authorisation first. |
| A plan or decision | `research/plans/`, `research/decisions/` | Dated; link from `STATE.md` or `BACKLOG.md` only if actionable. |
| A superseded state or backlog | `research/history/` | Immutable copy; link, do not edit. |
| Public-facing text | `docs/`, in English; `publications/catalog.json` after explicit editorial approval | Spanish originals stay available; follow the [translation policy](ENGLISH_GUIDE.md#translation-policy-and-review). |

## Publishing

The experiment catalogue is an internal index, not clearance for dissemination. The bilingual `publications/catalog.json` is the public editorial source; require owner approval, aggregate-only data, provenance, limits and corresponding language versions. The web reads main and can fall back to a last valid snapshot. A release must cite the exact immutable commit. See [release plan](../publications/RELEASE_PLAN.md). Do not distribute private source material or imply scientific peer review.

After adding a report, regenerate the catalogue with `python scripts/build_experiment_catalog.py`. CI only warns when it is stale, and statuses such as `reproduced` are set by hand in `status_overrides.tsv`.

## Open structural items

Left for human decision because reports cite exact hashes:

- Consolidating the seven `recover_ctrl_r2*` variants (29-51% shared code).
- Moving scripts into subfolders, which needs a coordinated path rewrite across reports, runbooks, workflows and imports.
- Migrating the per-file `sys.path` inserts to `PYTHONPATH` in CI.
