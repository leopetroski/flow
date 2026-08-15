# Project Charter

**Project:** Treasure Hunter

**Tagline:** Finding the hidden treasures.

**Sponsor / Project Owner / Project Manager:** Leonardo Petroski

**Development Agent:** Codex

**Project and Validation Advisor:** Money Bag / ChatGPT

## Purpose and business need

Develop a validated LP opportunity decision-support system. APR, volume, and TVL
can make a pool look attractive without proving that a real concentrated-liquidity
position will generate positive net economics.

## Primary objective

Detect opportunities where expected position fee capture exceeds complete entry,
exit, and risk costs with the required margin, and where expected opportunity
duration exceeds break-even time:

`Expected Fee Capture - Full Cycle Cost - IL / Risk Allowance > Required Margin`

`Expected Opportunity Duration > Break-even Time`

## Delivery and authority

The current product is read-only decision support. Leonardo alone approves scope,
milestones, risks, releases, and every capital decision. Money Bag / ChatGPT is
advisory. Codex executes approved engineering work and cannot unlock milestones.

## High-level success

- Required data, fee capture, costs, risks, and duration are validated.
- Economic signals are evidence-based, explainable, and fail safe.
- Tests, traceability, safety review, and Project Manager acceptance are complete.

## Hard constraints

No wallet, private key, signing, autonomous transaction execution, or capital
movement. Secrets are environment-only. See [AGENTS.md](../../AGENTS.md).
