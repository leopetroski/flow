import assert from "node:assert/strict";
import {
  adaptM15Snapshot,
  adaptScenarioSnapshots,
  deriveNotification,
  M16_NOTIFICATION_LIMIT,
  notificationHistoryIsCurrentState,
  retainNotification,
} from "../src/lib/m16-delivery";
import { M16NotificationRecord, SuppliedM15Snapshot } from "../src/types/m16-delivery";

const base: SuppliedM15Snapshot = {
  snapshotId: "snapshot-1", suppliedAt: "2026-08-16T00:00:00.000Z",
  scenario: "BALANCED_INVENTORY", trafficLight: "GREEN",
  meaning: "ANALYTICALLY QUALIFIED UNDER CURRENT VALIDATED EVIDENCE",
  m14Decision: "OPPORTUNITY_QUALIFIES", m14AbsoluteQuality: "QUALIFIES",
  reasons: ["all gates pass"], decisionReasonIds: ["all-pass"],
  operationalGates: { evidence: "PASS", reconciliation: "PASS", live_sensing: "NOT_AUTHORIZED", new_required_margin: "NONE" },
  freshness: "FRESH", evidenceQuality: "SUFFICIENT", reconciliationState: "PASS",
  sourceLineage: ["M14 accepted", "M15 accepted"], limitations: ["supplied fixture"],
  analyticalDisclaimer: "Analytical only", capitalReadinessDisclaimer: "GREEN != CAPITAL AUTHORIZATION",
  capitalSignal: "NOT READY FOR CAPITAL ACTION",
};

const snapshot = (changes: Partial<SuppliedM15Snapshot> = {}): SuppliedM15Snapshot => ({ ...base, ...changes });
const tests: Array<[string, () => void]> = [];
const test = (name: string, action: () => void) => tests.push([name, action]);

test("adapts accepted M15 fields without recalculation", () => {
  const output = adaptM15Snapshot(base); assert.equal(output.trafficLight, "GREEN"); assert.equal(output.m14AbsoluteQuality, "QUALIFIES");
});
test("rejects unsafe supplied GREEN", () => assert.throws(() => adaptM15Snapshot(snapshot({ freshness: "STALE" }))));
test("requires both scenarios", () => assert.throws(() => adaptScenarioSnapshots([base])));
test("keeps scenarios independent", () => {
  const output = adaptScenarioSnapshots([base, snapshot({ scenario: "USDC_ROUND_TRIP", trafficLight: "RED", meaning: "economic rejection", m14Decision: "NO_OPPORTUNITY_QUALIFIES", m14AbsoluteQuality: "DOES_NOT_QUALIFY" })]);
  assert.equal(output.BALANCED_INVENTORY.trafficLight, "GREEN"); assert.equal(output.USDC_ROUND_TRIP.trafficLight, "RED");
});
test("does not notify on identical reload", () => assert.equal(deriveNotification(base, base), null));
test("notifies on state change", () => assert.equal(deriveNotification(base, snapshot({ snapshotId: "snapshot-2", trafficLight: "YELLOW", meaning: "degraded" }))?.trigger, "STATE_CHANGE"));
test("notifies on blocking reason change", () => assert.equal(deriveNotification(base, snapshot({ snapshotId: "snapshot-2", reasons: ["new blocker"], decisionReasonIds: ["new-blocker"] }))?.trigger, "BLOCKING_REASON_CHANGE"));
test("notifies on evidence quality change", () => {
  const previous = snapshot({ trafficLight: "YELLOW", meaning: "degraded", freshness: "STALE" });
  const current = snapshot({ snapshotId: "snapshot-2", trafficLight: "YELLOW", meaning: "degraded", freshness: "UNKNOWN" });
  assert.equal(deriveNotification(previous, current)?.trigger, "EVIDENCE_QUALITY_CHANGE");
});
test("deduplicates deterministic event identity", () => { const event = deriveNotification(base, snapshot({ snapshotId: "snapshot-2", trafficLight: "RED", meaning: "rejected" }))!; assert.equal(retainNotification(retainNotification([], event), event).length, 1); });
test("retains at most 100 local records", () => {
  let records: M16NotificationRecord[] = []; for (let index = 0; index < 110; index += 1) { const event = deriveNotification(snapshot({ snapshotId: `p-${index}` }), snapshot({ snapshotId: `c-${index}`, trafficLight: "RED", meaning: "rejected" }))!; records = retainNotification(records, event); }
  assert.equal(records.length, M16_NOTIFICATION_LIMIT);
});
test("historical notification never becomes current state", () => assert.equal(notificationHistoryIsCurrentState(), false));
test("identity is deterministic", () => { const current = snapshot({ snapshotId: "snapshot-2", trafficLight: "RED", meaning: "rejected" }); assert.equal(deriveNotification(base, current)?.id, deriveNotification(base, current)?.id); });
test("preserves capital disclaimers", () => { const output = adaptM15Snapshot(base); assert.equal(output.capitalReadinessDisclaimer, "GREEN != CAPITAL AUTHORIZATION"); assert.equal(output.capitalSignal, "NOT READY FOR CAPITAL ACTION"); });
test("has no external recipient or transaction fields", () => { const output = adaptM15Snapshot(base) as unknown as Record<string, unknown>; for (const key of ["email", "phone", "webhook", "wallet", "transaction"]) assert.equal(key in output, false); });

for (const [name, action] of tests) { action(); process.stdout.write(`PASS ${name}\n`); }
process.stdout.write(`M16_TESTS=${tests.length}\n`);
