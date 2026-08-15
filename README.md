# Treasure Hunter

Treasure Hunter is the read-only Python migration of the validated V0.7 Colab
prototype plus the M11 Impermanent Loss technical candidate. Raw Base RPC data
is the primary sensor. The Graph is an independent exact-block check and never
replaces the on-chain token-balance TVL result.

The application never connects a wallet, reads a private key, signs a
transaction, moves capital, or executes a transaction. M11 is technically
complete and analytical only; no PM acceptance is recorded, and the project is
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

Generated artifacts go in `reports/`. A missing Graph key is reported as
`GRAPH_KEY_MISSING`; it cannot silently promote a scan to validated status.
