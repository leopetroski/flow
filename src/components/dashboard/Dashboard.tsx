"use client";

import dynamic from "next/dynamic";
import Link from "next/link";
import { useState } from "react";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { positions } from "@/lib/mock-data/portfolio";
import { RiskLevel } from "@/types/portfolio";
import { pct, usd } from "@/lib/format";
import { Icon } from "@/components/ui/Icons";
import { MissionPanel } from "@/components/missions/MissionPanel";
import { useMissionJournal } from "@/lib/mission-journal";
import { MissionStage } from "@/types/mission";
import { goldenCoveMission, stormReefMission } from "@/lib/mock-data/missions";
import { AnalyticalDeliveryPanel } from "@/components/delivery/AnalyticalDeliveryPanel";

const World = dynamic(() => import("@/components/islands/IslandWorld").then((module) => module.IslandWorld), {
  ssr: false,
  loading: () => <div className="scene-loading">Unrolling the treasure map…</div>,
});

const info = {
  green: ["Low risk", "Safe Harbor"],
  yellow: ["Medium risk", "Golden Cove"],
  red: ["Volatility watch", "Storm Reef"],
} as const;

export function Dashboard() {
  const [selected, setSelected] = useState<RiskLevel | null>(null);
  const [hovered, setHovered] = useState<RiskLevel | null>(null);
  const [missionStage, setMissionStage] = useState<MissionStage>("detected");
  const { saveRecord } = useMissionJournal();
  const reducedMotion = useReducedMotion();
  const byRisk = (risk: RiskLevel) => positions.filter((position) => position.riskLevel === risk);
  const value = (risk: RiskLevel) => byRisk(risk).reduce((sum, position) => sum + position.valueUsd, 0);
  const total = positions.reduce((sum, position) => sum + position.valueUsd, 0);
  const fees = positions.reduce((sum, position) => sum + position.feesEarnedUsd, 0);
  const averageApr = positions.reduce((sum, position) => sum + position.apr * position.valueUsd, 0) / total;
  const focus = hovered ?? selected;
  const activeMission = selected === "red" ? stormReefMission : goldenCoveMission;

  const selectIsland = (risk: RiskLevel) => { setSelected(risk); setMissionStage("detected"); };
  const openMission = (risk: "yellow" | "red") => { setSelected(risk); setMissionStage("approaching"); };

  return <div className="dashboard">
    <AnalyticalDeliveryPanel />
    <section className="risk-cards">
      {(["green", "yellow", "red"] as RiskLevel[]).map((risk, index) => <motion.button
        initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: index * .08 }}
        onClick={() => selectIsland(risk)} key={risk} className={`risk-card ${risk} ${selected === risk ? "selected" : ""}`}>
        <span className="shield">{risk === "green" ? "♣" : risk === "yellow" ? "★" : "♦"}</span>
        <span><small>{info[risk][1].toUpperCase()}</small><b>{info[risk][0]}</b></span>
        <strong>{byRisk(risk).length}<small>POSITIONS</small></strong>
        <strong>{usd(value(risk))}<small>VALUE</small></strong>
      </motion.button>)}
    </section>

    <section className="world-card">
      <div className="scene">
        <World selected={selected} onSelect={selectIsland} onHover={setHovered} expeditionActive={missionStage !== "detected"} discoveryActive={missionStage === "evidence"} reducedMotion={Boolean(reducedMotion)} />
        <div className="scene-title"><span>THE BASE ARCHIPELAGO</span><b>Captain&apos;s chart · Read-only expedition</b></div>

        {missionStage === "detected" && <motion.button className="treasure-signal golden-signal" onClick={() => openMission("yellow")}
          initial={{ opacity: 0, scale: .92 }} animate={{ opacity: 1, scale: 1 }}>
          <span>✦</span><div><small>NEW SIGNAL DETECTED</small><b>WETH / USDC · Golden Cove</b></div><em>INVESTIGATE</em>
        </motion.button>}
        {missionStage === "detected" && <motion.button className="treasure-signal storm-signal" onClick={() => openMission("red")}
          initial={{ opacity: 0, scale: .92 }} animate={{ opacity: 1, scale: 1 }}>
          <span>ϟ</span><div><small>RISK CONDITION CHANGED</small><b>WETH / USDC · Storm Reef</b></div><em>INSPECT</em>
        </motion.button>}

        <AnimatePresence>{focus && <motion.div className={`island-tooltip ${focus}`} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}>
          <small>{info[focus][1].toUpperCase()} · {info[focus][0].toUpperCase()}</small>
          <b>{byRisk(focus).length} positions</b><strong>{usd(value(focus))}</strong>
          <span>{focus === "yellow" ? "An opportunity signal is available" : focus === "red" ? "A simulated volatility condition changed" : selected === focus ? "Island selected" : "Click to sail closer"}</span>
        </motion.div>}</AnimatePresence>
      </div>

      <AnimatePresence>{selected && <motion.aside className="position-drawer" initial={{ x: 340 }} animate={{ x: 0 }} exit={{ x: 340 }}>
        <button className="drawer-close" onClick={() => setSelected(null)} aria-label="Close"><Icon name="close" /></button>
        <small>{info[selected][1].toUpperCase()}</small><h2>{selected === "yellow" ? "Opportunity Investigation" : selected === "red" ? "Risk Investigation" : info[selected][1]}</h2>

        {(selected === "yellow" || selected === "red") && <MissionPanel key={activeMission.id} mission={activeMission} stage={missionStage === "detected" ? "evidence" : missionStage} setStage={setMissionStage} onRecord={saveRecord} />}

        <p>{byRisk(selected).length} positions · {usd(value(selected))}</p>
        <div className="drawer-list">{byRisk(selected).map((position) => <Link href={`/pool/${position.id}`} key={position.id}>
          <span className={`coin ${position.riskLevel}`}>{position.token0[0]}</span>
          <b>{position.pair}<small>{position.protocol}</small></b>
          <strong>{usd(position.valueUsd)}<small>{pct(position.apr)} APR</small></strong>
        </Link>)}</div>
        <Link className="primary-button" href={`/island/${selected}`}>Explore {info[selected][1]} <Icon name="arrow" /></Link>
      </motion.aside>}</AnimatePresence>
    </section>

    <section className="portfolio-bar">
      <div className="score"><span>★</span><p><small>CAPTAIN&apos;S RENOWN</small><b>8,450</b><em>Top 12%</em></p></div>
      <div className="metric"><small>Treasure aboard</small><b>{usd(total)}</b><span>Total portfolio value</span></div>
      <div className="metric"><small>Treasure collected</small><b>{usd(fees)}</b><span>Observed fees</span></div>
      <div className="metric"><small>Fleet yield</small><b>{pct(averageApr)}</b><span>Value-weighted APR</span></div>
      <div className="metric"><small>Range health</small><b>{positions.filter((position) => position.inRange).length} / {positions.length}</b><span>Positions active</span></div>
      <div className="distribution"><small>WATERS BY RISK</small>{(["green", "yellow", "red"] as RiskLevel[]).map((risk) => <div key={risk}><i className={risk} /><span>{risk}</span><b style={{ width: `${value(risk) / total * 100}%` }} /></div>)}</div>
    </section>
  </div>;
}
