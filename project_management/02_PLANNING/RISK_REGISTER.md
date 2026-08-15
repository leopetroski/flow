# Risk Register

| ID | Risk | Likelihood | Impact | Response / control | Owner | State |
|---|---|---|---|---|---|---|
| R-001 | Incorrect financial calculation | Medium | Critical | Independent math tests, exact blocks, historical evidence, PM acceptance | Leonardo | ACTIVE |
| R-002 | Stale or incorrect blockchain data | Medium | High | Data-health/freshness gates and fail closed; freshness coverage remains partial | Codex | ACTIVE |
| R-003 | False profitable signal | High | Critical | Require actual capture, cycle cost, IL, break-even, duration, and margin before actionable GREEN | Leonardo | ACTIVE |
| R-004 | RPC/API outage | Medium | High | Fallback providers, explicit failure, never GREEN on missing data | Codex | ACTIVE |
| R-005 | Scope creep | Medium | High | One milestone at a time and formal change approval | Leonardo | CONTROLLED |
| R-006 | Secret exposure | Low | Critical | Environment variables, ignore rules, staged/notebook secret scan | Leonardo | CONTROLLED |
| R-007 | Regression of validated financial logic | Medium | High | Unit/live tests, prior-behavior comparison, Git diff and checkpoint | Codex | CONTROLLED |
| R-008 | External index disagreement | High | Medium | Source hierarchy, exact blocks, validation warning, raw balances primary | Leonardo | ACCEPTED / MONITORED |
| R-009 | Historical backtest overfitting | Medium | High | Future multi-window and out-of-sample testing | Leonardo | DEFERRED CONTROL |
| R-010 | Automation exceeds authorized role | Low | Critical | Human decision gate; no wallet or transaction execution | Leonardo | CONTROLLED |
| R-011 | Valuation currency departs from unit value | Low | High | M11 names the valuation currency and explicitly treats USDC as USD at par; no capital signal | Leonardo | ACTIVE |

All 11 risks remain tracked. Highest priority: R-001, R-003, R-006, and R-010.
Leonardo accepts residual risk and approves response changes.
