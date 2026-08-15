# Change Log and Control

## Lifecycle

`IDEA → CHANGE REQUEST → IMPACT ANALYSIS → APPROVE / REJECT / DEFER → BRANCH / IMPLEMENT → TEST → VALIDATE → MERGE → CLOSE`

Impact analysis covers scope, financial logic, safety, risk, architecture, tests,
dependencies, schedule, and project cost. Leonardo approves or rejects changes.

## Baseline changes

| Date | Change | Approval / record | Result |
|---|---|---|---|
| 2026-08-15 | Migrated validated V0.7 Colab prototype | Commit `9f91c82` | Accepted engineering baseline |
| 2026-08-15 | Added engineering communication layer | Commit `ead0e45` | Root governance established |
| 2026-08-15 | Added lightweight PM layer | Commit `d730d26` | PM baseline established |
| 2026-08-15 | Expanded history, traceability, quality, risks, issues, and decisions | Leonardo PM request | Documentation/governance only; no application logic |
| 2026-08-15 | Accepted M11 closure and authorized isolated M12 Net Opportunity work | Leonardo authorization | M11 PM accepted; M12 technical closure PASS with PM acceptance not recorded; M13+ remain locked |

## Deferred concepts — not approved

Aerodrome, Uniswap V4, multi-chain support, automatic wallet execution, and
autonomous rebalancing are deferred concepts. They must not be implemented
without a separate approved change request.
