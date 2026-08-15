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

**Decision:** M11 Impermanent Loss was explicitly authorized after M10 closure.
M12 and later milestones remain locked pending separate approval.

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
