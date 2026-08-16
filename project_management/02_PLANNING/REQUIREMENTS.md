# Requirements Register

| ID | Description | Source | Priority | Status | Implementation reference | Test reference | Evidence / acceptance |
|---|---|---|---|---|---|---|---|
| REQ-001 | Verify Base chain ID 8453 before live use | V0.1 | Critical | IMPLEMENTED | `src/treasure_hunter/cli.py` | `scripts/live_test.py` | Live chain check PASS / ACCEPTED |
| REQ-002 | Fail safely if Base RPC data is unavailable or stale | Safety rules | Critical | PARTIAL | `src/treasure_hunter/base_rpc.py`, `src/treasure_hunter/cli.py` | Live failure behavior | Unavailable is explicit; stale/freshness gate pending / NOT ACCEPTED |
| REQ-003 | Preserve block number and timestamp for market observations | V0.5 | High | PARTIAL | `src/treasure_hunter/base_rpc.py`, `src/treasure_hunter/uniswap_v3.py` | — | Blocks preserved; observation timestamp traceability incomplete / NOT ACCEPTED |
| REQ-004 | Compare independent sources at the same block/window | V0.5 | Critical | IMPLEMENTED | `src/treasure_hunter/validation.py`, `src/treasure_hunter/tvl_proof.py` | `tests/test_validation.py` | Local M10 exact-block result `PASS_WITH_TVL_INDEX_WARNING` / ACCEPTED |
| REQ-005 | Use on-chain token balances as primary pool TVL accounting | V0.5.3 | Critical | IMPLEMENTED | `src/treasure_hunter/uniswap_v3.py`, `src/treasure_hunter/tvl_proof.py` | Historical proof | TVL Proof PASS / ACCEPTED |
| REQ-006 | Never equate pool fee activity with position fee capture | V0.4–V0.6 | Critical | IMPLEMENTED | `src/treasure_hunter/uniswap_v3.py`, `src/treasure_hunter/fee_capture.py` | `tests/test_math.py` | Model boundary validated / ACCEPTED |
| REQ-007 | Estimate historical LP fees with `feeGrowthInside` | V0.6 | Critical | IMPLEMENTED | `src/treasure_hunter/fee_capture.py` | `tests/test_fee_capture.py` | Unit and live simulation PASS / ACCEPTED |
| REQ-008 | Estimate position liquidity for target capital and range | V0.6 | Critical | IMPLEMENTED | `src/treasure_hunter/fee_capture.py` | `tests/test_fee_capture.py` | $1,000 simulation PASS / ACCEPTED |
| REQ-009 | Calculate full-cycle costs | V0.7 | Critical | IMPLEMENTED | `src/treasure_hunter/cycle_cost.py` | Live V0.7 run | PASS / ACCEPTED |
| REQ-010 | Calculate break-even time | V0.7 | Critical | IMPLEMENTED | `src/treasure_hunter/cycle_cost.py` | Live V0.7 run | PASS / ACCEPTED |
| REQ-011 | Include Impermanent Loss before economically actionable GREEN | Charter | Critical | IMPLEMENTED | `src/treasure_hunter/impermanent_loss.py` | `tests/test_impermanent_loss.py`; historical exact-block example | M11 PASS / ACCEPTED |
| REQ-012 | Do not expose secrets | Safety rules | Critical | IMPLEMENTED | Environment loading and `.gitignore` | Staged secret scan | PASS / ACCEPTED |
| REQ-013 | Remain read-only until separately approved | Safety rules | Critical | IMPLEMENTED | Application architecture | Safety scan | PASS / ACCEPTED |
| REQ-014 | Prohibit autonomous capital movement | Leonardo | Critical | IMPLEMENTED | Governance and absence of execution path | Safety scan | PASS / ACCEPTED |
| REQ-015 | Aggregate captured fees, scenario-specific cycle cost, and IL loss without double counting | M12 authorization | Critical | IMPLEMENTED | `src/treasure_hunter/net_opportunity.py` | `tests/test_net_opportunity.py`; historical analytical example | M12 PASS / ACCEPTED |
| REQ-016 | Replay the accepted economic stack historically with T0-only parameters, explicit failures, reproducibility, and scenario aggregates | M13 authorization | Critical | IMPLEMENTED | `src/treasure_hunter/historical_backtest.py`; `config/backtest_m13.json` | `tests/test_historical_backtest.py`; 100-ID replay and recovery audit | PASS / ACCEPTED |
| REQ-017 | Separate relative rank from absolute quality; support no qualifying opportunity; fail closed; preserve scenarios; expose deterministic reasons without capital side effects | M14 authorization | Critical | IMPLEMENTED | `src/treasure_hunter/absolute_quality.py` | `tests/test_absolute_quality.py`; deterministic validation report | PASS / ACCEPTED |
| REQ-018 | Map accepted M14 supplied snapshots into frozen GREEN/YELLOW/RED analytical states with typed freshness, fail-closed operational gates, scenario separation, and no new margin/live sensing | M15 authorization | Critical | IMPLEMENTED | `src/treasure_hunter/traffic_light.py` | `tests/test_traffic_light.py`; deterministic M15 validation report | PASS / ACCEPTED |
| REQ-019 | Deliver accepted M15 supplied snapshots through the existing dashboard and bounded local-current-user notifications without recreating authoritative logic or adding live/external delivery | M16 authorization | Critical | IMPLEMENTED | `src/lib/m16-delivery.ts`; `src/lib/m16-store.ts`; existing dashboard/notifications routes | `tests/m16_delivery.test.ts`; typecheck/lint/build; deterministic M16 validation report | TECHNICAL PASS / READY FOR PM ACCEPTANCE |

Summary: **19 registered; 16 accepted; 1 technical pass awaiting acceptance; 2 partial.**
