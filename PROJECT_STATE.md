# Treasure Hunter Project State

## Current control state

| Field | State |
|---|---|
| Version | V0.14 M16 accepted baseline; V0.7 accepted baseline |
| Active milestone | NONE (M16 complete and PM accepted; M17 remains locked) |
| M10 status | COMPLETE — technical result `PASS_WITH_TVL_INDEX_WARNING` |
| M11 status | COMPLETE AND PM ACCEPTED |
| M12 status | COMPLETE AND PM ACCEPTED |
| M13 status | COMPLETE / ACCEPTED |
| M14 status | COMPLETE / ACCEPTED |
| M15 status | COMPLETE / ACCEPTED |
| M16 status | COMPLETE AND PM ACCEPTED |
| Blocker | M17 remains locked pending separate owner authorization |
| Next milestone | NONE authorized; M17 remains locked |
| Financial limitation | Observed net economics do not predict opportunity duration or future performance |
| Project signal | **NOT READY FOR CAPITAL ACTION** |
| Economic conclusion | **CURRENT STRATEGY NOT VALIDATED FOR CAPITAL DEPLOYMENT** |
| Front-end stream | FE-3 Treasure, Ruins and Mission Atmosphere — SPECIFICATION ONLY / IMPLEMENTATION LOCKED |
| Front-end baseline | Functional prototype retained; stylized visual direction superseded |
| Front-end next gate | Leonardo Product Owner review of FE-3; FE-4–FE-5 remain locked |

V0.11 records the accepted M14 technical baseline. Formal project
history and controls are under
[`project_management/`](project_management/).

The front-end is governed as a separate visual/product stream by
[`FRONTEND_PROJECT_MANAGEMENT_PLAN.md`](project_management/02_PLANNING/FRONTEND_PROJECT_MANAGEMENT_PLAN.md).
It may progress without changing the analytical boundary. FE-1 is complete and
accepted; FE-2 is complete and accepted. FE-3 is implemented and technically
validated pending Product Owner review. FE-4–FE-5 remain locked.

## Architecture

- `src/treasure_hunter/base_rpc.py` — Base JSON-RPC access and block utilities.
- `src/treasure_hunter/uniswap_v3.py` — pool discovery, state decoding, swap
  decoding, TVL calculation, and screening metrics.
- `src/treasure_hunter/sensor.py` — pool analysis, candidate construction, and
  opportunity scoring.
- `src/treasure_hunter/validation.py` — exact-block The Graph validation.
- `src/treasure_hunter/tvl_proof.py` — raw/indexed TVL discrepancy proof.
- `src/treasure_hunter/fee_capture.py` — exact historical $1,000
  marginal-liquidity fee simulation.
- `src/treasure_hunter/cycle_cost.py` — V0.7 full-cycle costs and break-even.
- `src/treasure_hunter/impermanent_loss.py` — fee-free concentrated-liquidity
  IL reconstruction and historical analytical example.
- `src/treasure_hunter/net_opportunity.py` — compatible-report validation and
  two-scenario aggregation of fees, cycle cost, and IL loss.
- `src/treasure_hunter/historical_backtest.py` — T0-locked exact-block replay,
  explicit invalid handling, reproducibility metadata, and aggregates.
- `src/treasure_hunter/absolute_quality.py` — scenario-separated relative rank,
  absolute qualification, fail-closed decisions, and deterministic theses.
- `src/treasure_hunter/traffic_light.py` — supplied-snapshot-only deterministic
  GREEN/YELLOW/RED analytical mapping with operational fail-closed gates.
- `src/lib/m16-delivery.ts` and `src/lib/m16-store.ts` — typed supplied-snapshot
  frontend adapter, deterministic notification identity/lifecycle, and bounded
  local-current-user storage.
- `src/treasure_hunter/report.py` — text and JSON report generation.
- `src/treasure_hunter/cli.py` and `scripts/` — read-only entry points.
- `config/` — public example configuration only.
- `reports/` — ignored generated artifacts.
- `tests/` — migrated self-tests and critical Uniswap math tests.
- `notebooks/` — retained V0.5.3, V0.6, and V0.7 source notebooks.

## Validated components

- Base chain ID `8453` connectivity.
- WETH/USDC Uniswap V3 scanning across configured fee tiers.
- Raw Base RPC as the primary sensor and TVL authority.
- The Graph integration as an independent exact-block indexed validator.
- Graph TVL mismatches do not replace on-chain token-balance TVL.
- Exact-block pool snapshots and comparison windows.
- Initialized tick-boundary discovery across both historical snapshots.
- Official Uniswap-style TickMath and LiquidityAmounts ports.
- Exact `feeGrowthInside` historical fee capture for a $1,000 hypothetical position.
- Marginal-liquidity share and self-impact proxy.
- Quoter-based entry/exit friction, empirical Base receipt costs, V0.7 gas
  fallbacks, full-cycle costs, and break-even calculations.
- M11 position reconstruction below, inside, and above the range using the
  existing `LiquidityAmounts` implementation.
- Fee-free LP-versus-HODL valuation with deterministic boundary and decimal
  tests. M11 is complete and PM accepted.
- M12 sign-safe aggregation using `IL Loss = max(0, -IL)`, strict component
  reconciliation, explicit scenario baselines, and no-double-counting
  boundaries. M12 is complete and PM accepted.
- Read-only operation with no wallet, key, signing, or transaction path.

## Latest observed live state

- Base RPC connectivity succeeded on chain `8453`.
- Live WETH/USDC scanning succeeded and produced reports.
- Live fee capture succeeded.
- Live full-cycle cost succeeded.
- Local Base ↔ The Graph validation succeeded technically for the selected
  WETH/USDC 0.01% pool observation at Base block `50002051`.
- The Graph indexed head was `50002111`, 60 blocks ahead; the exact-block pool
  observation was available and no indexing error was reported.
- Exact-block differences were volume `1.5192%`, price `0.0236%`, and TVL
  `3.3437%`.
- M10 technical result is `PASS_WITH_TVL_INDEX_WARNING`; Leonardo's closure
  review recorded M10 as complete. The TVL warning remains explicit and
  on-chain balances remain authoritative.
- M11 historical $1,000 example used Base blocks `49998329` to `49998929`,
  remained `IN_RANGE`, and produced IL of `-$0.016601` (`-0.00165913%`).
- M11 is complete and PM accepted, including its documented residual risks.
- The same M11 window produced M12 balanced-inventory net opportunity of
  `-$0.018298` (`-0.00182984%`) and USDC-round-trip net opportunity of
  `-$0.171378` (`-0.01713783%`); both states were `NET_NEGATIVE`.
- M12 through M16 are complete and PM accepted. M17 remains locked;
  the project remains not ready for capital action.
- M13 accounted for all 100 pre-registered windows. The final analytical view
  contains 95 valid outcomes and 5 explicit methodological invalids. Nine
  original Batch 007 transport failures remain immutable and were recovered as
  valid in a separate audited supplemental report.
- M13 compilation and all 43 tests passed; configuration, look-ahead, M12,
  aggregate, and prior-report integrity controls passed. Leonardo formally
  accepted M13 on 2026-08-16.
- M13 acceptance validates the historical-testing process and evidence, not the
  strategy's economics. Balanced Inventory was positive in 20 of 95 valid
  observations; USDC Round Trip was positive in 0 of 95. The current strategy
  is not validated for capital deployment.
