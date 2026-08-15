# Validation Register

| ID | Validation event | Evidence / result | Status |
|---|---|---|---|
| V-01 | Migrated mathematical self-test and critical math suite | Eight unit tests passed | PASS |
| V-02 | Base connectivity | Chain ID 8453 and live block retrieved | PASS |
| V-03 | WETH/USDC multi-pool scan | Configured fee tiers scanned; report generated | PASS |
| V-04 | $1,000 historical fee capture | Exact blocks, initialized boundaries, self-impact reported | PASS |
| V-05 | Full-cycle cost / break-even | Empirical receipt samples and V0.7 outputs generated | PASS |
| V-06 | Read-only and staged secret review | No execution path or secret values found | PASS |
| V-07 | Local Base ↔ Graph exact-block run | Environment lacked `GRAPH_API_KEY` | GRAPH_KEY_MISSING |

Detailed evidence and limitations remain in [VALIDATION.md](../../VALIDATION.md).
When V-07 is rerun, record Base block, Graph indexed block, connection status,
exact-block status, volume/price/TVL differences, primary TVL source, and final status.
