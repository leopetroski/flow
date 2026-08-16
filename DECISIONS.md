# Treasure Hunter Architectural Decisions

Formal decision IDs and concise rationale are maintained in
[`project_management/03_MONITORING_CONTROL/DECISION_REGISTER.md`](project_management/03_MONITORING_CONTROL/DECISION_REGISTER.md).

## Raw Base RPC is authoritative for TVL

**Decision:** Calculate primary pool TVL from exact-block ERC-20 balances read
directly from Base.

**Reason:** Indexed `totalValueLockedUSD` can differ because of indexing,
pricing, protocol-fee treatment, or lag. Independent indexed data is useful for
validation but must not replace on-chain balances.

## The Graph is an independent validation sensor

**Decision:** Query the same pool at the same start and end blocks used by the
raw sensor and record validation differences and indexing health.

**Reason:** Exact-block comparisons make disagreement visible without blending
two sources into a result that cannot be audited.

## Missing Graph validation cannot pass

**Decision:** A missing environment key produces `GRAPH_KEY_MISSING`; Graph
errors, lag, and indexing errors receive explicit statuses.

**Reason:** Missing external validation must never silently promote an
opportunity to a validated state.

## Financial behavior remains the V0.7 baseline

**Decision:** Preserve the notebook's tick math, liquidity math,
`feeGrowthInside`, $1,000 marginal position, self-impact proxy, Quoter friction,
empirical receipt sampling, gas fallbacks, and break-even formulas.

**Reason:** Migration separates responsibilities; it is not authorization to
change the validated economic model.

## Read-only architecture

**Decision:** Exclude wallet connections, private keys, signing, transaction
submission, and capital movement.

**Reason:** Treasure Hunter is currently a decision-support and validation
system, not an execution system.

## Environment-only secrets

**Decision:** Load `GRAPH_API_KEY` only from the environment and commit only
public example configuration.

**Reason:** Credentials must not enter source, notebooks, configuration,
reports, or Git history.

## Reports are generated artifacts

**Decision:** Write runtime results under `reports/` and ignore JSON/text output.

**Reason:** Live block-dependent observations should not pollute source history
or be mistaken for stable fixtures.

## Milestone changes require approval

**Decision:** M11 Impermanent Loss was formally accepted after technical
closure. M12 Net Opportunity and M13 Historical Backtesting were formally
accepted. M14 Absolute Opportunity Quality, M15 Production Traffic-Light
Analytical Mapper, and M16 Dashboard + Notifications were separately authorized
and owner accepted. M17 and later milestones remain locked pending separate approval.

**Reason:** New financial logic requires a separate scope, review, validation,
and commit history.

## M11 Impermanent Loss isolation

**Decision:** Compare the unchanged V3 liquidity position at P1 with HODL of
the exact initial token inventory. Value token0 at P1 and token1 at one unit of
the named valuation currency. Define IL as `LP - HODL` and the percentage as
`(LP / HODL - 1) * 100`.

Trading/captured fees, gas, swaps, slippage, entry/exit costs, and V0.7
full-cycle costs are excluded from M11.

**Reason:** IL is inventory divergence caused by the AMM position. Mixing fees
or transaction costs into it would prevent independent validation and could
misstate IL as positive performance.

## M12 Net Opportunity sign convention

**Decision:** Preserve M11 `IL = LP - HODL`, define
`IL Loss = max(0, -IL)`, and calculate
`Net Opportunity = Captured Fees - Full Cycle Cost - IL Loss`.

**Reason:** A negative M11 IL is already a loss. Converting it once to a
positive drag prevents double-negation and makes reconciliation explicit.

## M12 component and scenario boundaries

**Decision:** Fee Capture supplies gross position fees, M7 supplies the full
cycle cost for each existing scenario, and M11 supplies fee-free inventory
divergence. M12 validates compatible pool, block, range, price, duration, and
capital context, then aggregates without recalculating those components.

Balanced inventory uses the M7 LP-entry/exit cost and compares with holding the
same initial WETH/USDC inventory. USDC round trip uses the M7 swap-plus-LP cost
and an incremental frictionless spot-rebalance comparator; it is not absolute
P&L versus holding all capital in USDC. Directional WETH P&L is excluded.

**Reason:** These boundaries keep swap friction, gas, LP entry/exit, captured
fees, and IL in their validated source components and avoid charging the same
effect twice.

## M12 result-state tolerance

**Decision:** Classify results within `0.000001 USD` of zero as `NET_NEUTRAL`;
otherwise use `NET_POSITIVE` or `NET_NEGATIVE`. `INVALID` is reserved for
failed validation or arithmetic reconciliation.

**Reason:** The tolerance handles insignificant floating-point residue. These
are analytical arithmetic states, not traffic lights or recommendations.

## M13 T0-only range and sampling policy

**Decision:** Pre-register a fixed 2% target range, `$1,000` nominal capital,
600-block globally non-overlapping windows, and alternating WETH/USDC 0.01% and
0.05% pools. Snap targets to initialized boundaries using the T0 bitmap only.
If a selected boundary is unavailable at P1, classify the window invalid.

**Reason:** The existing 2% analytical policy is available before outcomes.
Locking schedule, pool rotation, capital, and range before replay prevents
future prices, liquidity, or fees from selecting the tested parameters.

## M13 historical interpretation

**Decision:** Report every attempted window, exclude explicitly invalid rows
from economic averages, and sum valid results using constant nominal capital
without compounding. Positive-window share is historical frequency, not a
future probability.

**Reason:** Reproducible lineage and honest denominators are required before
historical evidence can inform later quality work.

## M14 absolute qualification policy

**Decision:** Rank candidates within each accepted M12 scenario by net
opportunity, but qualify them independently. Absolute qualification requires an
accepted, reconciled M12 `NET_POSITIVE` result plus adequate evidence and
acceptable data quality. Neutral/negative economics do not qualify; missing or
degraded evidence fails closed. Balanced Inventory and USDC Round Trip remain
separate.

**Reason:** Relative rank can identify the least-negative candidate. Reusing
accepted M12 states avoids mining M13 for a favorable threshold while making
`NO_OPPORTUNITY_QUALIFIES` and `INSUFFICIENT_EVIDENCE` explicit outcomes.
