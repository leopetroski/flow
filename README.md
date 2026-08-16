# Treasure Hunter

Treasure Hunter is the read-only Python migration of the validated V0.7 Colab
prototype, the accepted M11–M15 analytical stack, and the M13 historical
evidence. Raw Base RPC data is the primary sensor. The
Graph is an independent exact-block check and never replaces the on-chain
token-balance TVL result.

The application never connects a wallet, reads a private key, signs a
transaction, moves capital, or executes a transaction. Historical replay is
analytical only, does not predict future profitability, and is not ready for
capital action.

M14 separates relative rank from absolute quality. M15 maps supplied snapshots
to frozen GREEN/YELLOW/RED analytical states without live sensing or a new
margin threshold. `GREEN != CAPITAL AUTHORIZATION`; the capital signal remains
not ready for capital action.

## Setup

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -e .
```

Copy `config/config.example.json` if local configuration changes are needed.
RPC URLs in the example are public endpoints. Set the Graph key only in the
process environment:

```powershell
$env:GRAPH_API_KEY = "your-key"
```

No API key or other secret belongs in configuration, source code, or Git.

## Commands

```powershell
python scripts/scan.py
python scripts/live_test.py
python -m treasure_hunter.tvl_proof
python -m treasure_hunter.fee_capture
python -m treasure_hunter.cycle_cost
python -m treasure_hunter.impermanent_loss
python -m treasure_hunter.net_opportunity
python -m treasure_hunter.historical_backtest
python -m unittest discover -s tests -v
```

Run the stages in this order:

1. `scripts/scan.py` freezes the Base snapshot and writes `latest_results.json`.
2. `treasure_hunter.tvl_proof` investigates raw/indexed TVL differences and
   requires `GRAPH_API_KEY`.
3. `treasure_hunter.fee_capture` runs the historical $1,000 marginal-liquidity
   simulation using initialized boundaries and exact-block `feeGrowthInside`.
4. `treasure_hunter.cycle_cost` calculates the existing V0.7 full-cycle costs
   and break-even times from the fee-capture report.
5. `treasure_hunter.impermanent_loss` reuses the V0.6 liquidity and initialized
   range, reads the same historical Base blocks, and writes
   `impermanent_loss_m11.json`.
6. `treasure_hunter.net_opportunity` verifies compatible component reports and
   writes the two-scenario analytical aggregation to
   `net_opportunity_m12.json`.
7. `treasure_hunter.historical_backtest` applies the unchanged stack to the
   pre-registered M13 non-overlapping historical schedule and writes
   `historical_backtest_m13.json`.

## M11 Impermanent Loss method

For price `P1`, token1 is the valuation unit and the unchanged position
liquidity is reconstructed with the existing Uniswap V3 `LiquidityAmounts`
implementation. The same initial tokens are valued under LP and HODL paths:

```text
LP value   = final token0 * P1 + final token1
HODL value = initial token0 * P1 + initial token1
IL value   = LP value - HODL value
IL percent = (LP value / HODL value - 1) * 100
```

For WETH/USDC, USDC is treated as USD at par. M11 excludes trading/captured
fees, gas, swaps, slippage, entry/exit costs, and full-cycle costs. It is not a
net-return or capital-decision engine.

## M12 Net Opportunity method

M12 preserves the M11 sign convention and converts negative IL into a positive
loss before aggregation:

```text
IL Loss = max(0, -IL)
Net Opportunity = Captured Fees - Full Cycle Cost - IL Loss
```

The balanced-inventory scenario assumes the required WETH/USDC inventory is
already held and uses M7 LP entry/exit costs. The USDC-round-trip scenario adds
the corresponding M7 entry/exit swap friction and gas. Its comparator is an
incremental, frictionless spot rebalance into and out of the M11 token
composition; it is not absolute P&L versus holding 100% USDC. Directional WETH
price P&L is outside M12.

Fee Capture, Full Cycle Cost, and Impermanent Loss remain separate sources.
The aggregator does not recalculate their formulas. Its result states describe
only the observed analytical window; they are not trade recommendations or
production traffic lights.

## M13 historical replay method

M13 uses a fixed `$1,000`, 600-block parameter scenario and alternates the
pre-registered WETH/USDC 0.01% and 0.05% pools across globally non-overlapping
windows. The existing 2% target range is snapped to initialized ticks using
only T0 state. A boundary unavailable at P1 invalidates the observation; P1 is
never used to choose a replacement.

Every attempt remains in the machine-readable report, including explicit
failures. Raw Base RPC and on-chain ERC20 balances remain authoritative; The
Graph is exact-block independent validation. Cumulative results sum constant
nominal windows without compounding. They are historical analytical evidence,
not portfolio performance or future-return probabilities.

Generated artifacts go in `reports/`. A missing Graph key is reported as
`GRAPH_KEY_MISSING`; it cannot silently promote a scan to validated status.
