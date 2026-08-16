# Current Milestone Gate

## M16 — Dashboard + Notifications

**STATUS: COMPLETE / PM ACCEPTED ON 2026-08-16 BY LEONARDO PETROSKI.**

The approved roadmap identifies M16 as complete and accepted. M17 remains
locked pending separate owner authorization.

## Objective and why it exists

M16 would expose accepted analytical evidence and the frozen M15 traffic-light
states through a usable dashboard and notification delivery layer. It exists to
make scenario-specific state, reasons, lineage, limitations, and degradation
visible without requiring users to inspect engine reports directly.

## Relationship to M13, M14, and M15

- M13 remains immutable historical evidence, not a live probability source.
- M14 remains authoritative for relative rank, absolute quality, reasons, and thesis.
- M15 remains authoritative for supplied-snapshot GREEN/YELLOW/RED semantics.
- M16 may present and deliver those outputs but must not recalculate, override,
  merge, optimize, or reinterpret them.

`GREEN != CAPITAL AUTHORIZATION` remains mandatory in every presentation and
notification context.

## Entry criteria and current status

- M13 complete/accepted and hashes preserved — **PASS**.
- M14 complete/accepted and hash preserved — **PASS**.
- M15 complete/accepted and hash preserved — **PASS**.
- 70-test analytical regression baseline — **PASS**.
- Capital signal remains blocked — **PASS**.
- Explicit owner authorization for M16 — **PASS**.
- Delivery channels and recipients — **PASS: in-app/local, current user only**.
- M16 data boundary — **PASS: supplied snapshots only**.
- Notification trigger, deduplication, throttling, acknowledgement, and expiry
  policy — **PASS: meaningful changes, deterministic deduplication, historical-only**.
- Relationship between M16 and the separately governed FE stream — **PASS: one frontend; frozen responsibility split**.
- Privacy, retention, deployment, accessibility, and failure-state requirements
  for delivery — **PASS: local storage, maximum 100 analytical records**.

## Proposed implementation scope

- Read-only dashboard views for both economic scenarios, preserving separate lights.
- Visible M14/M15 reasons, evidence quality, freshness, reconciliation, lineage,
  limitations, snapshot identity, and analytical/capital disclaimers.
- Explicit missing/stale/degraded/unavailable presentation that can never appear GREEN.
- Notification formatting and delivery only through separately approved channels.
- Deterministic mapping from accepted M15 artifacts to UI/delivery payloads.
- Accessibility, privacy, error handling, deduplication, and audit history.
- Regression, component, integration, failure-mode, and no-side-effect tests.

Strategy optimization, financial-formula changes, M13 tuning, wallets, signing,
transactions, token approvals, liquidity actions, and capital movement remain excluded.

## Required inputs

- Accepted M15 scenario-separated traffic-light output.
- M14 absolute-quality decision, reasons, and thesis carried through M15.
- Supplied snapshot identity, freshness, evidence/data quality, reconciliation,
  source lineage, limitations, and blocking gates.
- Approved display, delivery-channel, recipient, retention, and notification policies.

## Expected outputs

- Scenario-separated dashboard state and detailed explanations.
- Accessible operational degradation and evidence displays.
- Auditable notification payloads and delivery outcomes where authorized.
- Clear timestamps/snapshot identity and source lineage.
- Persistent analytical-only and capital-readiness disclaimers.
- Explicit delivery failures that never promote a traffic-light state.

## Boundary assessment

- **Live data:** not inherently required by the roadmap and not currently
  authorized. Default should remain accepted supplied snapshots unless the owner
  explicitly expands the boundary.
- **Financial formulas:** no changes proposed or permitted.
- **Strategy optimization:** none proposed or permitted.
- **Frontend integration:** yes; M16 is explicitly a dashboard product milestone.
- **Monitoring/notifications:** notifications are explicit M16 scope; continuous
  monitoring is ambiguous and must not be assumed.
- **Wallet/transactions:** no capability proposed or permitted.
- **Capital readiness:** M16 cannot change it; GREEN remains analytical only.

## Principal risks

- Visual GREEN or notifications are mistaken for capital authorization.
- Presentation drops scenario, quality, freshness, or limitation context.
- UI/notification code becomes a second source of traffic-light rules.
- Duplicate, stale, delayed, misrouted, or privacy-sensitive notifications.
- Live monitoring is introduced implicitly through refresh or delivery mechanisms.
- M16 conflicts with or duplicates the separately governed frontend stream.
- Delivery failures are hidden or mistaken for valid analytical evidence.

## Proposed acceptance criteria

- M13/M14/M15 evidence and hashes remain unchanged.
- M15 state and semantics are rendered without reinterpretation.
- Balanced Inventory and USDC Round Trip remain independent and visible.
- GREEN always displays `GREEN != CAPITAL AUTHORIZATION` and the blocked capital signal.
- Missing/stale/degraded/unavailable data never appears GREEN.
- Explanations, lineage, freshness, limitations, and snapshot identity are complete.
- Notification channels, triggers, recipients, deduplication, expiry, retention,
  privacy, and failure handling match prospectively approved policy.
- No frontend component contains authoritative financial or traffic-light logic.
- Accessibility and deterministic rendering/delivery payload tests pass.
- Full analytical regression, secret scan, and read-only/no-side-effect review pass.
- No live sensing, monitoring loop, wallet, signing, transaction, or capital
  capability exists unless separately and explicitly authorized.
- Leonardo separately accepts M16; technical PASS cannot self-close.

## Owner decision
 
**M16 COMPLETE AND PM ACCEPTED.** Leonardo Petroski formally accepted the
M16 Dashboard + Notifications implementation and validation evidence on
2026-08-16. M17 Position Guardian remains locked pending separate authorization.

M13 = COMPLETE / ACCEPTED

M14 = COMPLETE / ACCEPTED

M15 = COMPLETE / ACCEPTED

M16 = COMPLETE / ACCEPTED

M17 = LOCKED

CAPITAL SIGNAL = NOT READY FOR CAPITAL ACTION
