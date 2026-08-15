# Treasure Hunter V0.7 Baseline and M12 Validation Status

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
| M12 Net Opportunity engine | COMPLETE — TECHNICAL RESULT PASS; PM acceptance not recorded |
| M12 component reconciliation and sign protection | PASS |

## Latest automated tests

Twenty-nine unit tests passed: all 17 prior tests and 12 M12 tests. The M12
tests cover zero, fees-only, cost-only, IL-only, IL-sign protection, positive
and negative results, strict reconciliation, both M7 scenario mappings and
baselines, the near-zero state tolerance, and the V0.7 economic regression.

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

Leonardo PM acceptance is not recorded. Technical completion does not unlock
M13 or authorize capital action.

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
authorized and accepted separately. M12 is technically complete; PM acceptance
is not recorded and M13 remains locked.

**Current project signal: NOT READY FOR CAPITAL ACTION.**
