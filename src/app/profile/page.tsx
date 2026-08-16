import { AppShell } from "@/components/layout/AppShell";
import { positions } from "@/lib/mock-data/portfolio";
import { usd } from "@/lib/format";

export default function Profile() {
  const total = positions.reduce((value, position) => value + position.valueUsd, 0);
  return <AppShell title="Captain Profile"><div className="content-page narrow"><section className="profile-card"><div className="big-avatar">🧭</div><span className="eyebrow">READ-ONLY CAPTAIN</span><h2>Leonardo Explorer</h2><div className="xp"><i /><span>Investigation progression · no profit scoring</span></div><div className="profile-stats"><div><small>Observed portfolio</small><b>{usd(total)}</b></div><div><small>Pool snapshots</small><b>{positions.length}</b></div><div><small>Capital actions</small><b>0</b></div></div><p>This profile does not connect a wallet or authorize transactions.</p></section></div></AppShell>;
}
