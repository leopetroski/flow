# Stakeholder Register

| Stakeholder | Type / role | Interest / influence | Responsibility or dependency | Engagement |
|---|---|---|---|---|
| Leonardo Petroski | Project Owner, Sponsor, Project Manager, Capital Authority | High / High | Final scope, milestone, risk, release, and capital decisions | Approve at gates |
| Codex | Development Agent | High / Medium | Approved implementation, testing, debugging, evidence, documentation | Execute and escalate; technical authority only |
| Money Bag / ChatGPT | Project and Validation Advisor | High / High | Architecture, economics, PM checkpoints, risk and validation review | Advisory checkpoint |
| Base | External technical dependency | High / High | Network and contract-state availability | Monitor chain/RPC health |
| Uniswap | External technical dependency | High / High | V3 contracts, event and math semantics | Pin validated contracts/behavior |
| The Graph | External technical dependency | Medium / Medium | Independent indexed validation | Monitor schema, indexing, key and cost |
| RPC providers | External service dependency | High / Medium | Live and historical Base access | Use explicit failures and fallback providers |
| Future hosting/notification providers | Deferred external dependency | Low / Low | Not selected; required only by locked product milestones | Evaluate after approval; no fabricated pricing |

External platforms are dependencies, not project team members. No agent has
authority to move capital or execute transactions.
