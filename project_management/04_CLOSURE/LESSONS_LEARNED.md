# Lessons Learned

- Mechanical notebook extraction can omit decorators, constants, or imports;
  import smoke tests and live execution are required in addition to math tests.
- Exact-block data-source comparison prevents misleading blended results.
- Indexed TVL is validation evidence, not a replacement for on-chain balances.
- Environment-only secrets and staged notebook review reduce credential risk.
- Explicit missing-data states are safer than silent fallback or false PASS.
- Separating migration, governance, and PM documentation into distinct commits
  improves auditability.

Update this record only when a milestone produces a reusable operational lesson.
