# Validation Register

| ID | Date / version | Component | Method and evidence | Result | Known limitation |
|---|---|---|---|---|---|
| VAL-001 | V0.1 / 2026-08-15 live rerun | Base chain | `eth_chainId`, live block via `scripts/live_test.py` | PASS | Public RPC availability |
| VAL-002 | V0.3–V0.7 | Uniswap math | Notebook self-test plus `tests/test_math.py`, `test_fee_capture.py` | PASS | Coverage is targeted, not exhaustive formal verification |
| VAL-003 | V0.5.1–V0.5.2 | Graph schema | Protected key and compatible native V3 schema in Colab | PASS HISTORICAL | Superseded locally by VAL-009 |
| VAL-004 | V0.5 | Exact-block comparison | Same pool/block/window architecture in `validation.py` | PASS HISTORICAL | Local rerun recorded in VAL-009 |
| VAL-005 | V0.5.3 | TVL Proof | Balances, indexed quantities, protocol fees, spot/implied price, same-price TVL | PASS WITH KNOWN WARNING | ~3.3% indexed TVL difference; token quantity/indexing cause |
| VAL-006 | V0.6 / 2026-08-15 live rerun | $1,000 fee capture | Initialized ticks, LiquidityAmounts, `feeGrowthInside`, self-impact | PASS | Historical marginal counterfactual, not forecast |
| VAL-007 | V0.7 / 2026-08-15 live rerun | Full-cycle cost | Quoter friction, empirical receipts, balanced/USDC scenarios, break-even | PASS | Impermanent Loss and duration excluded |
| VAL-008 | 2026-08-15 | Python migration | 8 tests, compile/import checks, live scan/simulations, diff/secret review | PASS | Graph local run not included |
| VAL-009 | M10 / 2026-08-15 | Local Base ↔ Graph | Base `50002051`; Graph head `50002111`; exact-block pool/window; volume `1.5192%`; price `0.0236%`; TVL `3.3437%`; 8 post-run tests | TECHNICAL RESULT: `PASS_WITH_TVL_INDEX_WARNING`; M10 COMPLETE | Indexed token-quantity/TVL divergence remains; on-chain ERC20 balances authoritative |

Root [VALIDATION.md](../../VALIDATION.md) is the current operational summary.
VAL-009 records successful Graph connectivity, exact-block availability, no
reported indexing error, and a Graph head 60 blocks ahead of the Base
observation. Raw Base RPC remains the primary blockchain source, on-chain ERC20
balances remain the primary TVL source, and The Graph remains an independent
validator. Leonardo's explicit closure review completed M10; it did not accept
the overall MVP, residual risk, capital readiness, or M11 authorization.
