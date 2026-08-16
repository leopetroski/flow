# Requirements Traceability

| Requirement | Implementation | Test / method | Evidence | Acceptance |
|---|---|---|---|---|
| REQ-001 | `src/treasure_hunter/cli.py` | `scripts/live_test.py` | Base chain ID 8453 live run | PASS |
| REQ-002 | `src/treasure_hunter/base_rpc.py`, `src/treasure_hunter/cli.py` | Endpoint error aggregation | Explicit RPC unavailable errors; stale gate incomplete | PARTIAL |
| REQ-003 | `src/treasure_hunter/base_rpc.py`, `src/treasure_hunter/uniswap_v3.py`, `src/treasure_hunter/report.py` | Report/block inspection | Snapshot/window blocks stored; observation timestamp incomplete | PARTIAL |
| REQ-004 | `src/treasure_hunter/validation.py`, `src/treasure_hunter/tvl_proof.py` | `tests/test_validation.py`; local M10 proof | Base `50002051`; Graph head `50002111`; exact-block comparison; TVL warning retained | PASS_WITH_TVL_INDEX_WARNING |
| REQ-005 | `src/treasure_hunter/uniswap_v3.py`, `src/treasure_hunter/tvl_proof.py` | V0.5.3 same-block proof | Indexed token-quantity difference identified | PASS |
| REQ-006 | `src/treasure_hunter/uniswap_v3.py`, `src/treasure_hunter/fee_capture.py` | `tests/test_math.py` | Pool proxy explicitly separated from position capture | PASS |
| REQ-007 | `src/treasure_hunter/fee_capture.py` | `tests/test_fee_capture.py` | `feeGrowthInside` unit/live evidence | PASS |
| REQ-008 | `src/treasure_hunter/fee_capture.py` | `tests/test_fee_capture.py` | LiquidityAmounts and $1,000 simulation | PASS |
| REQ-009 | `src/treasure_hunter/cycle_cost.py` | Live integration run | Balanced and USDC round-trip costs produced | PASS |
| REQ-010 | `src/treasure_hunter/cycle_cost.py` | Live integration run | Break-even values produced | PASS |
| REQ-011 | `src/treasure_hunter/impermanent_loss.py` | `tests/test_impermanent_loss.py`; exact-block V0.6 position replay | 9 deterministic tests; Base blocks `49998329`–`49998929`; IL `-0.00165913%` | PASS / ACCEPTED |
| REQ-012 | Environment loading and `.gitignore` | Staged secret review | No credential values found | PASS |
| REQ-013 | Application and scripts | Read-only code scan | No wallet/signing/submission path | PASS |
| REQ-014 | Charter, `AGENTS.md`, application | Governance and code scan | Leonardo-only capital authority | PASS |
| REQ-015 | `src/treasure_hunter/net_opportunity.py` | `tests/test_net_opportunity.py`; compatible M7/M11 report replay | 12 tests; sign protection; two scenarios; strict reconciliation; both observed nets negative | PASS / ACCEPTED |
| REQ-016 | `src/treasure_hunter/historical_backtest.py`; `config/backtest_m13.json` | `tests/test_historical_backtest.py`; exact-block live replay | 100 planned IDs; 95 valid; 5 explicit methodological invalid; audited recovery of 9 original transport failures; 43 tests; configuration, look-ahead, M12, aggregate, and report-integrity PASS | PASS / ACCEPTED |

Detailed current evidence remains in [VALIDATION.md](../../VALIDATION.md).
