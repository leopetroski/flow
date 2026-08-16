# Version History

| Version / baseline | Primary deliverable | Validation state |
|---|---|---|
| V0.1 | Initial Base/Uniswap V3 live connection | Corrected configuration and RPC handling |
| V0.2 | Live WETH/USDC sensor metrics | Validated; acceleration defect found |
| V0.3 | Robust categorical momentum | Validated correction |
| V0.4 | Multi-pool screening and screening lights | Validated as relative screening only |
| V0.5 | Independent indexed validation architecture | Exact-block rule established |
| V0.5.1–V0.5.2 | Secure Graph key handling and schema correction | Graph connection/schema validated in Colab |
| V0.5.3 | TVL Proof | Known ~3.3% indexed TVL warning; on-chain balances authoritative |
| V0.6 | Exact historical $1,000 fee capture | Validated initialized ticks, `feeGrowthInside`, self-impact |
| V0.7 | Full-cycle cost and break-even | Validated live; Impermanent Loss excluded |
| V0.8 / M11 | Fee-free concentrated-liquidity Impermanent Loss | Technical PASS and PM accepted; documented residual risks accepted/monitored |
| V0.9 / M12 | Analytical Net Opportunity aggregation | Technical PASS and PM accepted; no prediction or capital signal |
| V0.10 / M13 | T0-locked historical replay | Technical PASS and PM accepted; current strategy not validated for capital deployment |
| V0.11 / M14 | Absolute Opportunity Quality + Decision Engine | Technical PASS and PM accepted; deterministic evidence hash preserved; no capital signal |
| V0.12 / M15 | Supplied-snapshot Production Traffic-Light Analytical Mapper | Technical PASS and PM accepted; no live sensing, margin, or capital signal |
| V0.13 / M16 | Existing-app dashboard delivery + local analytical notifications | Technical PASS and PM accepted on 2026-08-16; supplied snapshots only, 100-record local retention |
| Python baseline | Structured application, tests, reports, Git | Migration accepted in commit `9f91c82` |
| Governance baseline | Engineering communication and lightweight PM controls | Commits `ead0e45`, `d730d26` |

Notebooks in `notebooks/` are historical artifacts. Python under `src/` and
tests under `tests/` are the current engineering source of truth.
