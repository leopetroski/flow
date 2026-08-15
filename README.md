# Treasure Hunter

Treasure Hunter is the read-only Python migration of the validated V0.7 Colab
prototype. Raw Base RPC data is the primary sensor. The Graph is an independent
exact-block check and never replaces the on-chain token-balance TVL result.

The application never connects a wallet, reads a private key, signs a
transaction, moves capital, or executes a transaction. Impermanent loss is not
implemented.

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

Generated artifacts go in `reports/`. A missing Graph key is reported as
`GRAPH_KEY_MISSING`; it cannot silently promote a scan to validated status.
