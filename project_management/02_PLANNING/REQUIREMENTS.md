# Requirements

| ID | Requirement | Acceptance basis |
|---|---|---|
| R-01 | Operate on Base chain ID 8453 | Live chain check |
| R-02 | Scan configured WETH/USDC Uniswap V3 fee tiers | Live scan report |
| R-03 | Use raw Base RPC balances as primary TVL | Code and validation review |
| R-04 | Use The Graph only as independent exact-block validation | Exact-block evidence |
| R-05 | Preserve initialized-boundary, `feeGrowthInside`, $1,000 marginal fee capture | Tests and live report |
| R-06 | Preserve self-impact, full-cycle cost, and break-even logic | Tests and live report |
| R-07 | Remain read-only with no wallet, keys, capital movement, or execution | Safety scan |
| R-08 | Load secrets only from environment variables | Secret scan |
| R-09 | Fail explicitly when validation or dependencies are unavailable | Error-state evidence |
| R-10 | Require human approval for capital decisions | Governance review |
| R-11 | Require Project Manager and milestone approval before new financial logic | Change record |

Implementation detail remains governed by [AGENTS.md](../../AGENTS.md).
