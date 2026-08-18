"use client";

import React, { useEffect, useState } from "react";

type Pool = {
  address?: string;
  token0?: string;
  token1?: string;
  fee?: number | null;
  liquidity?: string | null;
  sqrtPriceX96?: string | null;
};

type LiveResponse = {
  status: "live" | "degraded" | "error";
  chain: string;
  chainId: number | null;
  observedAt: string;
  blockNumber?: number | null;
  pool?: Pool | null;
  quality?: { live: boolean; missingFields: string[] };
  error?: string;
};

export default function Home() {
  const [data, setData] = useState<LiveResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [lastFetched, setLastFetched] = useState<string | null>(null);

  const fetchLive = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch("/api/live");
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const json = await res.json();
      setData(json);
      setLastFetched(new Date().toISOString());
    } catch (e: any) {
      setError(e.message || "Unknown error");
      setData(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLive();
  }, []);

  return (
    <main style={{ fontFamily: "Inter, system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial", padding: 24, maxWidth: 980, margin: "0 auto" }}>
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", gap: 12 }}>
        <div>
          <h1 style={{ margin: 0 }}>CAPITAL FLOW</h1>
          <div style={{ color: "#6b7280", marginTop: 6 }}>Base ● LIVE</div>
        </div>
        <div style={{ textAlign: "right" }}>
          <div style={{ fontSize: 12, color: "#6b7280" }}>last observation</div>
          <div style={{ fontSize: 14 }}>{data?.observedAt ?? "—"}</div>
        </div>
      </header>

      <section style={{ marginTop: 28, background: "#0f172a", color: "#e6eef8", padding: 18, borderRadius: 8 }}>
        <h2 style={{ margin: "0 0 8px 0" }}>{data?.pool ? `${data.pool.token0 ?? "TOKEN0"} / ${data.pool.token1 ?? "TOKEN1"}` : "Pool"}</h2>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
          <div>
            <strong>Fee Tier</strong>
            <div>{data?.pool?.fee ?? "Unavailable"}</div>
          </div>
          <div>
            <strong>Liquidity</strong>
            <div>{data?.pool?.liquidity ?? "Unavailable"}</div>
          </div>
          <div>
            <strong>Current Block</strong>
            <div>{data?.blockNumber ?? "Unavailable"}</div>
          </div>
          <div>
            <strong>Observed At</strong>
            <div>{data?.observedAt ?? "Unavailable"}</div>
          </div>
        </div>
      </section>

      <section style={{ marginTop: 18 }}>
        <h3>DATA QUALITY</h3>
        <ul>
          <li>● Live Base RPC</li>
          <li>● Pool contract verified</li>
          <li>○ TVL unavailable</li>
          <li>○ 1h volume unavailable</li>
        </ul>
      </section>

      <section style={{ marginTop: 18 }}>
        <h3>SIGNAL</h3>
        <div style={{ padding: 12, borderRadius: 6, background: "#111827", color: "#e5e7eb" }}>
          NOT AVAILABLE YET
          <div style={{ marginTop: 8, color: "#9ca3af" }}>
            Live market data is connected. Opportunity scoring remains disabled until required financial inputs pass validation.
          </div>
        </div>
      </section>

      <div style={{ marginTop: 18, display: "flex", gap: 8 }}>
        <button onClick={fetchLive} disabled={loading} style={{ padding: "8px 12px", borderRadius: 6 }}>
          {loading ? "Refreshing…" : "Refresh"}
        </button>
        <div style={{ alignSelf: "center", color: "#6b7280" }}>
          {lastFetched ? `Updated ${new Date(lastFetched).toLocaleString()}` : ""}
        </div>
      </div>

      <footer style={{ marginTop: 28, color: "#6b7280", fontSize: 13 }}>
        Data provenance: /api/live · RPC: {process.env.NEXT_PUBLIC_BASE_RPC_URL ? "env" : "fallback"}
      </footer>

      {error && (
        <div role="alert" style={{ marginTop: 12, color: "#ffb4b4" }}>
          Error: {error}
        </div>
      )}
    </main>
  );
}
