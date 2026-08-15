# Validation Register

| ID | Date / version | Component | Method and evidence | Result | Known limitation |
|---|---|---|---|---|---|
| VAL-001 | V0.1 / 2026-08-15 live rerun | Base chain | `eth_chainId`, live block via `scripts/live_test.py` | PASS | Public RPC availability |
| VAL-002 | V0.3–V0.7 | Uniswap math | Notebook self-test plus `tests/test_math.py`, `test_fee_capture.py` | PASS | Coverage is targeted, not exhaustive formal verification |
| VAL-003 | V0.5.1–V0.5.2 | Graph schema | Protected key and compatible native V3 schema in Colab | PASS HISTORICAL | Local key unavailable |
| VAL-004 | V0.5 | Exact-block comparison | Same pool/block/window architecture in `validation.py` | PASS HISTORICAL | M10 local rerun pending |
| VAL-005 | V0.5.3 | TVL Proof | Balances, indexed quantities, protocol fees, spot/implied price, same-price TVL | PASS WITH KNOWN WARNING | ~3.3% indexed TVL difference; token quantity/indexing cause |
| VAL-006 | V0.6 / 2026-08-15 live rerun | $1,000 fee capture | Initialized ticks, LiquidityAmounts, `feeGrowthInside`, self-impact | PASS | Historical marginal counterfactual, not forecast |
| VAL-007 | V0.7 / 2026-08-15 live rerun | Full-cycle cost | Quoter friction, empirical receipts, balanced/USDC scenarios, break-even | PASS | Impermanent Loss and duration excluded |
| VAL-008 | 2026-08-15 | Python migration | 8 tests, compile/import checks, live scan/simulations, diff/secret review | PASS | Graph local run not included |
| VAL-009 | Current M10 | Local Base ↔ Graph | Attempted environment-keyed run | `GRAPH_KEY_MISSING` | No Base/Graph comparison executed |

Root [VALIDATION.md](../../VALIDATION.md) is the current operational summary.
VAL-009 must capture Base block, Graph indexed block, connection and exact-block
status, volume/price/TVL differences, source hierarchy, and final status when rerun.
