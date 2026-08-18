"""Read-only live market sensing boundary for Base WETH/USDC Uniswap V3 pools.

This keeps live ingestion outside the existing analytics and preserves the
validated M1-M16 financial pipeline by normalizing live observations into the
existing internal `PoolResult` model instead of building a second strategy stack.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from .base_rpc import Rpc, block_timestamp
from .uniswap_v3 import PoolResult, Token, erc20_balance_of, pool_state, pool_tvl_usd, price_token1_per_token0


def _erc20_call(rpc: Rpc, token_address: str, selector: str, block: str = "latest") -> str:
    return rpc.eth_call(token_address, rpc.selector(selector), block)


def erc20_symbol(rpc: Rpc, token_address: str, block: str = "latest") -> Optional[str]:
    raw = _erc20_call(rpc, token_address, "symbol()", block)
    if len(raw) <= 10:
        return None
    data = raw[2:] if raw.startswith("0x") else raw
    if len(data) < 128:
        return None
    offset = int(data[:64], 16)
    if offset < 32:
        return None
    length = int(data[offset * 2:offset * 2 + 64], 16)
    payload = data[offset * 2 + 64:offset * 2 + 64 + length * 2]
    try:
        return bytes.fromhex(payload).decode("utf-8", errors="replace")
    except ValueError:
        return None


def erc20_decimals(rpc: Rpc, token_address: str, block: str = "latest") -> Optional[int]:
    raw = _erc20_call(rpc, token_address, "decimals()", block)
    if len(raw) <= 10:
        return None
    try:
        return int(raw, 16)
    except ValueError:
        return None


def _as_float(value: Any) -> Optional[float]:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _as_int(value: Any) -> Optional[int]:
    if value is None or value == "":
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _normalize_chain(value: Any) -> str:
    if value is None:
        return "8453"
    text = str(value).strip()
    lowered = text.lower()
    if lowered in {"base", "8453", "chain_8453"}:
        return "8453"
    return text


@dataclass
class LivePoolObservation:
    chain: str
    protocol: str
    pool_address: str
    pool_id: str
    token0: str
    token1: str
    fee_tier: int
    tvl_usd: Optional[float]
    volume_usd_1h: Optional[float]
    current_price: Optional[float]
    timestamp: datetime
    source: str
    block_number: Optional[int]
    liquidity: Optional[int]
    quality_flags: list[str] = field(default_factory=list)
    stale: bool = False
    freshness: str = "UNKNOWN"
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def token_pair(self) -> str:
        return f"{self.token0}/{self.token1}"

    @property
    def estimated_fee_1h_usd(self) -> Optional[float]:
        if self.volume_usd_1h is None or self.fee_tier <= 0:
            return None
        return self.volume_usd_1h * (self.fee_tier / 1_000_000.0)


class LiveMarketProvider:
    """Provider boundary for live market data. The implementation remains read-only."""

    def get_observation(self, pool_address: str, **kwargs: Any) -> LivePoolObservation:
        raise NotImplementedError


class BaseRpcPoolAdapter(LiveMarketProvider):
    """Public read-only Base RPC adapter for live pool sensing."""

    def __init__(self, rpc: Optional[Rpc], *, chain_id: int = 8453, stale_seconds: int = 600, source: str = "Base JSON-RPC"):
        self.rpc = rpc
        self.chain_id = chain_id
        self.stale_seconds = stale_seconds
        self.source = source

    def _require_rpc(self) -> Rpc:
        if self.rpc is None:
            raise RuntimeError("Base RPC adapter requires a configured read-only RPC client.")
        return self.rpc

    def fetch_observation(self, pool_address: str, *, token0: str = "WETH", token1: str = "USDC", fee_tier: Optional[int] = None) -> LivePoolObservation:
        rpc = self._require_rpc()
        latest = rpc.latest_block()
        state = pool_state(rpc, pool_address, "latest")

        token0_addr = state.get("token0")
        token1_addr = state.get("token1")
        if token0_addr is None or token1_addr is None:
            raise RuntimeError(f"Pool {pool_address} is missing token addresses in slot0/liquidity state")

        token0_decimals = erc20_decimals(rpc, token0_addr, "latest")
        token1_decimals = erc20_decimals(rpc, token1_addr, "latest")
        token0_symbol = erc20_symbol(rpc, token0_addr, "latest") or token0
        token1_symbol = erc20_symbol(rpc, token1_addr, "latest") or token1

        token0_model = Token(token0_symbol, token0_addr, token0_decimals or 18)
        token1_model = Token(token1_symbol, token1_addr, token1_decimals or 6)

        current_price = price_token1_per_token0(state["sqrtPriceX96"], token0_model.decimals, token1_model.decimals)
        tvl_usd = pool_tvl_usd(rpc, pool_address, token0_model, token1_model, current_price or 1.0, "latest")

        now = datetime.now(timezone.utc)
        observed_at = datetime.fromtimestamp(block_timestamp(rpc, latest), tz=timezone.utc)
        age_seconds = max(0.0, (now - observed_at).total_seconds())
        stale = age_seconds > self.stale_seconds

        quality_flags: list[str] = []
        if tvl_usd is None:
            quality_flags.append("TVL_UNAVAILABLE")
        if current_price is None:
            quality_flags.append("PRICE_UNAVAILABLE")
        if fee_tier is None:
            quality_flags.append("FEE_TIER_UNAVAILABLE")

        fee = fee_tier if fee_tier is not None else int(state.get("fee") or 0)
        volume_1h = None
        if volume_1h is None:
            quality_flags.append("VOLUME_1H_UNAVAILABLE")

        if stale:
            quality_flags.append("STALE_DATA")

        return LivePoolObservation(
            chain=_normalize_chain(self.chain_id),
            protocol="Uniswap V3",
            pool_address=pool_address.lower(),
            pool_id=f"{token0_symbol.lower()}-{token1_symbol.lower()}-{fee}",
            token0=token0_symbol,
            token1=token1_symbol,
            fee_tier=fee,
            tvl_usd=tvl_usd,
            volume_usd_1h=volume_1h,
            current_price=current_price,
            timestamp=observed_at,
            source=self.source,
            block_number=latest,
            liquidity=_as_int(state.get("liquidity")),
            quality_flags=sorted(set(quality_flags)),
            stale=stale,
            freshness="STALE" if stale else "FRESH",
            metadata={
                "rpc_block_number": latest,
                "raw_liquidity": state.get("liquidity"),
                "raw_fee": state.get("fee"),
                "observed_at_utc": observed_at.isoformat(),
                "age_seconds": round(age_seconds, 3),
                "token0_decimals": token0_model.decimals,
                "token1_decimals": token1_model.decimals,
                "token0_symbol": token0_symbol,
                "token1_symbol": token1_symbol,
            },
        )

    def get_observation(self, pool_address: str, **kwargs: Any) -> LivePoolObservation:
        return self.fetch_observation(pool_address, **kwargs)


def normalize_live_observation(raw: Dict[str, Any], *, stale_seconds: int = 600) -> LivePoolObservation:
    """Normalize a live observation into the internal live-market model."""
    timestamp_raw = raw.get("timestamp")
    if timestamp_raw is None:
        timestamp = datetime.now(timezone.utc)
    elif isinstance(timestamp_raw, datetime):
        timestamp = timestamp_raw.astimezone(timezone.utc)
    else:
        try:
            timestamp = datetime.fromisoformat(str(timestamp_raw).replace("Z", "+00:00")).astimezone(timezone.utc)
        except ValueError:
            timestamp = datetime.now(timezone.utc)

    chain = _normalize_chain(raw.get("chain"))
    protocol = str(raw.get("protocol") or "Uniswap V3")
    pool_address = str(raw.get("pool_address") or raw.get("pool") or "").lower()
    pool_id = str(raw.get("pool_id") or f"{raw.get('token0','WETH')}-{raw.get('token1','USDC')}-{raw.get('fee_tier','3000')}")
    token0 = str(raw.get("token0") or "WETH")
    token1 = str(raw.get("token1") or "USDC")
    fee_tier = _as_int(raw.get("fee_tier")) or 3000

    tvl_usd = _as_float(raw.get("tvl_usd"))
    volume_usd_1h = _as_float(raw.get("volume_usd_1h"))
    current_price = _as_float(raw.get("current_price"))
    liquidity = _as_int(raw.get("liquidity"))
    block_number = _as_int(raw.get("block_number"))
    stale = bool(raw.get("stale", False)) or (datetime.now(timezone.utc) - timestamp).total_seconds() > stale_seconds
    freshness = str(raw.get("freshness") or ("STALE" if stale else "FRESH"))
    quality_flags = list(raw.get("quality_flags") or [])

    if tvl_usd is None:
        quality_flags.append("TVL_UNAVAILABLE")
    if volume_usd_1h is None:
        quality_flags.append("VOLUME_1H_UNAVAILABLE")
    if current_price is None:
        quality_flags.append("PRICE_UNAVAILABLE")
    if stale:
        quality_flags.append("STALE_DATA")

    return LivePoolObservation(
        chain=chain,
        protocol=protocol,
        pool_address=pool_address,
        pool_id=pool_id,
        token0=token0,
        token1=token1,
        fee_tier=fee_tier,
        tvl_usd=tvl_usd,
        volume_usd_1h=volume_usd_1h,
        current_price=current_price,
        timestamp=timestamp,
        source=str(raw.get("source") or "Base JSON-RPC"),
        block_number=block_number,
        liquidity=liquidity,
        quality_flags=sorted(set(quality_flags)),
        stale=stale,
        freshness=freshness,
        metadata={
            "as_seen": raw,
            "chain_id": chain,
            "quality_flags": sorted(set(quality_flags)),
        },
    )


def observation_to_pool_result(observation: LivePoolObservation) -> PoolResult:
    """Adapt a normalized live observation to the repo's validated internal model."""
    fee_tier_pct = (observation.fee_tier / 10000.0) if observation.fee_tier else 0.0
    gross_fee_recent_usd = observation.estimated_fee_1h_usd or 0.0
    volume_recent_usd = observation.volume_usd_1h or 0.0
    tvl_usd = observation.tvl_usd
    fee_velocity = None
    if tvl_usd is not None and tvl_usd > 0 and observation.volume_usd_1h is not None:
        fee_velocity = (gross_fee_recent_usd / tvl_usd) * 1000.0

    return PoolResult(
        pair=observation.token_pair,
        pool=observation.pool_address.lower(),
        fee_tier_pct=fee_tier_pct,
        price=observation.current_price or 0.0,
        tvl_usd=tvl_usd,
        volume_recent_usd=volume_recent_usd,
        gross_fee_recent_usd=gross_fee_recent_usd,
        fee_velocity_per_1000_10m=fee_velocity,
        fee_acceleration_pct=None,
        fee_momentum_state="NO_DATA" if observation.volume_usd_1h is None else "STABLE",
        fee_momentum_ratio=None,
        fee_velocity_delta=None,
        volume_tvl_pct_recent=(volume_recent_usd / tvl_usd * 100.0) if tvl_usd and tvl_usd > 0 else None,
        volatility_proxy_pct=0.0,
        range_width_pct=0.0,
        in_range_pct=100.0,
        range_crossings=0,
        avg_in_range_min=60.0,
        range_stability_score=100.0,
        gas_price_gwei=0.0,
        validation="LIVE_SOURCE",
        light="YELLOW" if observation.stale or observation.quality_flags else "YELLOW",
        light_reason="live market observation normalized into the existing analytical model; no capital action implied",
        suggested_low=None,
        suggested_high=None,
        snapshot_block=observation.block_number,
        window_start_block=observation.block_number,
    )
