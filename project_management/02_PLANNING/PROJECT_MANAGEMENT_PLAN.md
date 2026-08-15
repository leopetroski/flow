# Project Management Plan

## Delivery approach

Use milestone-based incremental delivery. Each milestone follows:

1. Project Manager authorizes scope.
2. Codex implements only that scope.
3. Tests, live evidence where applicable, and safety checks are recorded.
4. Staged diff and secret scan are reviewed.
5. Project Manager accepts, rejects, or requests correction.

## Control baselines

- Engineering rules: [AGENTS.md](../../AGENTS.md)
- Architecture and current state: [PROJECT_STATE.md](../../PROJECT_STATE.md)
- Validation evidence: [VALIDATION.md](../../VALIDATION.md)
- Architecture decisions: [DECISIONS.md](../../DECISIONS.md)
- Next authorized milestone gate: [NEXT_MILESTONE.md](../../NEXT_MILESTONE.md)

## Management controls

- Scope: approved milestone only.
- Quality: automated tests plus proportionate live validation.
- Risk: maintain [RISK_REGISTER.md](RISK_REGISTER.md).
- Change: record approved baseline changes in
  [CHANGE_LOG.md](../03_MONITORING_CONTROL/CHANGE_LOG.md).
- Status: update at milestone or material blocker, not on a fixed bureaucracy cycle.
- Closure: acceptance requires Project Manager sign-off.
