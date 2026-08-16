export type MissionStage = "detected" | "approaching" | "evidence" | "decision" | "recorded" | "expired";
export type AnalyticalStance = "fight" | "wait" | "sail-away";
export type MissionStatus = "active" | "watching" | "archived" | "expired";

export interface EvidenceMetric {
  label: string;
  value: string;
  context?: string;
}

export interface EvidenceSection {
  id: "opportunity" | "range" | "risk" | "reward" | "context";
  title: string;
  metrics: EvidenceMetric[];
}

export interface MissionEvidenceSnapshot {
  capturedAt: string;
  source: string;
  sections: EvidenceSection[];
  summary: Array<{ label: string; state: string; tone: "steady" | "caution" | "limited" }>;
  limitations: string[];
}

export interface MissionRecord {
  id: string;
  poolId: string;
  pair: string;
  island: string;
  detectedAt: string;
  decisionAt?: string;
  stance?: AnalyticalStance;
  reasoning?: string[];
  conclusion?: "Strong evidence" | "Interesting but uncertain" | "Weak evidence" | "Insufficient evidence";
  evidenceSnapshot: MissionEvidenceSnapshot;
  status: MissionStatus;
  biome?: "golden-cove" | "storm-reef";
  opening?: string;
  approachCopy?: string;
  laterObservation?: string;
}
