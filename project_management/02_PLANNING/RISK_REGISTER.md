# Risk Register

| ID | Risk | Likelihood / impact | Response | Owner | State |
|---|---|---|---|---|---|
| RK-01 | Graph key unavailable, blocking local indexed evidence | High / Medium | Keep explicit `GRAPH_KEY_MISSING`; Project Manager supplies key via environment | Leonardo | OPEN |
| RK-02 | Graph lag or TVL methodology differs from raw balances | High / Medium | Preserve raw balances as authority; report warning and exact blocks | Leonardo | OPEN |
| RK-03 | Migration changes validated financial behavior | Low / High | Regression tests, live checks, staged diff review | Codex | CONTROLLED |
| RK-04 | Secret enters source, notebook, report, or Git | Low / Critical | Environment-only keys, ignore rules, pre-commit secret review | Leonardo | CONTROLLED |
| RK-05 | Public RPC rate limits or historical-state gaps | Medium / Medium | Multiple configured endpoints and explicit errors | Codex | OPEN |
| RK-06 | Historical counterfactual is mistaken for future return | Medium / High | Keep model-boundary warnings and require human decisions | Leonardo | OPEN |
| RK-07 | Locked financial work begins without authorization | Low / High | Milestone lock in AGENTS/NEXT_MILESTONE and change control | Leonardo | CONTROLLED |

Project Manager accepts residual risk and approves any change in response.
