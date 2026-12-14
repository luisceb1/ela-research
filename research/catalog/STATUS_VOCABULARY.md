# Catalogue status vocabulary — DRAFT

| status | meaning |
|---|---|
| `current` | The report states a result, audit or design that is not marked superseded; a STATE.md citation is cited in the basis when it exists. Not a validation of the finding. |
| `reproduced` | Meets all six conditions of [REPRODUCED_CRITERION.md](REPRODUCED_CRITERION.md). Technical label only. |
| `discarded` | The report's own text rejects the candidate, source or approach, or reports no eligible source. Bounded; not proof of global absence. |
| `pending` | The report states the question is unanswered, blocked or not selected. |
| `superseded` | The report (or its interpretation, labelling or access status) was replaced or corrected by a named later report. **The basis names the scope**: most rows keep their counts and tables and are superseded only in interpretation, labelling or availability; it is not a retraction of the numbers. |
| `archived` | Operational, software, recovery or bookkeeping record with no standing scientific claim; kept for provenance. |
| `n/a` | Not an experiment (literature digests, generated inventories). |
| `unclassified` | No basis recorded yet. |

## Classification source (`status_source`)

- `manual:status_overrides.tsv` — individually reviewed against STATE.md and the report; the basis quotes the evidence.
- `family-rule:title+opening-paragraph(not individually reviewed)` — assigned by family from the report title and opening paragraph and an explicit keyword scan. **Weaker evidence**: these rows need individual review before being cited as the project's position. As of the last review no row has this source; the level remains valid for future bulk classification. In particular, `current` here only means "no superseding marker was found in the opening text".
- `family-review:correction-trail+citations(...)` — (currently unused: all rows have since been read in full) second pass over the `current` family-rule rows: the report's own correction sections, the integration reviews (`integration-20261030`, `integration-20261111`, `nov12-interpretation-review-20261112`), later reports citing it, and MASTER_EVIDENCE / CURRENT_FINDINGS / BACKLOG were checked. Still not a full read of each report; the basis states the correction trail found.
- `reproduced` is never assigned by family rule or family review.
