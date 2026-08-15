#!/usr/bin/env python3
"""
Pirate Hunter V0.5.3 - TVL Proof

Purpose:
Find WHY Base raw TVL and The Graph totalValueLockedUSD differ.

No wallet. No private key. No transaction.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
from typing import Optional, Dict, Any

def project_root() -> Path:
    return Path(__file__).resolve().parents[2]

def default_config_path() -> Path:
    return project_root() / 'config' / 'config.example.json'

def default_reports_path() -> Path:
    return project_root() / 'reports'


import requests
from . import api as radar


def pct_diff(a: Optional[float], b: Optional[float]) -> Optional[float]:
    if a is None or b is None or b == 0:
        return None
    return abs(a - b) / abs(b) * 100.0


def fnum(x: Optional[float], d: int = 6) -> str:
    if x is None:
        return "n/a"
    return f"{x:,.{d}f}"


def fpct(x: Optional[float]) -> str:
    if x is None:
        return "n/a"
    return f"{x:.4f}%"


def graph_query(endpoint: str, query: str) -> dict:
    r = requests.post(endpoint, json={"query": query}, timeout=30)
    r.raise_for_status()
    payload = r.json()
    if payload.get("errors"):
        raise RuntimeError(json.dumps(payload["errors"])[:1000])
    return payload["data"]


def graph_exact_pool(endpoint: str, pool: str, block: int) -> dict:
    q = f"""
    {{
      _meta {{
        block {{ number }}
        hasIndexingErrors
      }}
      pool(id: "{pool.lower()}", block: {{ number: {block} }}) {{
        id
        feeTier
        liquidity
        sqrtPrice
        totalValueLockedToken0
        totalValueLockedToken1
        totalValueLockedUSD
        volumeUSD
        token0 {{ id symbol decimals }}
        token1 {{ id symbol decimals }}
      }}
    }}
    """
    d = graph_query(endpoint, q)
    if not d.get("pool"):
        raise RuntimeError("Historical pool snapshot not returned by The Graph.")
    return d


def protocol_fees(rpc: radar.Rpc, pool: str, block_tag: str) -> tuple[int, int]:
    raw = rpc.eth_call(pool, rpc.selector("protocolFees()"), block_tag)
    return int(radar.word(raw, 0), 16), int(radar.word(raw, 1), 16)


def load_latest_best() -> dict:
    p = default_reports_path() / "latest_results.json"
    if not p.exists():
        raise RuntimeError("Run radar.py --once first.")
    payload = json.loads(p.read_text())
    rows = payload.get("results", [])
    if not rows:
        raise RuntimeError("No radar results available.")
    rows = [r for r in rows if r.get("snapshot_block") is not None]
    if not rows:
        raise RuntimeError("No result has snapshot_block.")
    rows.sort(key=lambda r: (r.get("opportunity_score") or 0), reverse=True)
    return rows[0]


def token_cfg(cfg: dict, address: str) -> dict:
    for symbol, row in cfg["tokens"].items():
        if row["address"].lower() == address.lower():
            return {
                "symbol": symbol,
                "address": row["address"],
                "decimals": int(row["decimals"]),
            }
    raise RuntimeError(f"Token {address} not found in config.")


def main():
    cfg = json.loads(default_config_path().read_text())
    best = load_latest_best()

    api_key = os.environ.get("GRAPH_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GRAPH_API_KEY not loaded in environment.")

    rpc_url = cfg.get("rpc_urls", [None])[0]
    rpc = radar.Rpc(rpc_url, timeout=int(cfg["rpc_timeout_sec"]))

    pool = best["pool"]
    block = int(best["snapshot_block"])
    block_tag = radar.hex_int(block)

    # Exact Base state
    st = radar.pool_state(rpc, pool, block_tag)
    t0 = token_cfg(cfg, st["token0"])
    t1 = token_cfg(cfg, st["token1"])

    raw0 = radar.erc20_balance_of(rpc, t0["address"], pool, block_tag) / (10 ** t0["decimals"])
    raw1 = radar.erc20_balance_of(rpc, t1["address"], pool, block_tag) / (10 ** t1["decimals"])

    pf0_raw, pf1_raw = protocol_fees(rpc, pool, block_tag)
    pf0 = pf0_raw / (10 ** t0["decimals"])
    pf1 = pf1_raw / (10 ** t1["decimals"])

    adj0 = max(0.0, raw0 - pf0)
    adj1 = max(0.0, raw1 - pf1)

    spot_1_per_0 = radar.price_token1_per_token0(
        st["sqrtPriceX96"], t0["decimals"], t1["decimals"]
    )

    # Normalize to WETH USD using USDC ~= $1 for this diagnostic.
    if t0["symbol"].upper() == "WETH" and t1["symbol"].upper() == "USDC":
        base_weth = raw0
        base_usdc = raw1
        adj_weth = adj0
        adj_usdc = adj1
        protocol_weth = pf0
        protocol_usdc = pf1
        base_spot_weth_usd = spot_1_per_0
    elif t1["symbol"].upper() == "WETH" and t0["symbol"].upper() == "USDC":
        base_weth = raw1
        base_usdc = raw0
        adj_weth = adj1
        adj_usdc = adj0
        protocol_weth = pf1
        protocol_usdc = pf0
        base_spot_weth_usd = 1.0 / spot_1_per_0
    else:
        raise RuntimeError("TVL Proof V0.5.3 currently requires WETH/USDC.")

    base_raw_tvl_spot = base_usdc + base_weth * base_spot_weth_usd
    base_adj_tvl_spot = adj_usdc + adj_weth * base_spot_weth_usd

    # Exact Graph state at identical block
    endpoint = (
        f"https://gateway.thegraph.com/api/{api_key}"
        f"/subgraphs/id/{cfg['graph_subgraph_id']}"
    )
    gd = graph_exact_pool(endpoint, pool, block)
    gp = gd["pool"]
    indexed_head = int(gd["_meta"]["block"]["number"])

    g0 = float(gp["totalValueLockedToken0"])
    g1 = float(gp["totalValueLockedToken1"])
    graph_tvl_usd = float(gp["totalValueLockedUSD"])

    if gp["token0"]["symbol"].upper() == "WETH":
        graph_weth, graph_usdc = g0, g1
    else:
        graph_weth, graph_usdc = g1, g0

    graph_quantities_at_base_spot = graph_usdc + graph_weth * base_spot_weth_usd

    # Implied WETH/USD embedded in Graph TVL, assuming USDC ~ $1.
    graph_implied_weth_usd = None
    if graph_weth > 0:
        graph_implied_weth_usd = max(0.0, (graph_tvl_usd - graph_usdc) / graph_weth)

    # Differences
    d_raw_weth = pct_diff(base_weth, graph_weth)
    d_adj_weth = pct_diff(adj_weth, graph_weth)
    d_raw_usdc = pct_diff(base_usdc, graph_usdc)
    d_adj_usdc = pct_diff(adj_usdc, graph_usdc)

    d_raw_tvl = pct_diff(base_raw_tvl_spot, graph_tvl_usd)
    d_adj_tvl = pct_diff(base_adj_tvl_spot, graph_tvl_usd)

    # Removes USD methodology from the comparison: quantities only, same Base spot.
    d_same_price_raw = pct_diff(base_raw_tvl_spot, graph_quantities_at_base_spot)
    d_same_price_adj = pct_diff(base_adj_tvl_spot, graph_quantities_at_base_spot)

    d_price = pct_diff(base_spot_weth_usd, graph_implied_weth_usd)

    # Root-cause heuristic.
    raw_qty_max = max(d_raw_weth or 0, d_raw_usdc or 0)
    adj_qty_max = max(d_adj_weth or 0, d_adj_usdc or 0)

    if raw_qty_max <= 0.50 and (d_price or 0) >= 1.0:
        root = "USD PRICING METHODOLOGY"
        verdict = "PASS_ACCOUNTING"
    elif adj_qty_max <= 0.50 and raw_qty_max > adj_qty_max:
        root = "PROTOCOL-FEE TREATMENT"
        verdict = "PASS_AFTER_PROTOCOL_ADJUSTMENT"
    elif raw_qty_max <= 0.50:
        root = "SMALL VALUATION / ROUNDING DIFFERENCE"
        verdict = "PASS_ACCOUNTING"
    elif min(raw_qty_max, adj_qty_max) <= 1.0:
        root = "LIKELY PROTOCOL-FEE OR INDEX ACCOUNTING TREATMENT"
        verdict = "WARN"
    else:
        root = "TOKEN QUANTITY / INDEXING DIFFERENCE"
        verdict = "INVESTIGATE"

    print("=" * 72)
    print("PIRATE HUNTER | TVL PROOF V0.5.3")
    print(f"Pool: {best['pair']} {best['fee_tier_pct']:.2f}%")
    print(f"Pool address: {pool}")
    print(f"Exact Base block: {block}")
    print(f"Graph indexed head: {indexed_head}")
    print()
    print("TOKEN QUANTITIES @ SAME BLOCK")
    print(f"WETH Base raw:      {fnum(base_weth)}")
    print(f"WETH Base adjusted: {fnum(adj_weth)}")
    print(f"WETH Graph:         {fnum(graph_weth)}")
    print(f"WETH diff raw:      {fpct(d_raw_weth)}")
    print(f"WETH diff adjusted: {fpct(d_adj_weth)}")
    print()
    print(f"USDC Base raw:      {fnum(base_usdc, 2)}")
    print(f"USDC Base adjusted: {fnum(adj_usdc, 2)}")
    print(f"USDC Graph:         {fnum(graph_usdc, 2)}")
    print(f"USDC diff raw:      {fpct(d_raw_usdc)}")
    print(f"USDC diff adjusted: {fpct(d_adj_usdc)}")
    print()
    print("PROTOCOL FEES @ SAME BLOCK")
    print(f"WETH protocol fee:  {fnum(protocol_weth)}")
    print(f"USDC protocol fee:  {fnum(protocol_usdc, 2)}")
    print()
    print("PRICE TEST")
    print(f"Base pool spot WETH/USD:  ${fnum(base_spot_weth_usd, 2)}")
    print(f"Graph implied WETH/USD:   ${fnum(graph_implied_weth_usd, 2)}")
    print(f"Price-method diff:        {fpct(d_price)}")
    print()
    print("TVL TEST")
    print(f"Base raw @ Base spot:       ${fnum(base_raw_tvl_spot, 2)}")
    print(f"Base adjusted @ Base spot:  ${fnum(base_adj_tvl_spot, 2)}")
    print(f"Graph quantities @ Base spot:${fnum(graph_quantities_at_base_spot, 2)}")
    print(f"Graph reported TVL USD:     ${fnum(graph_tvl_usd, 2)}")
    print()
    print(f"Raw TVL -> Graph TVL diff:       {fpct(d_raw_tvl)}")
    print(f"Adjusted TVL -> Graph TVL diff:  {fpct(d_adj_tvl)}")
    print(f"Same-price RAW quantity diff:    {fpct(d_same_price_raw)}")
    print(f"Same-price ADJ quantity diff:    {fpct(d_same_price_adj)}")
    print()
    print(f"ROOT CAUSE: {root}")
    print(f"VERDICT: {verdict}")
    print("=" * 72)

    proof = {
        "pool": pool,
        "block": block,
        "graph_indexed_head": indexed_head,
        "base_weth_raw": base_weth,
        "base_weth_adjusted": adj_weth,
        "graph_weth": graph_weth,
        "base_usdc_raw": base_usdc,
        "base_usdc_adjusted": adj_usdc,
        "graph_usdc": graph_usdc,
        "protocol_weth": protocol_weth,
        "protocol_usdc": protocol_usdc,
        "base_spot_weth_usd": base_spot_weth_usd,
        "graph_implied_weth_usd": graph_implied_weth_usd,
        "base_raw_tvl_spot": base_raw_tvl_spot,
        "base_adjusted_tvl_spot": base_adj_tvl_spot,
        "graph_quantities_at_base_spot": graph_quantities_at_base_spot,
        "graph_tvl_usd": graph_tvl_usd,
        "diffs": {
            "weth_raw_pct": d_raw_weth,
            "weth_adjusted_pct": d_adj_weth,
            "usdc_raw_pct": d_raw_usdc,
            "usdc_adjusted_pct": d_adj_usdc,
            "price_method_pct": d_price,
            "raw_tvl_to_graph_pct": d_raw_tvl,
            "adjusted_tvl_to_graph_pct": d_adj_tvl,
            "same_price_raw_pct": d_same_price_raw,
            "same_price_adjusted_pct": d_same_price_adj,
        },
        "root_cause": root,
        "verdict": verdict,
    }
    default_reports_path().mkdir(parents=True, exist_ok=True)
    (default_reports_path() / "tvl_proof.json").write_text(json.dumps(proof, indent=2))


if __name__ == "__main__":
    main()
