"use client";

import { useState } from "react";
import { MissionRecord } from "@/types/mission";

const stanceLabel = { fight: "Deeper investigation", wait: "Waiting for evidence", "sail-away": "Archived trail" };

export function MissionHistory({ records }: { records: MissionRecord[] }) {
  const [review, setReview] = useState<MissionRecord | null>(null);
  if (!records.length) return <div className="empty-panel"><span>◌</span><h3>No missions recorded</h3><p>Investigated opportunities will appear here.</p></div>;
  return <div className="journal-layout">
    <div className="journal-list">{records.map((record) => <button onClick={() => setReview(record)} className={`journal-card ${record.status}`} key={record.id}>
      <span className="journal-icon">{record.status === "expired" ? "◇" : "✦"}</span><span><small>{record.id} · {record.island}</small><b>{record.pair}</b><em>{record.status === "expired" ? "EXPIRED · The trail has gone cold" : record.stance ? stanceLabel[record.stance] : "Active investigation"}</em></span><strong>Review →</strong>
    </button>)}</div>
    {review && <aside className="journal-review"><button onClick={() => setReview(null)} aria-label="Close review">×</button><span className="eyebrow">HISTORICAL REVIEW</span><h3>{review.pair}</h3>
      <h4>What you saw then</h4><p>{review.reasoning?.length ? `Recorded concerns: ${review.reasoning.join(", ")}.` : "The evidence snapshot was preserved without an additional rationale."}</p>
      <div className="review-snapshot">{review.evidenceSnapshot.summary.map((item) => <span key={item.label}><small>{item.label}</small><b>{item.state}</b></span>)}</div>
      <h4>What happened afterward</h4><p>{review.laterObservation ?? "No later observation has been attached to this mission."}</p>
      {review.status === "expired" && <div className="expired-note"><b>EXPIRED</b><span>This opportunity is no longer active under the original observation window.</span></div>}
      <p className="safety-copy">Historical outcomes do not score the stance as correct or incorrect and do not predict future performance.</p>
    </aside>}
  </div>;
}
