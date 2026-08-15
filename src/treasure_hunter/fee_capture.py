#!/usr/bin/env python3
"""
TREASURE HUNTER V0.6 — $1,000 FEE CAPTURE SIMULATOR

Purpose
-------
For the best WETH/USDC Uniswap V3 pool found by radar.py:

1. Freeze a historical start/end block window.
2. Choose a real, initialized tick range close to the target +/- range.
3. Calculate how much Uniswap V3 liquidity a $1,000 position would represent
   at the start of the window, using the official LiquidityAmounts math.
4. Calculate feeGrowthInside at the exact start and end blocks using the
   official Tick.getFeeGrowthInside logic.
5. Multiply fee-growth delta by hypothetical liquidity to estimate the
   historical fees attributable to a marginal $1,000 position.
6. Print the result.

Safety
------
READ ONLY.
No wallet.
No private key.
No transaction.
No claim of guaranteed future return.

Important model boundary
------------------------
This is a HISTORICAL MARGINAL-LIQUIDITY counterfactual.

Historical feeGrowth was generated without our hypothetical $1,000 position.
So the result is the first-order fee estimate before the tiny self-dilution
our own liquidity would have caused. V0.6 prints that self-impact proxy.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Optional, Dict, Any, Tuple

def project_root() -> Path:
    return Path(__file__).resolve().parents[2]

def default_config_path() -> Path:
    return project_root() / 'config' / 'config.example.json'

def default_reports_path() -> Path:
    return project_root() / 'reports'


from . import api as radar


Q96 = 1 << 96
Q128 = 1 << 128
UINT256 = 1 << 256
MAX_UINT128 = (1 << 128) - 1


# ---------------------------------------------------------------------
# ABI/state helpers
# ---------------------------------------------------------------------

def encode_signed(x: int) -> str:
    if x < 0:
        x = UINT256 + x
    return hex(x)[2:].rjust(64, "0")


def int_word(data_hex: str, idx: int, bits: int = 256, signed: bool = False) -> int:
    w = radar.word(data_hex, idx)
    x = int(w, 16)
    if signed and x >= (1 << (bits - 1)):
        x -= (1 << bits)
    return x


def pool_tick_spacing(rpc: radar.Rpc, pool: str, block_tag: str) -> int:
    raw = rpc.eth_call(pool, rpc.selector("tickSpacing()"), block_tag)
    return int_word(raw, 0, bits=24, signed=True)


def fee_growth_globals(rpc: radar.Rpc, pool: str, block_tag: str) -> Tuple[int, int]:
    g0 = int(radar.word(rpc.eth_call(pool, rpc.selector("feeGrowthGlobal0X128()"), block_tag), 0), 16)
    g1 = int(radar.word(rpc.eth_call(pool, rpc.selector("feeGrowthGlobal1X128()"), block_tag), 0), 16)
    return g0, g1


def tick_state(rpc: radar.Rpc, pool: str, tick: int, block_tag: str) -> dict:
    data = rpc.selector("ticks(int24)") + encode_signed(tick)
    raw = rpc.eth_call(pool, data, block_tag)
    return {
        "liquidityGross": int_word(raw, 0),
        "liquidityNet": int_word(raw, 1, bits=128, signed=True),
        "feeGrowthOutside0X128": int_word(raw, 2),
        "feeGrowthOutside1X128": int_word(raw, 3),
        "initialized": bool(int_word(raw, 7)),
    }


def tick_bitmap_word(rpc: radar.Rpc, pool: str, word_pos: int, block_tag: str) -> int:
    data = rpc.selector("tickBitmap(int16)") + encode_signed(word_pos)
    raw = rpc.eth_call(pool, data, block_tag)
    return int(radar.word(raw, 0), 16)


# ---------------------------------------------------------------------
# Tick bitmap: nearest actual initialized boundaries
# ---------------------------------------------------------------------

def compressed_floor(tick: int, spacing: int) -> int:
    # mathematical floor division, which is what we need for lower search
    return tick // spacing


def compressed_ceil(tick: int, spacing: int) -> int:
    return -((-tick) // spacing)


def nearest_initialized_tick(
    rpc: radar.Rpc,
    pool: str,
    target_tick: int,
    spacing: int,
    block_tag: str,
    direction: str,
    max_words: int = 20,
) -> int:
    """
    Find nearest initialized tick <= target (lower) or >= target (upper)
    by reading Uniswap V3 tickBitmap words directly on-chain.
    """
    if direction == "lower":
        comp = compressed_floor(target_tick, spacing)
        word_pos = comp >> 8
        bit_pos = comp & 255

        for offset in range(max_words):
            wp = word_pos - offset
            wordv = tick_bitmap_word(rpc, pool, wp, block_tag)
            if offset == 0:
                mask = (1 << (bit_pos + 1)) - 1
                masked = wordv & mask
            else:
                masked = wordv
            if masked:
                msb = masked.bit_length() - 1
                compressed = (wp << 8) + msb
                return compressed * spacing
        raise RuntimeError("No initialized lower tick found in scan radius.")

    if direction == "upper":
        comp = compressed_ceil(target_tick, spacing)
        word_pos = comp >> 8
        bit_pos = comp & 255

        for offset in range(max_words):
            wp = word_pos + offset
            wordv = tick_bitmap_word(rpc, pool, wp, block_tag)
            if offset == 0:
                masked = wordv >> bit_pos
                if masked:
                    lsb_rel = (masked & -masked).bit_length() - 1
                    compressed = (wp << 8) + bit_pos + lsb_rel
                    return compressed * spacing
            else:
                if wordv:
                    lsb = (wordv & -wordv).bit_length() - 1
                    compressed = (wp << 8) + lsb
                    return compressed * spacing
        raise RuntimeError("No initialized upper tick found in scan radius.")

    raise ValueError("direction must be lower or upper")


def find_stable_boundary(
    rpc: radar.Rpc,
    pool: str,
    target_tick: int,
    spacing: int,
    start_tag: str,
    end_tag: str,
    direction: str,
    max_words: int,
) -> int:
    """
    Historical feeGrowthInside needs boundary ticks that are initialized in
    both snapshots. If the nearest actual boundary disappears by end block,
    walk outward and try again.
    """
    probe = target_tick
    for _ in range(12):
        t = nearest_initialized_tick(
            rpc, pool, probe, spacing, start_tag, direction, max_words
        )
        if tick_state(rpc, pool, t, start_tag)["initialized"] and tick_state(rpc, pool, t, end_tag)["initialized"]:
            return t
        probe = t - spacing if direction == "lower" else t + spacing
    raise RuntimeError(f"Could not find stable initialized {direction} boundary.")


# ---------------------------------------------------------------------
# Exact Uniswap TickMath.getSqrtRatioAtTick port
# ---------------------------------------------------------------------

def sqrt_ratio_at_tick(tick: int) -> int:
    if tick < -887272 or tick > 887272:
        raise ValueError("tick out of TickMath range")

    abs_tick = -tick if tick < 0 else tick
    ratio = (
        0xfffcb933bd6fad37aa2d162d1a594001
        if abs_tick & 0x1
        else 0x100000000000000000000000000000000
    )

    constants = [
        (0x2, 0xfff97272373d413259a46990580e213a),
        (0x4, 0xfff2e50f5f656932ef12357cf3c7fdcc),
        (0x8, 0xffe5caca7e10e4e61c3624eaa0941cd0),
        (0x10, 0xffcb9843d60f6159c9db58835c926644),
        (0x20, 0xff973b41fa98c081472e6896dfb254c0),
        (0x40, 0xff2ea16466c96a3843ec78b326b52861),
        (0x80, 0xfe5dee046a99a2a811c461f1969c3053),
        (0x100, 0xfcbe86c7900a88aedcffc83b479aa3a4),
        (0x200, 0xf987a7253ac413176f2b074cf7815e54),
        (0x400, 0xf3392b0822b70005940c7a398e4b70f3),
        (0x800, 0xe7159475a2c29b7443b29c7fa6e889d9),
        (0x1000, 0xd097f3bdfd2022b8845ad8f792aa5825),
        (0x2000, 0xa9f746462d870fdf8a65dc1f90e061e5),
        (0x4000, 0x70d869a156d2a1b890bb3df62baf32f7),
        (0x8000, 0x31be135f97d08fd981231505542fcfa6),
        (0x10000, 0x9aa508b5b7a84e1c677de54f3e99bc9),
        (0x20000, 0x5d6af8dedb81196699c329225ee604),
        (0x40000, 0x2216e584f5fa1ea926041bedfe98),
        (0x80000, 0x48a170391f7dc42444e8fa2),
    ]
    for bit, c in constants:
        if abs_tick & bit:
            ratio = (ratio * c) >> 128

    if tick > 0:
        ratio = ((1 << 256) - 1) // ratio

    return (ratio >> 32) + (0 if ratio % (1 << 32) == 0 else 1)


# ---------------------------------------------------------------------
# Official LiquidityAmounts math port
# ---------------------------------------------------------------------

def amount0_for_liquidity(sqrt_a: int, sqrt_b: int, liquidity: int) -> int:
    if sqrt_a > sqrt_b:
        sqrt_a, sqrt_b = sqrt_b, sqrt_a
    return (((liquidity << 96) * (sqrt_b - sqrt_a)) // sqrt_b) // sqrt_a


def amount1_for_liquidity(sqrt_a: int, sqrt_b: int, liquidity: int) -> int:
    if sqrt_a > sqrt_b:
        sqrt_a, sqrt_b = sqrt_b, sqrt_a
    return (liquidity * (sqrt_b - sqrt_a)) // Q96


def amounts_for_liquidity(sqrt_x: int, sqrt_a: int, sqrt_b: int, liquidity: int) -> Tuple[int, int]:
    if sqrt_a > sqrt_b:
        sqrt_a, sqrt_b = sqrt_b, sqrt_a

    if sqrt_x <= sqrt_a:
        return amount0_for_liquidity(sqrt_a, sqrt_b, liquidity), 0
    if sqrt_x < sqrt_b:
        return (
            amount0_for_liquidity(sqrt_x, sqrt_b, liquidity),
            amount1_for_liquidity(sqrt_a, sqrt_x, liquidity),
        )
    return 0, amount1_for_liquidity(sqrt_a, sqrt_b, liquidity)


def weth_usd_from_state(st: dict, t0_symbol: str, t1_symbol: str, d0: int, d1: int) -> float:
    p1_per_0 = radar.price_token1_per_token0(st["sqrtPriceX96"], d0, d1)
    if t0_symbol.upper() == "WETH" and t1_symbol.upper() == "USDC":
        return p1_per_0
    if t0_symbol.upper() == "USDC" and t1_symbol.upper() == "WETH":
        return 1.0 / p1_per_0
    raise RuntimeError("V0.6 simulator currently supports WETH/USDC only.")


def position_value_usd(
    amount0_raw: int,
    amount1_raw: int,
    t0_symbol: str,
    t1_symbol: str,
    d0: int,
    d1: int,
    weth_usd: float,
) -> float:
    a0 = amount0_raw / (10 ** d0)
    a1 = amount1_raw / (10 ** d1)
    if t0_symbol.upper() == "WETH":
        return a0 * weth_usd + a1
    return a0 + a1 * weth_usd


def max_liquidity_for_usd(
    capital_usd: float,
    sqrt_x: int,
    sqrt_a: int,
    sqrt_b: int,
    t0_symbol: str,
    t1_symbol: str,
    d0: int,
    d1: int,
    weth_usd: float,
) -> Tuple[int, int, int, float]:
    """
    Binary-search the maximum uint128 liquidity whose ideal token composition
    at entry is <= capital_usd.
    """
    def value(L: int) -> Tuple[float, int, int]:
        a0, a1 = amounts_for_liquidity(sqrt_x, sqrt_a, sqrt_b, L)
        return (
            position_value_usd(a0, a1, t0_symbol, t1_symbol, d0, d1, weth_usd),
            a0,
            a1,
        )

    lo, hi = 0, 1
    while hi < MAX_UINT128:
        v, _, _ = value(hi)
        if v >= capital_usd:
            break
        hi *= 2
    hi = min(hi, MAX_UINT128)

    for _ in range(160):
        if lo + 1 >= hi:
            break
        mid = (lo + hi) // 2
        v, _, _ = value(mid)
        if v <= capital_usd:
            lo = mid
        else:
            hi = mid

    v, a0, a1 = value(lo)
    return lo, a0, a1, v


# ---------------------------------------------------------------------
# Official Tick.getFeeGrowthInside port (uint256 wraparound preserved)
# ---------------------------------------------------------------------

def u256(x: int) -> int:
    return x % UINT256


def fee_growth_inside(
    current_tick: int,
    lower_tick: int,
    upper_tick: int,
    g0: int,
    g1: int,
    lower: dict,
    upper: dict,
) -> Tuple[int, int]:
    if current_tick >= lower_tick:
        below0 = lower["feeGrowthOutside0X128"]
        below1 = lower["feeGrowthOutside1X128"]
    else:
        below0 = u256(g0 - lower["feeGrowthOutside0X128"])
        below1 = u256(g1 - lower["feeGrowthOutside1X128"])

    if current_tick < upper_tick:
        above0 = upper["feeGrowthOutside0X128"]
        above1 = upper["feeGrowthOutside1X128"]
    else:
        above0 = u256(g0 - upper["feeGrowthOutside0X128"])
        above1 = u256(g1 - upper["feeGrowthOutside1X128"])

    inside0 = u256(g0 - below0 - above0)
    inside1 = u256(g1 - below1 - above1)
    return inside0, inside1


# ---------------------------------------------------------------------
# Main simulation
# ---------------------------------------------------------------------

def token_cfg(cfg: dict, address: str) -> dict:
    for symbol, row in cfg["tokens"].items():
        if row["address"].lower() == address.lower():
            return {
                "symbol": symbol,
                "address": row["address"],
                "decimals": int(row["decimals"]),
            }
    raise RuntimeError(f"Unknown token {address}")


def load_best() -> dict:
    p = default_reports_path() / "latest_results.json"
    if not p.exists():
        raise RuntimeError("Run radar.py --once first.")
    rows = json.loads(p.read_text()).get("results", [])
    if not rows:
        raise RuntimeError("No radar results.")
    rows.sort(key=lambda r: (r.get("opportunity_score") or 0), reverse=True)
    return rows[0]


def human_price_at_tick(tick: int, t0: dict, t1: dict) -> float:
    sqrtp = sqrt_ratio_at_tick(tick)
    p = radar.price_token1_per_token0(sqrtp, t0["decimals"], t1["decimals"])
    if t0["symbol"].upper() == "WETH":
        return p
    return 1.0 / p


def main():
    cfg = json.loads(default_config_path().read_text())
    best = load_best()

    rpc = None
    rpc_errors = []
    for url in cfg.get("rpc_urls", []):
        try:
            rr = radar.Rpc(url, timeout=int(cfg["rpc_timeout_sec"]))
            chain_id = int(rr.call("eth_chainId", []), 16)
            if chain_id == 8453:
                rpc = rr
                break
            rpc_errors.append(f"{url}: wrong chain {chain_id}")
        except Exception as exc:
            rpc_errors.append(f"{url}: {exc}")
    if rpc is None:
        raise RuntimeError("No Base RPC available. " + " | ".join(rpc_errors))

    pool = best["pool"]
    end_block = int(best["snapshot_block"])
    end_tag = radar.hex_int(end_block)
    end_ts = radar.block_timestamp(rpc, end_block)

    simulation_minutes = int(cfg["simulation_minutes"])
    start_ts_target = end_ts - simulation_minutes * 60
    start_block = radar.block_at_or_after(
        rpc,
        start_ts_target,
        end_block,
        int(cfg["max_getlogs_blocks"]),
    )
    start_tag = radar.hex_int(start_block)
    start_ts = radar.block_timestamp(rpc, start_block)

    st_start = radar.pool_state(rpc, pool, start_tag)
    st_end = radar.pool_state(rpc, pool, end_tag)

    t0 = token_cfg(cfg, st_start["token0"])
    t1 = token_cfg(cfg, st_start["token1"])

    if {t0["symbol"].upper(), t1["symbol"].upper()} != {"WETH", "USDC"}:
        raise RuntimeError("V0.6 currently supports WETH/USDC only.")

    tick_spacing = pool_tick_spacing(rpc, pool, start_tag)
    current_tick = int(st_start["tick"])
    start_weth_usd = weth_usd_from_state(
        st_start, t0["symbol"], t1["symbol"], t0["decimals"], t1["decimals"]
    )
    end_weth_usd = weth_usd_from_state(
        st_end, t0["symbol"], t1["symbol"], t0["decimals"], t1["decimals"]
    )

    width = float(cfg["simulation_target_range_pct"])
    lower_human_price = start_weth_usd * (1 - width / 100.0)
    upper_human_price = start_weth_usd * (1 + width / 100.0)

    # Convert human-price target changes to raw token1/token0 tick changes.
    # If token0=WETH, human WETH/USD moves in the same direction as raw ratio.
    # If token1=WETH, it moves inversely.
    if t0["symbol"].upper() == "WETH":
        lower_factor_raw = lower_human_price / start_weth_usd
        upper_factor_raw = upper_human_price / start_weth_usd
    else:
        lower_factor_raw = start_weth_usd / lower_human_price
        upper_factor_raw = start_weth_usd / upper_human_price

    tick_a = current_tick + math.floor(math.log(lower_factor_raw) / math.log(1.0001))
    tick_b = current_tick + math.ceil(math.log(upper_factor_raw) / math.log(1.0001))
    target_lower_tick = min(tick_a, tick_b)
    target_upper_tick = max(tick_a, tick_b)

    lower_tick = find_stable_boundary(
        rpc, pool, target_lower_tick, tick_spacing, start_tag, end_tag,
        "lower", int(cfg["simulation_max_tick_words"])
    )
    upper_tick = find_stable_boundary(
        rpc, pool, target_upper_tick, tick_spacing, start_tag, end_tag,
        "upper", int(cfg["simulation_max_tick_words"])
    )
    if lower_tick >= upper_tick:
        raise RuntimeError("Invalid historical range.")

    sqrt_lower = sqrt_ratio_at_tick(lower_tick)
    sqrt_upper = sqrt_ratio_at_tick(upper_tick)
    sqrt_start = int(st_start["sqrtPriceX96"])

    capital = float(cfg["simulation_capital_usd"])
    L, amount0_raw, amount1_raw, deployed_value = max_liquidity_for_usd(
        capital,
        sqrt_start,
        sqrt_lower,
        sqrt_upper,
        t0["symbol"],
        t1["symbol"],
        t0["decimals"],
        t1["decimals"],
        start_weth_usd,
    )

    # Entry composition
    amount0 = amount0_raw / (10 ** t0["decimals"])
    amount1 = amount1_raw / (10 ** t1["decimals"])

    # Fee-growth snapshots
    g0s, g1s = fee_growth_globals(rpc, pool, start_tag)
    g0e, g1e = fee_growth_globals(rpc, pool, end_tag)

    los = tick_state(rpc, pool, lower_tick, start_tag)
    ups = tick_state(rpc, pool, upper_tick, start_tag)
    loe = tick_state(rpc, pool, lower_tick, end_tag)
    upe = tick_state(rpc, pool, upper_tick, end_tag)

    inside0_start, inside1_start = fee_growth_inside(
        int(st_start["tick"]), lower_tick, upper_tick, g0s, g1s, los, ups
    )
    inside0_end, inside1_end = fee_growth_inside(
        int(st_end["tick"]), lower_tick, upper_tick, g0e, g1e, loe, upe
    )

    d0 = u256(inside0_end - inside0_start)
    d1 = u256(inside1_end - inside1_start)

    fees0_raw = (L * d0) // Q128
    fees1_raw = (L * d1) // Q128

    fees0 = fees0_raw / (10 ** t0["decimals"])
    fees1 = fees1_raw / (10 ** t1["decimals"])

    if t0["symbol"].upper() == "WETH":
        fee_usd = fees0 * end_weth_usd + fees1
    else:
        fee_usd = fees0 + fees1 * end_weth_usd

    minutes_actual = max(0.01, (end_ts - start_ts) / 60.0)
    fee_return_pct = fee_usd / deployed_value * 100 if deployed_value else 0.0
    fee_per_1000_10m = fee_usd / deployed_value * 1000 * (10 / minutes_actual) if deployed_value else 0.0

    # Historical active-liquidity self-impact proxy at entry.
    active_L_start = int(st_start["liquidity"])
    self_share_start = L / (active_L_start + L) if (active_L_start + L) else 0.0
    marginal_overstatement_proxy = L / active_L_start if active_L_start else 0.0

    range_low_price = human_price_at_tick(lower_tick, t0, t1)
    range_high_price = human_price_at_tick(upper_tick, t0, t1)
    if range_low_price > range_high_price:
        range_low_price, range_high_price = range_high_price, range_low_price

    start_in_range = lower_tick <= int(st_start["tick"]) < upper_tick
    end_in_range = lower_tick <= int(st_end["tick"]) < upper_tick

    # Entry composition labels
    if t0["symbol"].upper() == "WETH":
        weth_entry, usdc_entry = amount0, amount1
        weth_fee, usdc_fee = fees0, fees1
    else:
        weth_entry, usdc_entry = amount1, amount0
        weth_fee, usdc_fee = fees1, fees0

    print("=" * 74)
    print("TREASURE HUNTER | V0.6 | $1,000 FEE CAPTURE SIMULATOR")
    print(f"Pool: {best['pair']} {best['fee_tier_pct']:.2f}%")
    print(f"Historical window: {minutes_actual:.1f} min")
    print(f"Blocks: {start_block} -> {end_block}")
    print()
    print("SIMULATED ENTRY")
    print(f"Capital target:       ${capital:,.2f}")
    print(f"Capital deployed:     ${deployed_value:,.4f}")
    print(f"WETH entry:           {weth_entry:.8f}")
    print(f"USDC entry:           {usdc_entry:,.4f}")
    print(f"Hypothetical liquidity L: {L}")
    print()
    print("RANGE")
    print(f"Target:               +/-{width:.2f}%")
    print(f"Actual initialized:   ${range_low_price:,.2f} -> ${range_high_price:,.2f}")
    print(f"Ticks:                {lower_tick} -> {upper_tick}")
    print(f"Tick spacing:         {tick_spacing}")
    print(f"Start price:          ${start_weth_usd:,.2f}")
    print(f"End price:            ${end_weth_usd:,.2f}")
    print(f"Start in range:       {start_in_range}")
    print(f"End in range:         {end_in_range}")
    print()
    print("HISTORICAL FEE CAPTURE — MARGINAL ESTIMATE")
    print(f"WETH fees:            {weth_fee:.10f}")
    print(f"USDC fees:            {usdc_fee:.6f}")
    print(f"Fees valued at end:   ${fee_usd:,.6f}")
    print(f"Fee return/window:    {fee_return_pct:.6f}%")
    print(f"Normalized velocity:  ${fee_per_1000_10m:.6f} / $1k / 10m")
    print()
    print("SELF-IMPACT CHECK")
    print(f"Our liquidity share at entry: {self_share_start*100:.4f}%")
    print(f"Marginal-model overstatement proxy: {marginal_overstatement_proxy*100:.4f}%")
    print()
    if self_share_start < 0.01:
        confidence = "HIGH for marginal fee estimate"
    elif self_share_start < 0.03:
        confidence = "MEDIUM — self-dilution is noticeable"
    else:
        confidence = "LOW — capital materially changes active liquidity"
    print(f"MODEL CONFIDENCE: {confidence}")
    print()
    print("IMPORTANT:")
    print("- Historical counterfactual, not a future-return forecast.")
    print("- No gas, swap/slippage, IL or exit cost deducted yet.")
    print("- Range boundaries use ticks initialized in BOTH snapshots so feeGrowthInside is auditable.")
    print("=" * 74)

    result = {
        "pool": pool,
        "fee_tier_pct": best["fee_tier_pct"],
        "start_block": start_block,
        "end_block": end_block,
        "minutes": minutes_actual,
        "capital_target_usd": capital,
        "capital_deployed_usd": deployed_value,
        "liquidity": L,
        "entry_weth": weth_entry,
        "entry_usdc": usdc_entry,
        "lower_tick": lower_tick,
        "upper_tick": upper_tick,
        "range_low_usd": range_low_price,
        "range_high_usd": range_high_price,
        "start_weth_usd": start_weth_usd,
        "end_weth_usd": end_weth_usd,
        "start_in_range": start_in_range,
        "end_in_range": end_in_range,
        "fee_weth": weth_fee,
        "fee_usdc": usdc_fee,
        "fee_usd_end_value": fee_usd,
        "fee_return_pct": fee_return_pct,
        "fee_per_1000_10m": fee_per_1000_10m,
        "self_share_start_pct": self_share_start * 100,
        "marginal_overstatement_proxy_pct": marginal_overstatement_proxy * 100,
        "model_confidence": confidence,
    }
    default_reports_path().mkdir(parents=True, exist_ok=True)
    (default_reports_path() / "fee_capture_v06.json").write_text(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
