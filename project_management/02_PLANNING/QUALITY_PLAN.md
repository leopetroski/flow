# Quality Plan

Code execution alone is not validation. Evidence is accumulated in levels:

| Level | Evidence |
|---|---|
| 1 | Mathematical and unit tests |
| 2 | Independent external-source validation |
| 3 | Historical or paper validation |
| 4 | Economic validation after costs and required risks |
| 5 | Project Manager acceptance |

## Quality gates

- Approved scope and unchanged safety boundaries.
- Unit/math tests and applicable integration/live tests pass.
- Exact-block and source hierarchy rules are preserved.
- Failure modes return explicit `FAIL`, `WARN`, or `BLOCKED`-equivalent status.
- No secrets, wallet, signing, transaction, or capital-movement path.
- Diff, prior behavior, documentation, and validation evidence reviewed.
- Leonardo completes the milestone checkpoint; Codex cannot self-accept work.

## Definition of Done

A milestone is complete only when its approved implementation, tests, applicable
live validation, failure-mode evidence, secret review, documentation, traceability,
diff review, and Project Manager checkpoint are complete.
