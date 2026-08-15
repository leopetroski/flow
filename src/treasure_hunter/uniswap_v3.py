"""Migrated, read-only Treasure Hunter logic."""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass
from typing import List, Optional, Tuple

from .base_rpc import Rpc, clamp, decode_address_word, encode_address, encode_uint, hex_int, signed_256, word

UNISWAP_V3_FACTORY = "0x33128a8fC17869897dcE68Ed026d694621f6FDfD"
SWAP_SIGNATURE = "Swap(address,address,int256,int256,uint160,uint128,int24)"

@dataclass
class Token:
    symbol: str
    address: str
    decimals: int


@dataclass
class PoolCandidate:
    pair: str
    fee: int
    token_a: Token
    token_b: Token
    pool: Optional[str] = None


def factory_get_pool(rpc: Rpc, token_a: str, token_b: str, fee: int) -> str:
    sig = rpc.selector("getPool(address,address,uint24)")
    data = sig + encode_address(token_a) + encode_address(token_b) + encode_uint(fee)
    raw = rpc.eth_call(UNISWAP_V3_FACTORY, data)
    addr = decode_address_word(word(raw, 0))
    if int(addr, 16) == 0:
        return ""
    return addr


def pool_state(rpc: Rpc, pool: str, block: str = "latest") -> dict:
    raw_slot0 = rpc.eth_call(pool, rpc.selector("slot0()"), block)
    raw_liq = rpc.eth_call(pool, rpc.selector("liquidity()"), block)
    raw_fee = rpc.eth_call(pool, rpc.selector("fee()"), block)
    raw_t0 = rpc.eth_call(pool, rpc.selector("token0()"), block)
    raw_t1 = rpc.eth_call(pool, rpc.selector("token1()"), block)
    return {
        "sqrtPriceX96": int(word(raw_slot0, 0), 16),
        "tick": signed_256(word(raw_slot0, 1)),
        "liquidity": int(word(raw_liq, 0), 16),
        "fee": int(word(raw_fee, 0), 16),
        "token0": decode_address_word(word(raw_t0, 0)),
        "token1": decode_address_word(word(raw_t1, 0)),
    }


def erc20_balance_of(rpc: Rpc, token: str, owner: str, block: str = "latest") -> int:
    data = rpc.selector("balanceOf(address)") + encode_address(owner)
    return int(word(rpc.eth_call(token, data, block), 0), 16)


def price_token1_per_token0(sqrt_price_x96: int, dec0: int, dec1: int) -> float:
    ratio = (sqrt_price_x96 / (2**96)) ** 2
    return ratio * (10 ** (dec0 - dec1))


def pool_tvl_usd(
    rpc: Rpc,
    pool: str,
    t0: Token,
    t1: Token,
    price1_per_0: float,
    block: str = "latest",
) -> Optional[float]:
    # V0 only values pools where one side is USDC.
    b0 = erc20_balance_of(rpc, t0.address, pool, block) / (10 ** t0.decimals)
    b1 = erc20_balance_of(rpc, t1.address, pool, block) / (10 ** t1.decimals)
    if t1.symbol.upper() == "USDC":
        return b1 + b0 * price1_per_0
    if t0.symbol.upper() == "USDC":
        # price1_per_0 = token1 per token0, so 1 token1 = 1/price1_per_0 token0(USDC)
        if price1_per_0 == 0:
            return None
        return b0 + b1 / price1_per_0
    return None


@dataclass
class SwapPoint:
    block: int
    amount0: float
    amount1: float
    price1_per_0: float


def get_swaps(
    rpc: Rpc,
    pool: str,
    from_block: int,
    to_block: int,
    t0: Token,
    t1: Token,
) -> List[SwapPoint]:
    topic0 = rpc.keccak_text(SWAP_SIGNATURE)
    logs = rpc.call("eth_getLogs", [{
        "address": pool,
        "fromBlock": hex_int(from_block),
        "toBlock": hex_int(to_block),
        "topics": [topic0],
    }])
    if not isinstance(logs, list):
        raise RuntimeError(f"Unexpected eth_getLogs response type: {type(logs).__name__}")
    points: List[SwapPoint] = []
    for log in logs:
        d = log["data"]
        a0_raw = signed_256(word(d, 0))
        a1_raw = signed_256(word(d, 1))
        sqrtp = int(word(d, 2), 16)
        b = int(log["blockNumber"], 16)
        points.append(SwapPoint(
            block=b,
            amount0=a0_raw / (10 ** t0.decimals),
            amount1=a1_raw / (10 ** t1.decimals),
            price1_per_0=price_token1_per_token0(sqrtp, t0.decimals, t1.decimals),
        ))
    points.sort(key=lambda x: x.block)
    return points


def usdc_volume(swaps: List[SwapPoint], t0: Token, t1: Token, start_block: int, end_block: int) -> float:
    rows = [s for s in swaps if start_block <= s.block <= end_block]
    if t0.symbol.upper() == "USDC":
        return sum(abs(s.amount0) for s in rows)
    if t1.symbol.upper() == "USDC":
        return sum(abs(s.amount1) for s in rows)
    return float("nan")


def gross_fee_estimate_usd(volume_usdc: float, fee_tier: int) -> float:
    """
    Pool-level screening proxy only.
    USD notional * fee tier. This is not exact LP-position fee capture.
    """
    return volume_usdc * (fee_tier / 1_000_000)


def fee_velocity_per_1000(
    gross_fees_usd: float,
    tvl_usd: Optional[float],
    minutes: float,
) -> Optional[float]:
    if tvl_usd is None or tvl_usd <= 0 or minutes <= 0:
        return None
    # Dollars of gross pool fees generated per $1,000 of pool TVL per 10 minutes.
    return (gross_fees_usd / tvl_usd) * 1000.0 * (10.0 / minutes)


def acceleration_pct(current: Optional[float], previous: Optional[float]) -> Optional[float]:
    """
    Raw percentage change is only reported when the previous value is measurable.
    Otherwise return None instead of producing millions of percent.
    """
    if current is None or previous is None:
        return None
    floor = 0.0001  # $ gross pool fee per $1k TVL per 10m; V0 screening floor
    if previous < floor:
        return None
    return ((current / previous) - 1.0) * 100.0


def fee_momentum_state(current: Optional[float], previous: Optional[float]) -> Tuple[str, Optional[float], Optional[float]]:
    """
    Robust short-window fee momentum classification.

    Returns:
      state, ratio, delta

    The floor prevents near-zero previous activity from creating absurd ratios.
    """
    if current is None or previous is None:
        return "NO_DATA", None, None

    floor = 0.0001
    delta = current - previous

    if current < floor and previous < floor:
        return "LOW_ACTIVITY", None, delta

    if previous < floor <= current:
        return "NEW_BURST", None, delta

    ratio = current / previous if previous > 0 else None
    if ratio is None:
        return "NO_DATA", None, delta

    if ratio >= 2.0:
        state = "SURGING"
    elif ratio >= 1.25:
        state = "RISING"
    elif ratio <= 0.50:
        state = "FALLING_FAST"
    elif ratio <= 0.80:
        state = "FALLING"
    else:
        state = "STABLE"

    return state, ratio, delta


def range_stability(
    swaps: List[SwapPoint],
    current_price: float,
    width_pct: float,
    start_block: int,
    end_block: int,
    block_time_sec: float = 2.0,
) -> dict:
    """
    V0.2 range-stability proxy using block distance instead of per-log timestamp RPC calls.
    Over short windows on Base, block-distance is adequate for screening.
    """
    low = current_price * (1 - width_pct / 100.0)
    high = current_price * (1 + width_pct / 100.0)
    pts = [s for s in swaps if start_block <= s.block <= end_block]
    if not pts:
        return {
            "width_pct": width_pct, "in_range_pct": 0.0, "crossings": 0,
            "avg_in_range_sec": 0.0, "stability_score": 0.0,
            "low": low, "high": high,
        }

    total_blocks = max(1, end_block - start_block)
    in_blocks = 0
    in_segments_blocks = []
    crossings = 0

    last_block = start_block
    last_price = pts[0].price1_per_0
    current_seg_start = start_block if low <= last_price <= high else None

    for p in pts:
        b = min(end_block, max(start_block, p.block))
        status_before = low <= last_price <= high
        if status_before:
            in_blocks += max(0, b - last_block)

        status_after = low <= p.price1_per_0 <= high
        if status_after != status_before:
            crossings += 1
            if status_before and current_seg_start is not None:
                in_segments_blocks.append(max(0, b - current_seg_start))
                current_seg_start = None
            elif status_after:
                current_seg_start = b

        last_price = p.price1_per_0
        last_block = b

    final_status = low <= last_price <= high
    if final_status:
        in_blocks += max(0, end_block - last_block)
        if current_seg_start is None:
            current_seg_start = last_block
        in_segments_blocks.append(max(0, end_block - current_seg_start))

    in_pct = 100.0 * in_blocks / total_blocks
    avg_blocks = statistics.mean(in_segments_blocks) if in_segments_blocks else 0.0
    avg_in_sec = avg_blocks * block_time_sec
    crossing_penalty = min(35.0, crossings * 4.0)
    score = clamp(in_pct - crossing_penalty)
    return {
        "width_pct": width_pct,
        "in_range_pct": in_pct,
        "crossings": crossings,
        "avg_in_range_sec": avg_in_sec,
        "stability_score": score,
        "low": low,
        "high": high,
    }


def realized_volatility_pct(swaps: List[SwapPoint], start_block: int, end_block: int) -> float:
    pts = [s.price1_per_0 for s in swaps if start_block <= s.block <= end_block and s.price1_per_0 > 0]
    if len(pts) < 3:
        return 0.0
    rets = [math.log(pts[i] / pts[i-1]) for i in range(1, len(pts)) if pts[i-1] > 0]
    if len(rets) < 2:
        return 0.0
    return statistics.pstdev(rets) * 100.0


def relative_scores(values: List[Optional[float]], higher_is_better: bool = True) -> List[float]:
    valid = [v for v in values if v is not None and not math.isnan(v)]
    if not valid:
        return [50.0] * len(values)
    lo, hi = min(valid), max(valid)
    if abs(hi - lo) < 1e-15:
        return [50.0 if v is not None else 0.0 for v in values]
    out = []
    for v in values:
        if v is None or math.isnan(v):
            out.append(0.0)
        else:
            s = 100.0 * (v - lo) / (hi - lo)
            out.append(s if higher_is_better else 100.0 - s)
    return out


@dataclass
class PoolResult:
    pair: str
    pool: str
    fee_tier_pct: float
    price: float
    tvl_usd: Optional[float]
    volume_recent_usd: float
    gross_fee_recent_usd: float
    fee_velocity_per_1000_10m: Optional[float]
    fee_acceleration_pct: Optional[float]
    fee_momentum_state: str
    fee_momentum_ratio: Optional[float]
    fee_velocity_delta: Optional[float]
    volume_tvl_pct_recent: Optional[float]
    volatility_proxy_pct: float
    range_width_pct: float
    in_range_pct: float
    range_crossings: int
    avg_in_range_min: float
    range_stability_score: float
    gas_price_gwei: float
    opportunity_score: Optional[float] = None
    label: str = "SENSOR_ONLY"
    validation: str = "UNVALIDATED"
    light: str = "RED"
    light_reason: str = ""
    suggested_low: Optional[float] = None
    suggested_high: Optional[float] = None
    snapshot_block: Optional[int] = None
    window_start_block: Optional[int] = None
    validation_tvl_diff_pct: Optional[float] = None
    validation_volume_diff_pct: Optional[float] = None
    graph_tvl_usd: Optional[float] = None
    graph_volume_window_usd: Optional[float] = None


