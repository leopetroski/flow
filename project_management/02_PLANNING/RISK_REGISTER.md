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
| R-011 | Valuation currency departs from unit value | Low | High | M11 names the valuation currency and explicitly treats USDC as USD at par; no capital signal | Leonardo | ACCEPTED / MONITORED |
| R-012 | Observed M12 result is mistaken for future profitability or an entry signal | High | Critical | Analytical-only labels; no prediction, duration, traffic light, or recommendation; M13+ locked | Leonardo | ACTIVE |
| R-013 | USDC-round-trip incremental comparator is mistaken for absolute P&L versus holding 100% USDC | Medium | High | Baseline documented in code, reports, decisions, and validation; directional WETH P&L excluded | Leonardo | ACTIVE |

All 13 risks remain tracked. Highest priority: R-001, R-003, R-006, R-010,
and R-012.
Leonardo accepts residual risk and approves response changes.
