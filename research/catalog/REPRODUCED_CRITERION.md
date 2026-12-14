# Criterion for catalogue status `reproduced` — DRAFT v0.2

Scope: this defines one value of the `status` column in `EXPERIMENT_CATALOG.tsv`. It is a **technical/computational** label. It does not establish biological replication, independent donors or cultures, mechanism, functional rescue or clinical benefit, and it is **not** the protocol label "reproducida externamente" (`research/PROTOCOL.md`, item 8), which would need an unrelated party or laboratory.

## An entry is `reproduced` only if all six conditions hold

1. **Prespecified target.** The numerical fields to be matched, and the tolerance (exact for counts; a stated tolerance for floating point), were fixed in a plan, manifest or contract with a recorded hash or commit *before* the re-execution.
2. **A real re-execution that changes at least one declared factor** (fresh code checkout or environment, different host, different tool build). Re-reading stored output, re-formatting a table or re-summarising transcribed numbers does not count.
3. **Input identity.** The identifiers or hashes of the inputs equal those of the original run. The report states who verified them (the agent, a hash-bound script, or user-supplied records); user-supplied, unsigned records are allowed but must be disclosed as such.
4. **Complete agreement.** Every prespecified field matches. One mismatch means *not reproduced*; the entry stays `current` and the mismatch is stated.
5. **Provenance.** Execution commit, run or log identifiers and software versions are recorded, and differences from the original (for example a rebuilt binary with a different digest) are disclosed.
6. **Scope declaration.** The basis names exactly one scope and what is not established:
   - `technical-same-host`: same machine or inputs reused, new code path or environment;
   - `technical-independent-host`: different compute host;
   - `numerical-recomputation`: the same statistic recomputed from fixed inputs by independent code.

## Does not qualify

- Reuse of published observations presented as independent replication. Recomputing a published statistic from its deposited data can qualify only as `numerical-recomputation`, and only if every prespecified field matches (for example `k26-conditional-replay` stays `current`: the three-star band was not reproduced).
- Synthetic or artificial controls, unit tests, or an agreement with a different method that gives different numbers.
- Partial coverage presented as complete (one library of six is reported as one library).
- A match of only the direction of an effect.

## Maintenance

- The `basis` of every `reproduced` row must contain `scope:` followed by one of the three scopes above; the generator rejects it otherwise.
- If a later audit finds a hash or value discrepancy, revert the row to `current` and quote the finding.
- The criterion is a draft; changing it requires re-reviewing all `reproduced` rows.

## Verification limit

This repository's git history is squashed (it starts on 2026-12-04), so many plan commits cited in reports cannot be resolved here. Condition 1 is therefore checked against the plan file present in `research/plans/`, the hashes recorded in the report, and, when the targets are values supplied by an earlier package or by the authors, the fact that they predate the run. Commit timing is a disclosed limitation, not a verified fact.

## Changelog

- v0.2: clarified the published-observations exclusion; added the verification limit. No `reproduced` row changes status.
