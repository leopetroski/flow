import { SuppliedM15Snapshot } from "../../types/m16-delivery";

const shared = {
  snapshotId: "m15-validation-snapshot",
  suppliedAt: "2026-08-16T00:00:00.000Z",
  sourceLineage: ["M13 accepted evidence", "M14 accepted absolute quality", "M15 supplied validation snapshot"],
  limitations: ["Deterministic supplied snapshot; not a live market observation"],
  analyticalDisclaimer: "Analytical decision support only; not investment advice or transaction authorization.",
  capitalReadinessDisclaimer: "GREEN != CAPITAL AUTHORIZATION" as const,
  capitalSignal: "NOT READY FOR CAPITAL ACTION" as const,
};

export const suppliedM15Snapshots: SuppliedM15Snapshot[] = [
  {
    ...shared,
    scenario: "BALANCED_INVENTORY",
    trafficLight: "YELLOW",
    meaning: "EVIDENCE OR OPERATIONAL QUALITY PREVENTS SAFE ANALYTICAL QUALIFICATION",
    m14Decision: "INSUFFICIENT_EVIDENCE",
    m14AbsoluteQuality: "INSUFFICIENT_EVIDENCE",
    reasons: ["No current validated opportunity snapshot has been supplied"],
    decisionReasonIds: ["supplied-demo-not-current-opportunity"],
    freshness: "UNKNOWN",
    evidenceQuality: "INSUFFICIENT",
    reconciliationState: "PASS",
    operationalGates: { evidence_sufficient: "FAIL", reconciliation: "PASS", data_quality: "ACCEPTABLE", freshness: "UNKNOWN", source_validation: "PASS", blocking_gates: "PASS", new_required_margin: "NONE", live_sensing: "NOT_AUTHORIZED" },
  },
  {
    ...shared,
    scenario: "USDC_ROUND_TRIP",
    trafficLight: "RED",
    meaning: "ADEQUATE EVIDENCE EXISTS AND THE OPPORTUNITY FAILS THE ACCEPTED ECONOMIC DECISION",
    m14Decision: "NO_OPPORTUNITY_QUALIFIES",
    m14AbsoluteQuality: "DOES_NOT_QUALIFY",
    reasons: ["Adequate supplied evidence supports M14 economic rejection"],
    decisionReasonIds: ["m14-economic-rejection"],
    freshness: "FRESH",
    evidenceQuality: "SUFFICIENT",
    reconciliationState: "PASS",
    operationalGates: { evidence_sufficient: "PASS", reconciliation: "PASS", data_quality: "ACCEPTABLE", freshness: "FRESH", source_validation: "PASS", blocking_gates: "PASS", new_required_margin: "NONE", live_sensing: "NOT_AUTHORIZED" },
  },
];
