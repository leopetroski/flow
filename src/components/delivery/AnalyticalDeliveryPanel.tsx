"use client";

import Link from "next/link";
import { useM16Delivery } from "../../lib/m16-store";
import { AnalyticalScenario } from "../../types/m16-delivery";

const scenarios: AnalyticalScenario[] = ["BALANCED_INVENTORY", "USDC_ROUND_TRIP"];

export function AnalyticalDeliveryPanel() {
  const { presentations } = useM16Delivery();
  return <section className="m16-delivery" aria-label="Supplied analytical snapshot">
    <div className="m16-heading"><div><small>SUPPLIED M15 SNAPSHOT · READ ONLY</small><b>Analytical delivery state</b></div><Link href="/notifications">Local notification history</Link></div>
    <div className="m16-scenarios">{scenarios.map((scenario) => { const model = presentations[scenario]; return <article className={`m16-state ${model.trafficLight.toLowerCase()}`} key={scenario}>
      <span className="m16-light" aria-label={model.trafficLight}>{model.trafficLight}</span>
      <div><small>{scenario.replaceAll("_", " ")}</small><b>{model.meaning}</b><p>{model.reasons[0]}</p></div>
      <dl><div><dt>Freshness</dt><dd>{model.freshness}</dd></div><div><dt>Evidence</dt><dd>{model.evidenceQuality}</dd></div><div><dt>Reconciles</dt><dd>{model.reconciliationState}</dd></div></dl>
    </article>; })}</div>
    <footer><b>GREEN != CAPITAL AUTHORIZATION</b><span>CAPITAL SIGNAL = NOT READY FOR CAPITAL ACTION</span></footer>
  </section>;
}

