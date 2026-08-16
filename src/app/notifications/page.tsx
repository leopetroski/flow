"use client";

import { AppShell } from "@/components/layout/AppShell";
import { useM16Delivery } from "@/lib/m16-store";

export default function Notifications() {
  const { notifications, presentations, hydrated } = useM16Delivery();
  return <AppShell title="Notifications"><div className="content-page narrow m16-notifications">
    <div className="page-intro"><div><span className="eyebrow">M16 · LOCAL ANALYTICAL HISTORY</span><h2>Supplied-snapshot changes</h2><p>In-app records for the current local user only. Historical notices never define current state.</p></div><span className="read-only">LOCAL ONLY · MAX 100</span></div>
    <section className="current-snapshot"><h3>Current state comes from the supplied snapshot</h3><div>{Object.values(presentations).map((item) => <article key={item.scenario}><span className={item.trafficLight.toLowerCase()}>{item.trafficLight}</span><b>{item.scenario.replaceAll("_", " ")}</b><small>{item.snapshotId} · {item.freshness}</small></article>)}</div><footer>GREEN != CAPITAL AUTHORIZATION · CAPITAL SIGNAL = NOT READY FOR CAPITAL ACTION</footer></section>
    <div className="notification-list">{!hydrated ? <div className="empty-state">Loading local analytical history…</div> : notifications.length === 0 ? <div className="empty-state"><b>No meaningful analytical changes recorded.</b><p>Reloading an identical snapshot does not create a notification.</p></div> : notifications.map((item) => <article className={`m16-note ${item.trafficLight.toLowerCase()}`} key={item.id}><i>{item.trafficLight[0]}</i><div><b>{item.message}</b><small>{item.createdAt} · {item.trigger} · historical only</small><em>{item.snapshotId}</em></div><span>{item.trafficLight}</span></article>)}</div>
  </div></AppShell>;
}
