"use client";

import { useState } from "react";
import { AnalyticalStance, MissionRecord, MissionStage } from "@/types/mission";

const waitReasons = ["Volatility too high", "Range uncertainty", "Fee conditions unclear", "Insufficient historical evidence", "Risk score borderline"];
const sailReasons = ["Evidence does not justify deeper review", "Range conditions changed", "Data is too limited", "Opportunity no longer fits the investigation"];
const conclusions: NonNullable<MissionRecord["conclusion"]>[] = ["Strong evidence", "Interesting but uncertain", "Weak evidence", "Insufficient evidence"];

export function MissionPanel({ mission, stage, setStage, onRecord }: { mission: MissionRecord; stage: MissionStage; setStage: (stage: MissionStage) => void; onRecord: (record: MissionRecord) => void }) {
  const [evidenceTab, setEvidenceTab] = useState("opportunity");
  const [stance, setStance] = useState<AnalyticalStance | null>(null);
  const [reasons, setReasons] = useState<string[]>([]);
  const [conclusion, setConclusion] = useState<MissionRecord["conclusion"]>();
  const biomeClass = mission.biome === "storm-reef" ? "storm" : "golden";
  const activeSection = mission.evidenceSnapshot.sections.find((section) => section.id === evidenceTab) ?? mission.evidenceSnapshot.sections[0];
  const toggleReason = (reason: string) => setReasons((current) => current.includes(reason) ? current.filter((item) => item !== reason) : [...current, reason]);

  const chooseStance = (next: AnalyticalStance) => {
    setStance(next);
    setReasons([]);
    setConclusion(undefined);
    setStage("decision");
  };
  const record = () => {
    if (!stance) return;
    onRecord({
      ...mission,
      decisionAt: new Date().toISOString(),
      stance,
      reasoning: reasons,
      conclusion: stance === "fight" ? conclusion : undefined,
      status: stance === "fight" ? "active" : stance === "wait" ? "watching" : "archived",
    });
    setStage("recorded");
  };

  if (stage === "approaching") return <section className={`mission-flow-card ${biomeClass}`}>
    <span className="eyebrow">SAILING CLOSER</span><h3>{mission.approachCopy ?? `${mission.island} is coming into view`}</h3>
    <p>The camera is focusing on the mission area. No financial action is being prepared.</p>
    <button className="mission-primary" onClick={() => setStage("evidence")}>Inspect clues</button>
  </section>;

  if (stage === "recorded") return <section className={`mission-flow-card recorded ${biomeClass}`}>
    <span className="eyebrow">CAPTAIN&apos;S JOURNAL UPDATED</span><h3>Analytical stance recorded</h3>
    <p>{stance === "fight" ? "Marked for deeper investigation." : stance === "wait" ? "The ship will remain anchored nearby." : "The mission was archived under the current evidence."}</p>
    <p className="safety-copy">No wallet, transaction, deposit, swap, or capital action occurred.</p>
    <a className="mission-primary link-button" href="/activity">Open Captain&apos;s Journal</a>
  </section>;

  if (stage === "decision" && stance) {
    const availableReasons = stance === "wait" ? waitReasons : sailReasons;
    return <section className={`mission-flow-card ${biomeClass}`}>
      <button className="mission-back" onClick={() => setStage("evidence")}>← Evidence</button>
      <span className="eyebrow">RECORD ANALYTICAL STANCE</span>
      <h3>{stance === "fight" ? "Deeper investigation" : stance === "wait" ? "Remain anchored" : "Archive this trail"}</h3>
      <p>{stance === "fight" ? "Choose a non-financial conclusion about evidence quality." : "Optionally record why this stance fits the evidence currently available."}</p>
      {stance === "fight" ? <div className="reason-grid">{conclusions.map((item) => <button className={conclusion === item ? "selected" : ""} onClick={() => setConclusion(item)} key={item}>{item}</button>)}</div>
        : <div className="reason-grid">{availableReasons.map((reason) => <button className={reasons.includes(reason) ? "selected" : ""} onClick={() => toggleReason(reason)} key={reason}>{reason}</button>)}</div>}
      <button className="mission-primary" disabled={stance === "fight" && !conclusion} onClick={record}>Record in Captain&apos;s Journal</button>
    </section>;
  }

  return <section className={`mission-flow-card evidence-card ${biomeClass}`}>
    <span className="eyebrow discovery-label" role="status">EVIDENCE DISCOVERED</span><span className="mission-id">MISSION {mission.id} · READ-ONLY</span><h3>{mission.pair} investigation</h3>
    <p>{mission.opening} Review the evidence before choosing an analytical stance.</p>
    <nav className="evidence-tabs" aria-label="Evidence categories">{mission.evidenceSnapshot.sections.map((section) => <button className={section.id === activeSection.id ? "active" : ""} onClick={() => setEvidenceTab(section.id)} key={section.id}>{section.title}</button>)}</nav>
    <div className="evidence-metrics">{activeSection.metrics.map((metric) => <div key={metric.label}><small>{metric.label}</small><b>{metric.value}</b>{metric.context && <span>{metric.context}</span>}</div>)}</div>
    <div className="captain-evidence"><span className="eyebrow">CAPTAIN&apos;S EVIDENCE</span>{mission.evidenceSnapshot.summary.map((item) => <div key={item.label}><span>{item.label}</span><b className={item.tone}>{item.state}</b></div>)}</div>
    <details className="mission-limitations"><summary>Observation limits</summary>{mission.evidenceSnapshot.limitations.map((item) => <p key={item}>{item}</p>)}</details>
    <div className="stance-actions">
      <button className="fight" onClick={() => chooseStance("fight")}><b>Fight for Treasure</b><span>Investigate more deeply</span></button>
      <button className="wait" onClick={() => chooseStance("wait")}><b>Wait</b><span>Evidence is not sufficient yet</span></button>
      <button className="leave" onClick={() => chooseStance("sail-away")}><b>Sail Away</b><span>Archive under current evidence</span></button>
    </div>
  </section>;
}
