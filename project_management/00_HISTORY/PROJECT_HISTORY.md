# Project History

Treasure Hunter began as the **Base LP Opportunity Radar / Guardian** and was
later renamed **Treasure Hunter — Finding the hidden treasures.** Human approval
has always remained mandatory. This record preserves failures and corrections
because they are validation evidence, not blemishes to erase.

## Evolution

| Stage | What changed | Failure / discovery | Correction / evidence |
|---|---|---|---|
| Early architecture | Market → Sensor → Controller → Parameters → Decision → Human → future actuator → feedback | Pool metrics alone could not answer position economics | Kept the human decision gate and separated sensing from future execution |
| V0.1 | First live Uniswap V3 test on Base | Wrong V3 Factory configuration; public RPC returned 429 responses | Correct Factory, chain ID 8453 check, retry and fallback RPC behavior |
| V0.2 | Live WETH/USDC price, range, swaps, TVL, fee proxy, and gas | Percentage acceleration exploded when prior activity approached zero | Replaced unstable percentage behavior in V0.3 |
| V0.3 | Categorical fee momentum and scoring guard | Single-pool scoring was not meaningful | Added `LOW_ACTIVITY`, `NEW_BURST`, `RISING`, `SURGING`, `STABLE`, `FALLING`, `FALLING_FAST`; required comparison set |
| V0.4 | Multi-fee-tier WETH/USDC screening and traffic lights | A relative winner could score 100/100 without good absolute economics | Declared traffic lights screening-only; separated relative rank from absolute opportunity quality |
| V0.5 | Base RPC ↔ The Graph validation with Revert as visual third check | Asynchronous source comparison was misleading | Made exact pool/block/window alignment mandatory |
| V0.5.1–V0.5.2 | Protected Graph credentials and native V3 schema | Incompatible Graph schema selection | Moved `GRAPH_API_KEY` to protected environment/Colab Secrets and selected compatible schema |
| V0.5.3 TVL Proof | Same-block balance, quantity, protocol-fee, price, and TVL investigation | Graph TVL differed by about 3.3% | Price/protocol fees were negligible; token quantity/indexing difference identified; on-chain balances retained as primary TVL |
| V0.6 | Historical $1,000 Fee Capture Simulator | Pool fee activity was not position fee capture | Added initialized ticks, liquidity math, `feeGrowthInside`, attributable fees, and marginal self-impact |
| V0.7 | Full Cycle Cost + Break-even | Gross fees omitted entry/exit economics | Added swap quotes/friction, LP costs, empirical Base receipt costs, balanced and USDC round-trip scenarios, break-even |
| Engineering migration | Colab replaced as primary engineering environment | Mechanical extraction initially omitted dataclass decorators, a constant, and a standard-library import | Added import/live checks and regression coverage; Python/Git baseline accepted in `9f91c82` |
| M10 closure | Local Base ↔ Graph Validation | Exact-block run retained a `3.3437%` indexed TVL difference | `PASS_WITH_TVL_INDEX_WARNING` formally accepted; R-008 accepted and monitored; on-chain balances remain authoritative |
| M11 closure | Concentrated-liquidity Impermanent Loss | IL had not been isolated from fees and costs | Reused V0.6 liquidity math; added LP-vs-HODL valuation, 9 deterministic tests, and exact-block $1,000 replay; technical result PASS and PM accepted |
| M12 technical closure | Net Opportunity aggregation | Validated fees, costs, and IL were separate and IL used a negative sign | Added sign-safe aggregation, distinct M7 scenarios, strict reconciliation, 12 tests, and one same-window analytical replay; technical result PASS; PM acceptance not recorded |

## Current boundary

M12 remains a technically complete analytical candidate outside the accepted V0.7
baseline. Historical backtesting, duration forecasting, absolute opportunity
quality, production traffic lights, monitoring, and execution remain locked.
See [MILESTONES.md](../02_PLANNING/MILESTONES.md).
