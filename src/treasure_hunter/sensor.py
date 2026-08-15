"""Migrated, read-only Treasure Hunter logic."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import List, Optional

from .base_rpc import Rpc, block_at_or_after, block_timestamp, hex_int
from .uniswap_v3 import *

def load_revert_refs(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Could not load reference file {path}: {exc}") from exc


def validate_manual_reference(result: PoolResult, refs: dict, tolerance_pass_pct: float, tolerance_warn_pct: float) -> str:
    """
    Revert currently has rich visual metrics, but V0 does not depend on an undocumented
    private API. If the user pastes Revert TVL in revert_reference.json, compare it.
    """
    ref = refs.get(result.pool.lower()) or refs.get(result.pair)
    if not ref:
        return "NO_REVERT_REFERENCE"
    ref_tvl = ref.get("tvl_usd")
    if not ref_tvl or not result.tvl_usd:
        return "REFERENCE_INCOMPLETE"
    diff = abs(result.tvl_usd - ref_tvl) / ref_tvl * 100.0
    if diff <= tolerance_pass_pct:
        return f"PASS ({diff:.2f}% TVL diff)"
    if diff <= tolerance_warn_pct:
        return f"WARN ({diff:.2f}% TVL diff)"
    return f"FAIL ({diff:.2f}% TVL diff)"


def analyze_pool(rpc: Rpc, candidate: PoolCandidate, cfg: dict, refs: dict) -> Optional[PoolResult]:
    pool = candidate.pool or factory_get_pool(rpc, candidate.token_a.address, candidate.token_b.address, candidate.fee)
    if not pool:
        return None

    # Freeze one Base block for all state/TVL calculations in this snapshot.
    latest = rpc.latest_block()
    snapshot_tag = hex_int(latest)

    st = pool_state(rpc, pool, snapshot_tag)
    addr_to_token = {
        candidate.token_a.address.lower(): candidate.token_a,
        candidate.token_b.address.lower(): candidate.token_b,
    }
    try:
        t0 = addr_to_token[st["token0"].lower()]
        t1 = addr_to_token[st["token1"].lower()]
    except KeyError:
        raise RuntimeError(f"Pool {pool} tokens do not match configured pair")

    current_price = price_token1_per_token0(st["sqrtPriceX96"], t0.decimals, t1.decimals)
    tvl = pool_tvl_usd(rpc, pool, t0, t1, current_price, snapshot_tag)

    latest_ts = block_timestamp(rpc, latest)

    lookback_min = int(cfg["lookback_minutes"])
    lookback_start_ts = latest_ts - lookback_min * 60
    from_block = block_at_or_after(rpc, lookback_start_ts, latest, int(cfg["max_getlogs_blocks"]))
    swaps = get_swaps(rpc, pool, from_block, latest, t0, t1)

    recent_min = int(cfg["fee_window_minutes"])
    prev_min = recent_min
    recent_start_block = block_at_or_after(rpc, latest_ts - recent_min * 60, latest, int(cfg["max_getlogs_blocks"]))
    prev_start_block = block_at_or_after(rpc, latest_ts - (recent_min + prev_min) * 60, latest, int(cfg["max_getlogs_blocks"]))
    prev_end_block = max(prev_start_block, recent_start_block - 1)

    vol_recent = usdc_volume(swaps, t0, t1, recent_start_block, latest)
    vol_prev = usdc_volume(swaps, t0, t1, prev_start_block, prev_end_block)

    fee_recent = gross_fee_estimate_usd(vol_recent, st["fee"])
    fee_prev = gross_fee_estimate_usd(vol_prev, st["fee"])

    fv_recent = fee_velocity_per_1000(fee_recent, tvl, recent_min)
    fv_prev = fee_velocity_per_1000(fee_prev, tvl, prev_min)
    accel = acceleration_pct(fv_recent, fv_prev)
    momentum_state, momentum_ratio, velocity_delta = fee_momentum_state(fv_recent, fv_prev)

    range_width = float(cfg["decision_range_width_pct"])
    rs = range_stability(swaps, current_price, range_width, from_block, latest, float(cfg["base_block_time_sec"]))
    vol_proxy = realized_volatility_pct(swaps, from_block, latest)

    vol_tvl = None
    if tvl and tvl > 0:
        vol_tvl = vol_recent / tvl * 100.0

    result = PoolResult(
        pair=candidate.pair,
        pool=pool.lower(),
        fee_tier_pct=st["fee"] / 10_000.0,
        price=current_price,
        tvl_usd=tvl,
        volume_recent_usd=vol_recent,
        gross_fee_recent_usd=fee_recent,
        fee_velocity_per_1000_10m=fv_recent,
        fee_acceleration_pct=accel,
        fee_momentum_state=momentum_state,
        fee_momentum_ratio=momentum_ratio,
        fee_velocity_delta=velocity_delta,
        volume_tvl_pct_recent=vol_tvl,
        volatility_proxy_pct=vol_proxy,
        range_width_pct=range_width,
        in_range_pct=rs["in_range_pct"],
        range_crossings=rs["crossings"],
        avg_in_range_min=rs["avg_in_range_sec"] / 60.0,
        range_stability_score=rs["stability_score"],
        gas_price_gwei=rpc.gas_price_wei() / 1e9,
        snapshot_block=latest,
        window_start_block=recent_start_block,
    )
    result.validation = "PENDING_GRAPH"
    return result


def assign_opportunity_scores(results: List[PoolResult], cfg: dict) -> None:
    """
    V0.4 screening controller.

    This is NOT a trade recommendation engine.
    It ranks pool-level fee activity and range stability so a human can decide
    what deserves review.

    Hard gates can prevent GREEN regardless of score.
    """
    if len(results) < 3:
        for r in results:
            r.opportunity_score = None
            r.label = "SENSOR_ONLY"
            r.light = "YELLOW"
            r.light_reason = "Need >=3 eligible pools for comparison."
        return

    fee_scores = relative_scores([r.fee_velocity_per_1000_10m for r in results], True)
    activity_scores = relative_scores([r.volume_tvl_pct_recent for r in results], True)

    momentum_map = {
        "SURGING": 100.0,
        "NEW_BURST": 85.0,
        "RISING": 70.0,
        "STABLE": 50.0,
        "FALLING": 25.0,
        "FALLING_FAST": 5.0,
        "LOW_ACTIVITY": 0.0,
        "NO_DATA": 0.0,
    }

    w = cfg["score_weights"]

    for i, r in enumerate(results):
        momentum_score = momentum_map.get(r.fee_momentum_state, 0.0)

        score = (
            float(w["fee_velocity"]) * fee_scores[i]
            + float(w["fee_acceleration"]) * momentum_score
            + float(w["range_stability"]) * r.range_stability_score
            + float(w["activity"]) * activity_scores[i]
        )

        # External validation FAIL is a hard quality penalty.
        if r.validation.startswith("FAIL"):
            score *= 0.20

        r.opportunity_score = clamp(score)
        r.suggested_low = r.price * (1 - r.range_width_pct / 100.0)
        r.suggested_high = r.price * (1 + r.range_width_pct / 100.0)

        # -------- Hard gates --------
        hard_red = []
        yellow_flags = []

        if r.tvl_usd is None or r.tvl_usd < float(cfg["min_tvl_usd"]):
            hard_red.append("TVL below minimum")
        if r.fee_momentum_state in ("FALLING_FAST", "LOW_ACTIVITY", "NO_DATA"):
            hard_red.append("fee momentum weak")
        if r.in_range_pct < float(cfg["min_green_in_range_pct"]) / 2:
            hard_red.append("range unstable")
        if r.validation.startswith("FAIL"):
            hard_red.append("indexed validation failed")

        if r.in_range_pct < float(cfg["min_green_in_range_pct"]):
            yellow_flags.append("range stability below GREEN gate")
        if r.range_crossings > int(cfg["max_green_crossings"]):
            yellow_flags.append("too many range crossings")
        if r.fee_momentum_state not in ("SURGING", "NEW_BURST", "RISING", "STABLE"):
            yellow_flags.append("momentum not constructive")
        if r.validation in ("GRAPH_KEY_MISSING", "GRAPH_ERROR", "WAIT_INDEX_LAG", "WARN_INCOMPLETE", "WARN"):
            yellow_flags.append("indexed validation not PASS")

        # -------- Light --------
        if hard_red:
            r.light = "RED"
            r.light_reason = "; ".join(hard_red)
            r.label = "WEAK"
        elif (
            r.opportunity_score >= float(cfg["green_score"])
            and not yellow_flags
        ):
            r.light = "GREEN"
            r.light_reason = "Strong relative fee activity + stable range + gates passed."
            r.label = "STRONG"
        else:
            r.light = "YELLOW"
            reasons = yellow_flags or ["mixed signal"]
            r.light_reason = "; ".join(reasons)
            r.label = "WATCH"


def load_config(path: Path) -> dict:
    cfg = json.loads(path.read_text())
    return cfg


def token_from_cfg(cfg: dict, symbol: str) -> Token:
    t = cfg["tokens"][symbol]
    return Token(symbol=symbol, address=t["address"], decimals=int(t["decimals"]))


def build_candidates(cfg: dict) -> List[PoolCandidate]:
    out = []
    for row in cfg["pairs"]:
        ta = token_from_cfg(cfg, row["token_a"])
        tb = token_from_cfg(cfg, row["token_b"])
        for fee in row["fee_tiers"]:
            out.append(PoolCandidate(
                pair=f"{ta.symbol}/{tb.symbol}",
                fee=int(fee),
                token_a=ta,
                token_b=tb,
            ))
    return out


