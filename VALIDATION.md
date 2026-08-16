# Treasure Hunter V0.7 Baseline and M13 Validation Status

## Acceptance status

| Check | Status |
|---|---|
| Clean Python project migration | PASS |
| Existing mathematical self-test | PASS |
| Critical Uniswap math unit tests | PASS |
| Python compilation and imports | PASS |
| Base chain ID `8453` | PASS |
| Live WETH/USDC pool scan | PASS |
| Raw Base RPC primary TVL source | PASS |
| Exact-block validation implementation | PASS |
| Live $1,000 fee-capture simulation | PASS |
| Initialized tick boundaries | PASS |
| Marginal-liquidity self-impact check | PASS |
| Live full-cycle cost and break-even | PASS |
| Read-only safety scan | PASS |
| Staged secret scan | PASS |
| Live Base ↔ The Graph validation | PASS_WITH_TVL_INDEX_WARNING (technical) |
| M11 fee-free Impermanent Loss engine | COMPLETE — TECHNICAL RESULT PASS |
| M11 historical $1,000 example | PASS (analytical only) |
| M12 Net Opportunity engine | COMPLETE — TECHNICAL RESULT PASS; PM ACCEPTED |
| M12 component reconciliation and sign protection | PASS |
| M13 Historical Backtesting | COMPLETE / ACCEPTED |
| M14 | AWAITING OWNER AUTHORIZATION; IMPLEMENTATION LOCKED |
| Capital signal | NOT READY FOR CAPITAL ACTION |
| Current strategy economics | NOT VALIDATED FOR CAPITAL DEPLOYMENT |

## Latest automated tests

Forty-three unit tests passed: all 29 prior tests and 14 M13 tests. The M13
tests cover deterministic configuration and scheduling, T0-only range
selection, explicit invalid observations, fixed-capital non-compounding
aggregation, scenario separation, M12 regression, and aggregate reconciliation.

## M13 technical validation

**M13 STATUS: COMPLETE / ACCEPTED**

The frozen configuration fingerprint is
`4360506623ec6c2e36c9a583d0609b3ecd4420a18fa44a09514c5455b9c63678`.
All 100 pre-registered window IDs were accounted for without substitution.
The final analytical dataset contains 95 valid observations and 5 explicit
methodological invalids where a T0-selected tick boundary was uninitialized at
P1 and was not replaced.

Batch 007 retained nine original transport failures as immutable evidence. A
separate controlled infrastructure-recovery report replayed those exact plans;
all nine recovered as valid on the first attempt. Original reports were not
modified. The final validation report records report hashes, source hierarchy,
look-ahead controls, limitations, and descriptive results.

Balanced Inventory produced 20 positive and 75 negative valid observations,
with total net `-$1.549441` and average net `-$0.016310`. USDC Round Trip
produced 0 positive and 95 negative observations, with total net
`-$36.771953` and average net `-$0.387073`. These are historical analytical
results, not probabilities, recommendations, or capital signals.

## M11 technical validation

**M11 STATUS: COMPLETE — TECHNICAL RESULT PASS**

Leonardo formally accepted M11 and its documented residual risks before
authorizing M12. That acceptance does not authorize capital action.

- Historical source: existing V0.6 hypothetical $1,000 position.
- Exact Base blocks: `49998329` to `49998929`.
- P0: `$1,876.336079`; P1: `$1,878.533440`; change: `0.117109%`.
- Initialized range: `$1,836.885694` to `$1,914.716376`.
- Initial inventory: `0.260082960841 WETH + 511.996957 USDC`.
- Final LP inventory: `0.244977824487 WETH + 540.355860 USDC`.
- HODL value: `$1,000.571496`; LP value: `$1,000.554895`.
- IL: `-$0.016601` (`-0.00165913%`); state: `IN_RANGE`.

M11 isolates IL. Trading fees, captured LP fees, gas, swap costs, slippage,
entry/exit costs, and full-cycle costs are excluded. The example is analytical,
not a forecast or capital recommendation.

## M12 technical validation

**M12 STATUS: COMPLETE — TECHNICAL RESULT PASS**

Leonardo PM accepted M12 before authorizing M13. That acceptance does not
authorize capital action or unlock M14.

M12 preserves `IL USD = LP value - HODL value`, defines
`IL Loss USD = max(0, -IL USD)`, and calculates:

```text
Captured Fees - Full Cycle Cost - IL Loss = Net Opportunity
```

The engine verifies that Fee Capture, Full Cycle Cost, and IL reports describe
the same pool, exact blocks, capital, duration, tick range, and prices. Fee
Capture remains the gross-fee source; M7 remains the cost source; M11 remains
the fee-free inventory-divergence source. No component mathematics or
validation threshold changed.

The balanced-inventory comparator holds the same initial WETH/USDC inventory
and applies the M7 LP-entry/exit cost. The USDC-round-trip comparator is an
incremental frictionless spot rebalance into and out of that composition and
applies the corresponding M7 swap-plus-LP cost. It is not absolute P&L versus
holding 100% USDC; directional WETH price P&L is outside M12.

Historical analytical evidence, Base blocks `49998329` to `49998929`:

| Scenario | Fees | Cycle cost | IL | IL loss | Net | Net % | State |
|---|---:|---:|---:|---:|---:|---:|---|
| Balanced inventory | `$0.009570` | `$0.011268` | `-$0.016601` | `$0.016601` | `-$0.018298` | `-0.00182984%` | `NET_NEGATIVE` |
| USDC round trip | `$0.009570` | `$0.164348` | `-$0.016601` | `$0.016601` | `-$0.171378` | `-0.01713783%` | `NET_NEGATIVE` |

Both rows reconciled within strict numeric tolerance. The mandatory sign test
(`$10 - $2 - $3 = $5`) passed and cannot produce `$11`. The V0.7 regression
also confirmed both scenarios were already negative before IL.

M12 describes one observed analytical window only. It does not estimate future
fee persistence, future IL, opportunity duration, probability, absolute
quality, a production traffic light, or recommended capital.

## Latest live execution

- Base RPC connected successfully to chain ID `8453`.
- The pool scan completed across configured WETH/USDC fee tiers.
- Fee capture completed using exact historical blocks and stable initialized
  boundaries.
- Full-cycle cost completed using 30 mint, 30 exit, and 30 router samples in
  the observed run.
- Generated scan, fee-capture, and full-cycle JSON reports parsed successfully.
- Local Base ↔ The Graph validation connected successfully. The selected
  WETH/USDC 0.01% observation used Base block `50002051`; the Graph indexed
  head was `50002111`.
- The Graph returned the pool at the requested Base block. The indexed head was
  60 blocks ahead of the observation, with no reported indexing error.
- Exact-block differences were volume `1.5192%`, price `0.0236%`, and TVL
  `3.3437%`.

## Current indexed-validation state

**TECHNICAL RESULT: PASS_WITH_TVL_INDEX_WARNING**

**M10 STATUS: COMPLETE**

The local M10 run demonstrated a healthy Base RPC source, successful Graph
connectivity, an available exact-block Graph observation, and fresh indexing.
Volume and price differences were within their existing validation limits. The
`3.3437%` TVL difference exceeded the unchanged `3%` pass limit and remained
within the unchanged `7%` warning limit, so the warning was preserved.

Raw Base RPC remains the primary blockchain source. On-chain ERC20 pool
balances remain the primary TVL accounting source. The Graph remains an
independent indexed validation source and did not override on-chain TVL.

Formal validation evidence IDs are maintained in
[`project_management/03_MONITORING_CONTROL/VALIDATION_REGISTER.md`](project_management/03_MONITORING_CONTROL/VALIDATION_REGISTER.md).

Leonardo's M10 closure review accepted this technical result. This milestone
closure is not overall MVP acceptance, residual-risk acceptance, capital
readiness, or automatic authorization of later milestones. M11 was subsequently
authorized and accepted separately. M12 is complete and PM accepted. M13 has a
technical PASS and formal owner acceptance; M14 awaits separate authorization
and remains locked for implementation.

**Current project signal: NOT READY FOR CAPITAL ACTION.**
