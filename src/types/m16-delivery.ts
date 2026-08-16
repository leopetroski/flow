export type AnalyticalScenario = "BALANCED_INVENTORY" | "USDC_ROUND_TRIP";
export type M15TrafficLight = "GREEN" | "YELLOW" | "RED";
export type FreshnessState = "FRESH" | "STALE" | "UNKNOWN";
export type EvidenceQualityState = "SUFFICIENT" | "INSUFFICIENT";
export type ReconciliationState = "PASS" | "FAIL";

export interface SuppliedM15Snapshot {
  snapshotId: string;
  suppliedAt: string;
  scenario: AnalyticalScenario;
  trafficLight: M15TrafficLight;
  meaning: string;
  m14Decision: string;
  m14AbsoluteQuality: string;
  reasons: string[];
  decisionReasonIds: string[];
  operationalGates: Record<string, string>;
  freshness: FreshnessState;
  evidenceQuality: EvidenceQualityState;
  reconciliationState: ReconciliationState;
  sourceLineage: string[];
  limitations: string[];
  analyticalDisclaimer: string;
  capitalReadinessDisclaimer: "GREEN != CAPITAL AUTHORIZATION";
  capitalSignal: "NOT READY FOR CAPITAL ACTION";
}

export interface M16ScenarioPresentation {
  snapshotId: string;
  suppliedAt: string;
  scenario: AnalyticalScenario;
  trafficLight: M15TrafficLight;
  meaning: string;
  m14Decision: string;
  m14AbsoluteQuality: string;
  reasons: readonly string[];
  operationalGates: Readonly<Record<string, string>>;
  freshness: FreshnessState;
  evidenceQuality: EvidenceQualityState;
  reconciliationState: ReconciliationState;
  sourceLineage: readonly string[];
  limitations: readonly string[];
  analyticalDisclaimer: string;
  capitalReadinessDisclaimer: "GREEN != CAPITAL AUTHORIZATION";
  capitalSignal: "NOT READY FOR CAPITAL ACTION";
}

export type NotificationTrigger =
  | "STATE_CHANGE"
  | "BLOCKING_REASON_CHANGE"
  | "EVIDENCE_QUALITY_CHANGE";

export interface M16NotificationRecord {
  id: string;
  snapshotId: string;
  scenario: AnalyticalScenario;
  trafficLight: M15TrafficLight;
  previousTrafficLight: M15TrafficLight;
  trigger: NotificationTrigger;
  message: string;
  createdAt: string;
  reasonIdentity: string;
  sourceLineage: readonly string[];
  historicalOnly: true;
  capitalReadinessDisclaimer: "GREEN != CAPITAL AUTHORIZATION";
}

