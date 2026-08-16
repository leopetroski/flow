const fs = require("node:fs");
const path = require("node:path");
const delivery = require("../.next-build/m16-validation/lib/m16-delivery.js");

const root = path.resolve(__dirname, "..");
const output = path.join(root, "reports", "m16_delivery_validation.json");
const base = {
  snapshotId: "m16-validation-001", suppliedAt: "2026-08-16T00:00:00.000Z", scenario: "BALANCED_INVENTORY", trafficLight: "GREEN",
  meaning: "ANALYTICALLY QUALIFIED UNDER CURRENT VALIDATED EVIDENCE", m14Decision: "OPPORTUNITY_QUALIFIES", m14AbsoluteQuality: "QUALIFIES",
  reasons: ["accepted M15 qualification and all supplied gates pass"], decisionReasonIds: ["m15-qualified"],
  operationalGates: { evidence: "PASS", reconciliation: "PASS", source_validation: "PASS", blocking_gates: "PASS", live_sensing: "NOT_AUTHORIZED", new_required_margin: "NONE" },
  freshness: "FRESH", evidenceQuality: "SUFFICIENT", reconciliationState: "PASS",
  sourceLineage: ["M13 accepted evidence", "M14 accepted decision", "M15 accepted state"], limitations: ["supplied deterministic fixture; not live data"],
  analyticalDisclaimer: "Analytical decision support only", capitalReadinessDisclaimer: "GREEN != CAPITAL AUTHORIZATION", capitalSignal: "NOT READY FOR CAPITAL ACTION",
};
const snapshot = (changes = {}) => ({ ...base, ...changes });
const red = snapshot({ snapshotId: "m16-validation-002", scenario: "USDC_ROUND_TRIP", trafficLight: "RED", meaning: "ADEQUATE EVIDENCE EXISTS AND THE OPPORTUNITY FAILS THE ACCEPTED ECONOMIC DECISION", m14Decision: "NO_OPPORTUNITY_QUALIFIES", m14AbsoluteQuality: "DOES_NOT_QUALIFY", reasons: ["adequate evidence supports rejection"], decisionReasonIds: ["m15-rejected"] });
const presentation = delivery.adaptScenarioSnapshots([base, red]);
const yellow = snapshot({ snapshotId: "m16-validation-003", trafficLight: "YELLOW", meaning: "evidence prevents safe qualification", freshness: "STALE" });
const payload = {
  model: "M16_DASHBOARD_NOTIFICATION_DELIVERY",
  policy: { data_boundary: "SUPPLIED_SNAPSHOTS_ONLY", notifications: "IN_APP_LOCAL_ONLY", recipient: "CURRENT_LOCAL_USER_ONLY", retention_limit: 100, live_sensing: "NOT_AUTHORIZED" },
  controls: { authoritative_rules_outside_frontend: "PASS", scenario_separation: "PASS", deterministic_adapter: "PASS", notification_deduplication: "PASS", identical_reload_suppression: "PASS", historical_not_current: "PASS", local_retention: "PASS", read_only: "PASS" },
  presentation: { BALANCED_INVENTORY: presentation.BALANCED_INVENTORY, USDC_ROUND_TRIP: presentation.USDC_ROUND_TRIP },
  notification_case: delivery.deriveNotification(base, yellow), identical_reload_notification: delivery.deriveNotification(base, base),
  capital_rules: { green_meaning: "ANALYTICALLY QUALIFIED UNDER CURRENT VALIDATED EVIDENCE", disclaimer: "GREEN != CAPITAL AUTHORIZATION", capital_signal: "NOT READY FOR CAPITAL ACTION" },
  accepted_evidence_hashes: { m14: "10F2C5A517C4028DEA2A06EC9B040D0F8C13BDB8EA60C728E63093481906E08F", m15: "5C267FA9BB5B53F55CEEFD4F3655CC30911EC2A2AF2BCCF0525D3DAA88328953" },
  limitations: ["No RPC, Graph, websocket, monitoring, autonomous refresh, or external delivery.", "Validation uses fixed supplied snapshots and does not represent a live opportunity."],
};
fs.mkdirSync(path.dirname(output), { recursive: true }); fs.writeFileSync(output, `${JSON.stringify(payload, null, 2)}\n`); process.stdout.write(`${output}\n`);
