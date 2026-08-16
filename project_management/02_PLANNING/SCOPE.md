# Scope

## Planned product scope

- Base, Uniswap V3, and initial WETH/USDC markets.
- Pool sensing, exact-block state, data health, Graph/TVL validation.
- Position fee capture, active liquidity, range math, cycle cost, break-even.
- Roadmap concepts: accepted Impermanent Loss, current Net Opportunity, and
  separately gated backtesting, duration, absolute quality, decision support,
  alerts, and position monitoring.

## Current approved delivery scope

- Maintain the validated V0.7 baseline.
- Preserve the accepted M11 fee-free Impermanent Loss engine.
- Preserve the accepted M12 Net Opportunity aggregation.
- Preserve the accepted M13 historical replay evidence and controls.
- Implement M14 deterministic relative assessment, absolute quality,
  fail-closed decision support, scenario separation, and analytical theses.
- Implement M15 supplied-snapshot-only deterministic traffic-light analytical
  mapping under the frozen no-margin, no-live-sensing policy.
- Deliver M16 supplied M15 snapshots through the existing web application with
  deterministic presentation models and bounded local-current-user notification history.
- Maintain tests, safety controls, reports, and project records.

## Locked until milestone approval

- M17 Position Guardian and M18 acceptance until separately authorized.

## Product exclusions

- Wallet custody, private keys, signing, or capital movement.
- Autonomous entry, rebalancing, exit, token approvals, or capital decisions.
- Uniswap V4, Aerodrome, multi-chain expansion, commercial SaaS, mobile app,
  and production trading infrastructure.

Out-of-scope work requires formal change approval. Current engineering state is
maintained in [PROJECT_STATE.md](../../PROJECT_STATE.md).
