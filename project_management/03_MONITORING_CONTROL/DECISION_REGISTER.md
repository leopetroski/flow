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
| DEC-015 | Govern the front-end as a separate PM-controlled stream | Preserve analytical milestone controls while allowing iterative product and visual delivery | ACTIVE |
| DEC-016 | Use the complete `images/` set as the primary front-end visual reference | Maintain continuity with the user-provided product direction | ACTIVE |
| DEC-017 | Treat the stylized 3D implementation as a retained technical prototype, not the final visual baseline | Preserve history and working functionality while moving to Caribbean Realism | ACTIVE |
| DEC-018 | Require explicit Leonardo acceptance at each front-end expansion gate | A successful build is technical evidence, not product approval | ACTIVE |
| DEC-019 | Accept M13 evidence while rejecting capital-readiness inference | Historical-process validation is distinct from economic approval; 20/95 balanced and 0/95 USDC-round-trip observations were positive | ACTIVE |
