# Project Charter

## Purpose

Develop Treasure Hunter as a read-only, evidence-based Base/Uniswap V3
opportunity analysis system. The current approved baseline is V0.7.

## Governance

- **Project Owner / Sponsor / Project Manager:** Leonardo Petroski
- **Development Agent:** Codex
- **Project and Validation Advisor:** Money Bag / ChatGPT
- **Capital authority:** Human approval is mandatory for every capital decision.

## Objectives

- Preserve validated V0.7 behavior and its audit trail.
- Complete local Base-to-Graph validation before approving new financial logic.
- Progress through controlled milestones with explicit approval and validation.

## Constraints

- Read-only: no wallet, private key, signing, capital movement, or autonomous transaction execution.
- Secrets are environment-only and never committed.
- Financial logic changes require a separately approved milestone.
- Permanent engineering gates are defined in [AGENTS.md](../../AGENTS.md).

## Success criteria

Milestones have explicit acceptance evidence, tests pass, safety gates remain
intact, and Leonardo Petroski records milestone approval.
