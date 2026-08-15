# Project Management Plan

## Delivery and integration

Use one approved milestone at a time. Each milestone follows:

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

| Area | Lightweight control |
|---|---|
| Integration | PM records connect scope, work, evidence, decisions, and acceptance |
| Scope | Approved milestone only; exclusions need formal change approval |
| Requirements | Register IDs and implementation/test/evidence traceability |
| Schedule | Milestone sequence; no invented delivery dates |
| Cost | Track project-service costs when known; no invented budget; LP capital is separate |
| Quality | [QUALITY_PLAN.md](QUALITY_PLAN.md), tests, live evidence, fail-safe statuses |
| Resources | Leonardo approves; Codex develops; Money Bag advises |
| Communications | Repository is project memory; update only after meaningful events |
| Risk | Maintain [RISK_REGISTER.md](RISK_REGISTER.md); Leonardo accepts residual risk |
| Procurement | Track Base RPC, The Graph, Uniswap, and future providers; no fabricated contracts/prices |
| Stakeholders | Gate reviews use the stakeholder register and repository evidence |
| Change | IDEA → REQUEST → IMPACT → APPROVE/REJECT/DEFER → IMPLEMENT → TEST → VALIDATE → MERGE → CLOSE |
| Configuration | Git `main` is source control; notebooks are history; `src/` and `tests/` are engineering truth |
| Validation / acceptance | Evidence levels plus Leonardo's explicit acceptance |

## Cost and external-service placeholders

Future project costs may include API/RPC usage, Graph queries, hosting, storage,
monitoring, and tooling. No cost baseline exists yet. LP investment capital is
not a project budget and always requires a separate Leonardo decision.
