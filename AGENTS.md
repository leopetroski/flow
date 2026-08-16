# Treasure Hunter Permanent Project Rules

## Scope

Treasure Hunter is a read-only Base and Uniswap V3 analysis application. The
validated V0.7 financial behavior remains the accepted baseline. M11
Impermanent Loss and M12 Net Opportunity are complete and PM accepted. M13
Historical Backtesting is the only authorized technical milestone. It replays
validated components without changing their formulas. M13 is complete and PM
accepted. M14 awaits separate owner authorization and remains locked for
implementation.

The repository is project memory. Current engineering state lives in
`PROJECT_STATE.md` and `VALIDATION.md`; formal history, requirements, risks,
issues, decisions, and acceptance live under `project_management/`.

## Safety gates

- Never connect a wallet.
- Never read, request, store, or commit private keys or seed phrases.
- Never sign, submit, simulate submission of, or execute transactions.
- Never move capital or add capital-management functionality.
- Load API keys only from environment variables.
- Never store secrets in source files, configuration, notebooks, reports, or Git.
- Raw Base RPC token balances remain the primary TVL source.
- The Graph is an independent indexed validator and must not override raw
  on-chain balances when TVL differs.
- Preserve exact-block comparisons between primary and validation sensors.
- Fail explicitly. Missing data, credentials, RPC connectivity, or indexed
  validation must not silently become a passing state.

## Change gates

- Do not change validated financial formulas during structural work.
- Preserve Base chain ID `8453` and WETH/USDC Uniswap V3 scope.
- Preserve the $1,000 historical marginal-liquidity fee-capture model,
  initialized tick boundaries, `feeGrowthInside`, self-impact check, full-cycle
  cost, and break-even logic.
- Run the mathematical and unit-test suite after relevant changes.
- Review staged diffs and scan for secrets before every commit.
- Keep generated reports, virtual environments, caches, and credentials out of Git.
- Do not begin a new milestone without explicit Money Bag approval.
- Keep M11 Impermanent Loss isolated from fees and transaction/cycle costs;
  M12 may consume its output only through the approved sign convention.
- M14 and later milestones remain locked until separately approved.
- M13 range and candidate decisions must use T0 information only; future data
  may measure outcomes but must never select parameters.
- Historical positive-window share is not a future success probability.
- M12 result states are analytical arithmetic states, not traffic lights,
  predictions, entry recommendations, or capital signals.
- Do not present any signal as ready for capital action until the required
  economic engine, including approved Impermanent Loss work, is validated and accepted.

## Required stopping behavior

When an authorized milestone or documentation task is complete, stop. Do not
continue into adjacent strategy features or financial logic.
