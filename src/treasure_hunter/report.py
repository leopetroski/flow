"""Migrated, read-only Treasure Hunter logic."""

from __future__ import annotations

import json
import math
from dataclasses import asdict
from pathlib import Path
from typing import List, Optional

from .base_rpc import now_iso
from .uniswap_v3 import PoolResult

def fmt_usd(x: Optional[float]) -> str:
    if x is None or math.isnan(x):
        return "n/a"
    if abs(x) >= 1_000_000:
        return f"${x/1_000_000:,.2f}M"
    if abs(x) >= 1_000:
        return f"${x/1_000:,.1f}k"
    return f"${x:,.2f}"


def fmt_pct(x: Optional[float], digits: int = 1) -> str:
    if x is None or math.isnan(x):
        return "n/a"
    return f"{x:+.{digits}f}%"


def build_text_message(results: List[PoolResult], cfg: dict) -> str:
    if not results:
        return (
            "LP GUARDIAN | RED\n"
            "No eligible pool data.\n"
            "ACTION: NO REVIEW."
        )

    if len(results) < 3:
        r = results[0]
        fv = "n/a" if r.fee_velocity_per_1000_10m is None else f"${r.fee_velocity_per_1000_10m:.4f}"
        return "\n".join([
            "LP GUARDIAN | YELLOW",
            "Comparison set incomplete.",
            f"Live: {r.pair} {r.fee_tier_pct:.2f}%",
            f"FeeVel: {fv}/$1k/10m",
            f"Momentum: {r.fee_momentum_state}",
            f"Range stable: {r.in_range_pct:.0f}%",
            "ACTION: WAIT FOR >=3 POOLS."
        ])

    ranked = sorted(
        results,
        key=lambda x: (x.opportunity_score or 0.0),
        reverse=True
    )
    best = ranked[0]

    def fv(x: PoolResult) -> str:
        v = x.fee_velocity_per_1000_10m
        return "n/a" if v is None else f"${v:.4f}"

    # Market-level light is the best candidate's screening light.
    lines = [
        f"LP GUARDIAN | {best.light} LIGHT",
        f"Best: {best.pair} {best.fee_tier_pct:.2f}%",
        f"Score: {(best.opportunity_score or 0):.0f}/100",
        "",
        f"TVL: {fmt_usd(best.tvl_usd)}",
        f"FeeVel: {fv(best)}/$1k/10m",
        f"Momentum: {best.fee_momentum_state}",
        f"Activity: {best.volume_tvl_pct_recent:.3f}% TVL/{cfg['fee_window_minutes']}m",
        "",
        f"Range test: +/-{best.range_width_pct:.1f}%",
        f"In range: {best.in_range_pct:.0f}%",
        f"Crossings: {best.range_crossings}/{cfg['lookback_minutes']}m",
        f"Avg stay: {best.avg_in_range_min:.1f}m",
        "",
        f"Range low: {best.suggested_low:.2f}",
        f"Price: {best.price:.2f}",
        f"Range high: {best.suggested_high:.2f}",
        "",
        f"Gas: {best.gas_price_gwei:.4f} gwei",
        f"Validation: {best.validation}",
        f"TVL diff: {('n/a' if best.validation_tvl_diff_pct is None else f'{best.validation_tvl_diff_pct:.2f}%')}",
        f"Volume diff: {('n/a' if best.validation_volume_diff_pct is None else f'{best.validation_volume_diff_pct:.2f}%')}",
        f"Block window: {best.window_start_block} -> {best.snapshot_block}",
        "",
        f"WHY: {best.light_reason}",
    ]

    if best.light == "GREEN":
        lines += [
            "",
            "OPTIONS:",
            "1) REVIEW ENTRY",
            "2) REVIEW WIDER RANGE",
            "3) WAIT 1 CONFIRMATION",
        ]
    elif best.light == "YELLOW":
        lines += [
            "",
            "ACTION: WATCH / REVIEW REASON.",
            "No capital action from V0.4.",
        ]
    else:
        lines += [
            "",
            "ACTION: NO ENTRY REVIEW.",
            "Keep scanning.",
        ]

    lines += ["", "RANKING:"]
    for i, r in enumerate(ranked[:4], 1):
        score = "n/a" if r.opportunity_score is None else f"{r.opportunity_score:.0f}"
        lines.append(
            f"{i}) {r.fee_tier_pct:.2f}% | {r.light} | {score} | FV {fv(r)}"
        )

    lines += [
        "",
        "SCREENING ONLY.",
        "Exact LP capture, IL and full-cycle",
        "cost are NOT validated yet."
    ]
    return "\n".join(lines)


def save_outputs(results: List[PoolResult], message: str, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "latest_message.txt").write_text(message)
    (out_dir / "latest_results.json").write_text(json.dumps({
        "generated_at": now_iso(),
        "results": [asdict(r) for r in results],
    }, indent=2))


