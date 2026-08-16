"use client";

import { AppShell } from "@/components/layout/AppShell";
import { CaptainProgress } from "@/components/missions/CaptainProgress";
import { MissionHistory } from "@/components/missions/MissionHistory";
import { useMissionJournal } from "@/lib/mission-journal";

export default function Activity() {
  const { records, progress } = useMissionJournal();
  return <AppShell title="Captain's Journal"><div className="content-page">
    <div className="page-intro"><div><span className="eyebrow">CAPTAIN&apos;S JOURNAL</span><h2>Mission history</h2><p>Read-only analytical stances, evidence snapshots, and neutral historical review.</p></div><span className="read-only">LOCAL · READ ONLY</span></div>
    <CaptainProgress progress={progress} />
    <MissionHistory records={records} />
  </div></AppShell>;
}
