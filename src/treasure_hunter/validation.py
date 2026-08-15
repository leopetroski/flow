"""Migrated, read-only Treasure Hunter logic."""

from __future__ import annotations

import json
from typing import List, Optional

import requests

from .uniswap_v3 import PoolResult

def graph_endpoint(api_key: str, subgraph_id: str) -> str:
    return f"https://gateway.thegraph.com/api/{api_key}/subgraphs/id/{subgraph_id}"


def graph_query(endpoint: str, query: str, timeout: int = 30) -> dict:
    r = requests.post(endpoint, json={"query": query}, timeout=timeout)
    r.raise_for_status()
    payload = r.json()
    if payload.get("errors"):
        raise RuntimeError("GraphQL error: " + json.dumps(payload["errors"])[:900])
    return payload["data"]


def graph_pool_snapshot(
    endpoint: str,
    pool: str,
    start_block: int,
    end_block: int,
) -> dict:
    """
    Query the same pool at the exact start/end blocks used by the raw-RPC sensor.
    Cumulative volumeUSD/feesUSD deltas form the independent indexed window.
    """
    q = f"""
    {{
      meta: _meta {{
        block {{ number }}
        hasIndexingErrors
      }}
      start: pool(id: "{pool.lower()}", block: {{ number: {start_block} }}) {{
        id
        feeTier
        totalValueLockedUSD
        volumeUSD
        feesUSD
        sqrtPrice
        liquidity
      }}
      end: pool(id: "{pool.lower()}", block: {{ number: {end_block} }}) {{
        id
        feeTier
        totalValueLockedUSD
        volumeUSD
        feesUSD
        sqrtPrice
        liquidity
      }}
    }}
    """
    d = graph_query(endpoint, q)
    if not d.get("start") or not d.get("end"):
        raise RuntimeError("Indexed pool snapshot missing at requested block(s).")

    s = d["start"]
    e = d["end"]
    return {
        "indexed_head": int(d["meta"]["block"]["number"]) if d.get("meta") else None,
        "has_indexing_errors": bool(d["meta"].get("hasIndexingErrors")) if d.get("meta") else None,
        "tvl_end_usd": float(e["totalValueLockedUSD"]),
        "volume_window_usd": max(0.0, float(e["volumeUSD"]) - float(s["volumeUSD"])),
        "fees_window_usd": max(0.0, float(e["feesUSD"]) - float(s["feesUSD"])),
        "fee_tier": int(e["feeTier"]),
    }


def pct_diff(a: Optional[float], b: Optional[float]) -> Optional[float]:
    if a is None or b is None or b == 0:
        return None
    return abs(a - b) / abs(b) * 100.0


def apply_graph_validation(
    results: List[PoolResult],
    api_key: Optional[str],
    cfg: dict,
) -> None:
    """
    Validation hard gate:
      Base raw RPC = primary sensor
      The Graph indexed Uniswap V3 Base = independent sensor

    Compare the exact same pool at the same block window.
    """
    if not api_key:
        for r in results:
            r.validation = "GRAPH_KEY_MISSING"
        return

    endpoint = graph_endpoint(api_key, cfg["graph_subgraph_id"])

    for r in results:
        if r.snapshot_block is None or r.window_start_block is None:
            r.validation = "BLOCK_METADATA_MISSING"
            continue
        try:
            g = graph_pool_snapshot(
                endpoint,
                r.pool,
                int(r.window_start_block),
                int(r.snapshot_block),
            )
            r.graph_tvl_usd = g["tvl_end_usd"]
            r.graph_volume_window_usd = g["volume_window_usd"]
            r.validation_tvl_diff_pct = pct_diff(r.tvl_usd, r.graph_tvl_usd)
            r.validation_volume_diff_pct = pct_diff(r.volume_recent_usd, r.graph_volume_window_usd)

            if g.get("has_indexing_errors"):
                r.validation = "FAIL_INDEXING_ERROR"
                continue
            if g.get("indexed_head") is not None and g["indexed_head"] < int(r.snapshot_block):
                r.validation = "FAIL_INDEX_LAG"
                continue

            tvl_d = r.validation_tvl_diff_pct
            vol_d = r.validation_volume_diff_pct

            pass_tvl = float(cfg["graph_tvl_pass_pct"])
            warn_tvl = float(cfg["graph_tvl_warn_pct"])
            pass_vol = float(cfg["graph_volume_pass_pct"])
            warn_vol = float(cfg["graph_volume_warn_pct"])

            if tvl_d is None or vol_d is None:
                r.validation = "WARN_INCOMPLETE"
            elif tvl_d <= pass_tvl and vol_d <= pass_vol:
                r.validation = "PASS"
            elif tvl_d <= warn_tvl and vol_d <= warn_vol:
                r.validation = "WARN"
            else:
                r.validation = "FAIL"
        except Exception as e:
            r.validation = "GRAPH_ERROR"
            r.light_reason = (r.light_reason + f"; Graph validation error: {str(e)[:120]}").strip("; ")


