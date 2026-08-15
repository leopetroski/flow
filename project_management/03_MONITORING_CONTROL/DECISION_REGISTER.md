# Decision Register

Root [DECISIONS.md](../../DECISIONS.md) explains the active engineering rules;
this register provides stable control IDs.

| ID | Decision | Reason | State |
|---|---|---|---|
| DEC-001 | Base is the initial network | Focused calibration environment with validated chain ID 8453 | ACTIVE |
| DEC-002 | Uniswap V3 is the initial protocol | Concentrated-liquidity mechanics support exact range and fee-growth analysis | ACTIVE |
| DEC-003 | Human-in-the-loop is mandatory | Leonardo alone authorizes capital decisions and execution | ACTIVE |
| DEC-004 | No wallet/private key during MVP development | Preserve read-only safety and eliminate custody/execution risk | ACTIVE |
| DEC-005 | Raw blockchain state is the primary data source | Contract state is directly auditable at exact blocks | ACTIVE |
| DEC-006 | The Graph is independent validation, not ultimate TVL truth | Indexed state can lag or use different quantities/methodology | ACTIVE |
| DEC-007 | On-chain ERC-20 balances are primary TVL accounting | V0.5.3 traced the TVL mismatch to indexed token quantities | ACTIVE |
| DEC-008 | Relative rank and absolute economic quality are separate | A 100/100 relative winner can still be uneconomic | ACTIVE |
| DEC-009 | Pool fee metrics do not equal position profitability | Position capture depends on range and share of active liquidity | ACTIVE |
| DEC-010 | Exact LP fee capture precedes actionable signals | `feeGrowthInside` and position liquidity are required evidence | ACTIVE |
| DEC-011 | Structured Python/Git replaced Colab for engineering | Modular code, tests, review, and history improve control | ACTIVE |
| DEC-012 | Work proceeds one milestone at a time | Prevent scope creep and unauthorized financial logic | ACTIVE |
| DEC-013 | Convert M11 negative IL once with `IL Loss = max(0, -IL)` before M12 subtraction | Preserve the accepted IL sign and prevent double-negation | ACTIVE |
| DEC-014 | Keep balanced and USDC-round-trip M7 baselines distinct in M12 | Preserve scenario economics and avoid false absolute-P&L interpretation | ACTIVE |
