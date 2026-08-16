"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Icon } from "@/components/ui/Icons";
import { useM16Delivery } from "@/lib/m16-store";

const nav = [
  ["Map", "/app", "map"], ["Pools", "/pools", "pools"],
  ["Vaults", "/vaults", "vaults"], ["Activity", "/activity", "activity"],
  ["Notifications", "/notifications", "bell"], ["Profile", "/profile", "profile"],
  ["Settings", "/settings", "settings"],
];

export function AppShell({ children, title = "Risk Islands" }: { children: React.ReactNode; title?: string }) {
  const path = usePathname();
  const { notifications } = useM16Delivery();
  const count = notifications.length;
  return <div className="app-shell"><aside className="sidebar">
    <Link className="brand" href="/app"><span className="brand-mark">✦</span><span>Treasure<br /><b>Hunter</b></span></Link>
    <div className="explorer"><div className="avatar">🧭</div><div><b>Explorer</b><small>Level 12</small></div></div>
    <nav>{nav.map(([label, href, icon]) => <Link key={href} href={href} className={path === href || href !== "/app" && path.startsWith(href) ? "active" : ""}><Icon name={icon} /><span>{label}</span>{label === "Notifications" && count > 0 && <em>{count}</em>}</Link>)}</nav>
    <div className="sidebar-foot"><span>8450</span><small>Explorer score · Top 12%</small></div>
  </aside><main><header className="topbar"><div><small>PORTFOLIO COMMAND</small><h1>{title}</h1></div><div className="top-actions">
    <Link href="/notifications" className="round-btn" aria-label="Notifications"><Icon name="bell" />{count > 0 && <i>{count}</i>}</Link>
    <Link href="/settings" className="round-btn" aria-label="Settings"><Icon name="settings" /></Link>
    <Link href="/profile" className="profile-chip"><span>LE</span><b>Explorer<small>0x82A…91C</small></b></Link>
  </div></header>{children}</main></div>;
}
