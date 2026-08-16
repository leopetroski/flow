import {
  AnalyticalScenario,
  M16NotificationRecord,
  M16ScenarioPresentation,
  NotificationTrigger,
  SuppliedM15Snapshot,
} from "../types/m16-delivery";

export const M16_NOTIFICATION_LIMIT = 100;
export const M16_NOTIFICATION_STORAGE_KEY = "treasure-hunter-m16-notifications-v1";
export const M16_SNAPSHOT_STORAGE_KEY = "treasure-hunter-m16-current-snapshots-v1";

const REQUIRED_SCENARIOS: AnalyticalScenario[] = ["BALANCED_INVENTORY", "USDC_ROUND_TRIP"];

function requireText(value: string, field: string): void {
  if (!value.trim()) throw new Error(`${field} is required`);
}

function stableHash(value: string): string {
  let hash = 2166136261;
  for (let index = 0; index < value.length; index += 1) {
    hash ^= value.charCodeAt(index);
    hash = Math.imul(hash, 16777619);
  }
  return (hash >>> 0).toString(16).padStart(8, "0");
}

function reasonIdentity(snapshot: SuppliedM15Snapshot): string {
  return [...snapshot.decisionReasonIds].sort().join("|");
}

function evidenceIdentity(snapshot: SuppliedM15Snapshot): string {
  return [snapshot.evidenceQuality, snapshot.reconciliationState, snapshot.freshness,
    ...Object.entries(snapshot.operationalGates).sort(([left], [right]) => left.localeCompare(right)).map(([key, value]) => `${key}:${value}`),
  ].join("|");
}

export function validateSuppliedSnapshot(snapshot: SuppliedM15Snapshot): void {
  requireText(snapshot.snapshotId, "snapshotId");
  requireText(snapshot.suppliedAt, "suppliedAt");
  requireText(snapshot.meaning, "meaning");
  requireText(snapshot.m14Decision, "m14Decision");
  requireText(snapshot.m14AbsoluteQuality, "m14AbsoluteQuality");
  if (!REQUIRED_SCENARIOS.includes(snapshot.scenario)) throw new Error("invalid scenario");
  if (!snapshot.reasons.length || !snapshot.decisionReasonIds.length) throw new Error("decision reasons are required");
  if (!snapshot.sourceLineage.length) throw new Error("source lineage is required");
  if (snapshot.capitalReadinessDisclaimer !== "GREEN != CAPITAL AUTHORIZATION") throw new Error("capital disclaimer is immutable");
  if (snapshot.capitalSignal !== "NOT READY FOR CAPITAL ACTION") throw new Error("capital signal is immutable");
  if (snapshot.trafficLight === "GREEN" && (
    snapshot.freshness !== "FRESH" ||
    snapshot.evidenceQuality !== "SUFFICIENT" ||
    snapshot.reconciliationState !== "PASS" ||
    Object.values(snapshot.operationalGates).some((state) => state !== "PASS" && state !== "NONE" && state !== "NOT_AUTHORIZED")
  )) throw new Error("supplied GREEN snapshot violates accepted M15 gates");
}

export function adaptM15Snapshot(snapshot: SuppliedM15Snapshot): M16ScenarioPresentation {
  validateSuppliedSnapshot(snapshot);
  return Object.freeze({
    snapshotId: snapshot.snapshotId,
    suppliedAt: snapshot.suppliedAt,
    scenario: snapshot.scenario,
    trafficLight: snapshot.trafficLight,
    meaning: snapshot.meaning,
    m14Decision: snapshot.m14Decision,
    m14AbsoluteQuality: snapshot.m14AbsoluteQuality,
    reasons: Object.freeze([...snapshot.reasons]),
    operationalGates: Object.freeze({ ...snapshot.operationalGates }),
    freshness: snapshot.freshness,
    evidenceQuality: snapshot.evidenceQuality,
    reconciliationState: snapshot.reconciliationState,
    sourceLineage: Object.freeze([...snapshot.sourceLineage]),
    limitations: Object.freeze([...snapshot.limitations]),
    analyticalDisclaimer: snapshot.analyticalDisclaimer,
    capitalReadinessDisclaimer: snapshot.capitalReadinessDisclaimer,
    capitalSignal: snapshot.capitalSignal,
  });
}

export function adaptScenarioSnapshots(snapshots: readonly SuppliedM15Snapshot[]): Record<AnalyticalScenario, M16ScenarioPresentation> {
  if (snapshots.length !== REQUIRED_SCENARIOS.length) throw new Error("both M15 scenarios are required");
  const mapped = Object.fromEntries(snapshots.map((snapshot) => [snapshot.scenario, adaptM15Snapshot(snapshot)]));
  if (!REQUIRED_SCENARIOS.every((scenario) => scenario in mapped)) throw new Error("both M15 scenarios are required");
  return mapped as Record<AnalyticalScenario, M16ScenarioPresentation>;
}

export function deriveNotification(previous: SuppliedM15Snapshot, current: SuppliedM15Snapshot): M16NotificationRecord | null {
  validateSuppliedSnapshot(previous);
  validateSuppliedSnapshot(current);
  if (previous.scenario !== current.scenario) throw new Error("notification snapshots must share a scenario");
  if (previous.snapshotId === current.snapshotId && previous.trafficLight === current.trafficLight &&
      reasonIdentity(previous) === reasonIdentity(current) && evidenceIdentity(previous) === evidenceIdentity(current)) return null;

  let trigger: NotificationTrigger | null = null;
  if (previous.trafficLight !== current.trafficLight) trigger = "STATE_CHANGE";
  else if (reasonIdentity(previous) !== reasonIdentity(current)) trigger = "BLOCKING_REASON_CHANGE";
  else if (evidenceIdentity(previous) !== evidenceIdentity(current)) trigger = "EVIDENCE_QUALITY_CHANGE";
  if (!trigger) return null;

  const identity = [current.snapshotId, current.scenario, current.trafficLight, reasonIdentity(current), evidenceIdentity(current)].join("|");
  const detail = trigger === "STATE_CHANGE"
    ? `${previous.trafficLight} → ${current.trafficLight}`
    : trigger === "BLOCKING_REASON_CHANGE" ? "blocking reason changed" : "evidence/data quality changed";
  return Object.freeze({
    id: `m16-${stableHash(identity)}`,
    snapshotId: current.snapshotId,
    scenario: current.scenario,
    trafficLight: current.trafficLight,
    previousTrafficLight: previous.trafficLight,
    trigger,
    message: `${current.scenario.replace(/_/g, " ")}: ${detail}`,
    createdAt: current.suppliedAt,
    reasonIdentity: reasonIdentity(current),
    sourceLineage: Object.freeze([...current.sourceLineage]),
    historicalOnly: true,
    capitalReadinessDisclaimer: "GREEN != CAPITAL AUTHORIZATION",
  });
}

export function retainNotification(records: readonly M16NotificationRecord[], event: M16NotificationRecord | null): M16NotificationRecord[] {
  if (!event) return [...records].slice(0, M16_NOTIFICATION_LIMIT);
  return [event, ...records.filter((record) => record.id !== event.id)].slice(0, M16_NOTIFICATION_LIMIT);
}

export function notificationHistoryIsCurrentState(): false {
  return false;
}
