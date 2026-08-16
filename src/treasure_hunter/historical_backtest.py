"""M13 reproducible, read-only historical replay.

The replay orchestrates the accepted M6-M12 components without changing their
mathematics.  Range selection is a T0-only decision.  P1 data is read only
after the position is locked and may be used only to measure the outcome.

Historical results are analytical evidence, not actual portfolio performance,
future-return probabilities, production signals, or capital recommendations.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import statistics
import subprocess
import time
from dataclasses import asdict, dataclass, fields
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from pathlib import Path
from typing import Any, Iterable, Mapping, Optional, Sequence

from . import __version__
from . import cycle_cost as cc
from . import fee_capture as fc
from .base_rpc import Rpc, RpcError, block_timestamp, hex_int
from .impermanent_loss import build_position_input, calculate_impermanent_loss
from .net_opportunity import (
    AnalyticalContext,
    NetResultState,
    OpportunityScenario,
    calculate_scenarios,
)
from .uniswap_v3 import erc20_balance_of, pool_state
from .validation import graph_endpoint, graph_pool_snapshot, pct_diff


class WindowClassification(str, Enum):
    VALID = "VALID"
    INVALID_DATA = "INVALID_DATA"
    INSUFFICIENT_ACTIVITY = "INSUFFICIENT_ACTIVITY"
    SOURCE_ERROR = "SOURCE_ERROR"
    INDEX_LAG = "INDEX_LAG"
    OTHER_EXPLICIT_REASON = "OTHER_EXPLICIT_REASON"


class InvalidDataError(RuntimeError):
    pass


class InsufficientActivityError(RuntimeError):
    pass


class SourceError(RuntimeError):
    pass


class IndexLagError(RuntimeError):
    pass


@dataclass(frozen=True)
class PoolSpec:
    address: str
    fee_tier: int

    def __post_init__(self) -> None:
        if not isinstance(self.address, str) or len(self.address) != 42:
            raise ValueError("pool address must be a 20-byte hex address")
        if self.fee_tier not in {100, 500, 3000, 10000}:
            raise ValueError("unsupported WETH/USDC fee tier")


@dataclass(frozen=True)
class RangePolicy:
    name: str
    target_width_pct: float
    selection_snapshot: str
    end_boundary_failure: str
    parameter_scenario: bool

    def __post_init__(self) -> None:
        if self.name != "T0_FIXED_PERCENT_NEAREST_INITIALIZED_TICKS":
            raise ValueError("unregistered M13 range policy")
        if not 0 < self.target_width_pct < 100:
            raise ValueError("range width must be between zero and 100 percent")
        if self.selection_snapshot != "START_BLOCK_ONLY":
            raise ValueError("range policy must be T0-only")
        if self.end_boundary_failure != "INVALID_DATA":
            raise ValueError("P1 boundary failure must invalidate the window")
        if not self.parameter_scenario:
            raise ValueError("M13 range must be labelled a parameter scenario")


@dataclass(frozen=True)
class BacktestConfig:
    config_id: str
    chain_id: int
    pair: str
    capital_usd: float
    first_start_block: int
    window_block_span: int
    attempted_windows: int
    sampling_method: str
    range_policy: RangePolicy
    pools: tuple[PoolSpec, ...]
    max_tick_words: int
    cost_sample_lookback_blocks: int
    cost_sample_max_receipts: int
    graph_validation_required: bool
    percentile_min_sample: int

    @classmethod
    def from_mapping(cls, payload: Mapping[str, Any]) -> "BacktestConfig":
        try:
            policy = RangePolicy(**payload["range_policy"])
            pools = tuple(PoolSpec(**row) for row in payload["pools"])
            return cls(
                config_id=str(payload["config_id"]),
                chain_id=int(payload["chain_id"]),
                pair=str(payload["pair"]),
                capital_usd=float(payload["capital_usd"]),
                first_start_block=int(payload["first_start_block"]),
                window_block_span=int(payload["window_block_span"]),
                attempted_windows=int(payload["attempted_windows"]),
                sampling_method=str(payload["sampling_method"]),
                range_policy=policy,
                pools=pools,
                max_tick_words=int(payload["max_tick_words"]),
                cost_sample_lookback_blocks=int(
                    payload["cost_sample_lookback_blocks"]
                ),
                cost_sample_max_receipts=int(payload["cost_sample_max_receipts"]),
                graph_validation_required=bool(payload["graph_validation_required"]),
                percentile_min_sample=int(payload["percentile_min_sample"]),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("invalid M13 configuration") from exc

    def __post_init__(self) -> None:
        if self.chain_id != 8453:
            raise ValueError("M13 is restricted to Base chain ID 8453")
        if self.pair != "WETH/USDC":
            raise ValueError("M13 is restricted to WETH/USDC")
        if self.capital_usd <= 0:
            raise ValueError("capital must be positive")
        if self.first_start_block < 0 or self.window_block_span <= 0:
            raise ValueError("invalid block schedule")
        if self.attempted_windows <= 0 or not self.pools:
            raise ValueError("at least one historical window and pool are required")
        if self.sampling_method != (
            "NON_OVERLAPPING_FIXED_BLOCK_WINDOWS_WITH_PRE_REGISTERED_POOL_ROTATION"
        ):
            raise ValueError("M13 primary sampling must be non-overlapping")
        if min(
            self.max_tick_words,
            self.cost_sample_lookback_blocks,
            self.cost_sample_max_receipts,
            self.percentile_min_sample,
        ) <= 0:
            raise ValueError("M13 control values must be positive")

    def snapshot(self) -> dict:
        return {
            "config_id": self.config_id,
            "chain_id": self.chain_id,
            "pair": self.pair,
            "capital_usd": self.capital_usd,
            "first_start_block": self.first_start_block,
            "window_block_span": self.window_block_span,
            "attempted_windows": self.attempted_windows,
            "sampling_method": self.sampling_method,
            "range_policy": asdict(self.range_policy),
            "pools": [asdict(pool) for pool in self.pools],
            "max_tick_words": self.max_tick_words,
            "cost_sample_lookback_blocks": self.cost_sample_lookback_blocks,
            "cost_sample_max_receipts": self.cost_sample_max_receipts,
            "graph_validation_required": self.graph_validation_required,
            "percentile_min_sample": self.percentile_min_sample,
        }

    @property
    def fingerprint(self) -> str:
        encoded = json.dumps(
            self.snapshot(), sort_keys=True, separators=(",", ":")
        ).encode()
        return hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True)
class WindowPlan:
    window_id: str
    ordinal: int
    pool: PoolSpec
    start_block: int
    end_block: int

    def __post_init__(self) -> None:
        if self.end_block <= self.start_block:
            raise ValueError("end block must be after start block")


@dataclass(frozen=True)
class T0DecisionInput:
    """Only fields available at or before T0; deliberately has no P1 fields."""

    pool: str
    fee_tier: int
    start_block: int
    start_timestamp: int
    start_tick: int
    start_sqrt_price_x96: int
    start_price: float
    tick_spacing: int
    token0_symbol: str
    token1_symbol: str
    target_width_pct: float


@dataclass(frozen=True)
class PreparedPosition:
    plan: WindowPlan
    decision: T0DecisionInput
    decision_fingerprint: str
    lower_tick: int
    upper_tick: int
    lower_price: float
    upper_price: float
    lower_sqrt_price_x96: int
    upper_sqrt_price_x96: int
    liquidity: int
    initial_amount0_raw: int
    initial_amount1_raw: int
    deployed_value_usd: float
    active_liquidity_start: int
    fee_growth_global0_start: int
    fee_growth_global1_start: int
    lower_state_start: dict
    upper_state_start: dict
    token0_address: str
    token1_address: str
    token0_decimals: int
    token1_decimals: int


class CachingRpc(Rpc):
    """Cache immutable exact-block RPC reads and historical receipts."""

    def __init__(self, url: str, timeout: int = 20):
        super().__init__(url, timeout)
        self._response_cache: dict[str, Any] = {}

    def call(self, method: str, params: list) -> Any:
        cacheable = method not in {"eth_blockNumber", "eth_gasPrice"}
        key = json.dumps([method, params], sort_keys=True, separators=(",", ":"))
        if cacheable and key in self._response_cache:
            return self._response_cache[key]
        result = super().call(method, params)
        if cacheable:
            self._response_cache[key] = result
        return result

    def batch(self, calls: list[tuple[str, list]]) -> list[Any]:
        results: list[Any] = [None] * len(calls)
        missing_calls: list[tuple[str, list]] = []
        missing_indices: list[int] = []
        missing_keys: list[str] = []
        for index, (method, params) in enumerate(calls):
            key = json.dumps([method, params], sort_keys=True, separators=(",", ":"))
            if key in self._response_cache:
                results[index] = self._response_cache[key]
            else:
                missing_calls.append((method, params))
                missing_indices.append(index)
                missing_keys.append(key)
        # The configured public Base endpoints accept batches of at most 10.
        for offset in range(0, len(missing_calls), 10):
            chunk = missing_calls[offset : offset + 10]
            for attempt in range(5):
                try:
                    chunk_results = super().batch(chunk)
                    break
                except RpcError as exc:
                    if "rate limit" not in str(exc).lower() or attempt == 4:
                        raise
                    time.sleep(2**attempt)
            time.sleep(1.0)
            for relative, result in enumerate(chunk_results):
                absolute = offset + relative
                index = missing_indices[absolute]
                key = missing_keys[absolute]
                results[index] = result
                self._response_cache[key] = result
        return results


def project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def load_backtest_config(path: Optional[Path] = None) -> BacktestConfig:
    path = path or project_root() / "config" / "backtest_m13.json"
    try:
        payload = json.loads(path.read_text())
    except Exception as exc:
        raise RuntimeError(f"Cannot load M13 configuration: {path}") from exc
    return BacktestConfig.from_mapping(payload)


def build_window_plans(
    config: BacktestConfig, max_windows: Optional[int] = None
) -> list[WindowPlan]:
    count = config.attempted_windows
    if max_windows is not None:
        if max_windows <= 0:
            raise ValueError("max_windows must be positive")
        count = min(count, max_windows)
    plans = []
    for ordinal in range(count):
        start = config.first_start_block + ordinal * config.window_block_span
        pool = config.pools[ordinal % len(config.pools)]
        plans.append(
            WindowPlan(
                window_id=f"M13-{ordinal + 1:04d}",
                ordinal=ordinal,
                pool=pool,
                start_block=start,
                end_block=start + config.window_block_span,
            )
        )
    return plans


def _fingerprint(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def target_ticks_from_t0(decision: T0DecisionInput) -> tuple[int, int]:
    """Apply the pre-registered fixed-width policy using T0 fields only."""
    width = decision.target_width_pct / 100.0
    lower_factor = 1.0 - width
    upper_factor = 1.0 + width
    if decision.token0_symbol.upper() != "WETH":
        lower_factor, upper_factor = 1.0 / lower_factor, 1.0 / upper_factor
    tick_a = decision.start_tick + math.floor(
        math.log(lower_factor) / math.log(1.0001)
    )
    tick_b = decision.start_tick + math.ceil(
        math.log(upper_factor) / math.log(1.0001)
    )
    return min(tick_a, tick_b), max(tick_a, tick_b)


def select_initialized_range_at_t0(
    rpc: Rpc, decision: T0DecisionInput, max_tick_words: int
) -> tuple[int, int]:
    """Snap both targets using only the T0 tick bitmap and T0 tick states."""
    target_lower, target_upper = target_ticks_from_t0(decision)
    start_tag = hex_int(decision.start_block)
    lower = fc.nearest_initialized_tick(
        rpc,
        decision.pool,
        target_lower,
        decision.tick_spacing,
        start_tag,
        "lower",
        max_tick_words,
    )
    upper = fc.nearest_initialized_tick(
        rpc,
        decision.pool,
        target_upper,
        decision.tick_spacing,
        start_tag,
        "upper",
        max_tick_words,
    )
    if lower >= upper:
        raise InvalidDataError("T0 range boundaries are invalid")
    if not fc.tick_state(rpc, decision.pool, lower, start_tag)["initialized"]:
        raise InvalidDataError("T0 lower boundary is not initialized")
    if not fc.tick_state(rpc, decision.pool, upper, start_tag)["initialized"]:
        raise InvalidDataError("T0 upper boundary is not initialized")
    return lower, upper


def _token_config(base_config: Mapping[str, Any], address: str) -> dict:
    for symbol, row in base_config["tokens"].items():
        if row["address"].lower() == address.lower():
            return {
                "symbol": symbol,
                "address": row["address"],
                "decimals": int(row["decimals"]),
            }
    raise InvalidDataError("pool token is not configured")


def connect_base(config: Mapping[str, Any]) -> CachingRpc:
    errors = []
    for url in config.get("rpc_urls", []):
        try:
            rpc = CachingRpc(url, timeout=int(config["rpc_timeout_sec"]))
            chain_id = int(rpc.call("eth_chainId", []), 16)
            if chain_id == 8453:
                batch_probe = rpc.batch([("eth_blockNumber", [])])
                if int(batch_probe[0], 16) > 0:
                    return rpc
            errors.append(f"wrong chain {chain_id}")
        except Exception as exc:
            errors.append(type(exc).__name__)
    raise SourceError("No Base RPC available: " + ", ".join(errors))


def prepare_position_at_t0(
    rpc: Rpc,
    plan: WindowPlan,
    config: BacktestConfig,
    base_config: Mapping[str, Any],
) -> PreparedPosition:
    """Read T0 and lock the position before any P1 observation is requested."""
    start_tag = hex_int(plan.start_block)
    start_timestamp = block_timestamp(rpc, plan.start_block)
    state = pool_state(rpc, plan.pool.address, start_tag)
    if int(state["fee"]) != plan.pool.fee_tier:
        raise InvalidDataError("pool fee tier differs from pre-registered config")
    token0 = _token_config(base_config, state["token0"])
    token1 = _token_config(base_config, state["token1"])
    if token0["symbol"] != "WETH" or token1["symbol"] != "USDC":
        raise InvalidDataError("M13 requires pool token0=WETH and token1=USDC")
    if int(state["liquidity"]) <= 0:
        raise InsufficientActivityError("zero active liquidity at T0")

    price = fc.weth_usd_from_state(
        state,
        token0["symbol"],
        token1["symbol"],
        token0["decimals"],
        token1["decimals"],
    )
    spacing = fc.pool_tick_spacing(rpc, plan.pool.address, start_tag)
    decision = T0DecisionInput(
        pool=plan.pool.address,
        fee_tier=plan.pool.fee_tier,
        start_block=plan.start_block,
        start_timestamp=start_timestamp,
        start_tick=int(state["tick"]),
        start_sqrt_price_x96=int(state["sqrtPriceX96"]),
        start_price=price,
        tick_spacing=spacing,
        token0_symbol=token0["symbol"],
        token1_symbol=token1["symbol"],
        target_width_pct=config.range_policy.target_width_pct,
    )
    lower_tick, upper_tick = select_initialized_range_at_t0(
        rpc, decision, config.max_tick_words
    )
    sqrt_lower = fc.sqrt_ratio_at_tick(lower_tick)
    sqrt_upper = fc.sqrt_ratio_at_tick(upper_tick)
    liquidity, amount0_raw, amount1_raw, deployed = fc.max_liquidity_for_usd(
        config.capital_usd,
        decision.start_sqrt_price_x96,
        sqrt_lower,
        sqrt_upper,
        token0["symbol"],
        token1["symbol"],
        token0["decimals"],
        token1["decimals"],
        price,
    )
    if liquidity <= 0:
        raise InsufficientActivityError("capital produces zero position liquidity")
    g0, g1 = fc.fee_growth_globals(rpc, plan.pool.address, start_tag)
    lower_start = fc.tick_state(rpc, plan.pool.address, lower_tick, start_tag)
    upper_start = fc.tick_state(rpc, plan.pool.address, upper_tick, start_tag)
    decision_payload = asdict(decision) | {
        "lower_tick": lower_tick,
        "upper_tick": upper_tick,
        "capital_usd": config.capital_usd,
        "config_fingerprint": config.fingerprint,
    }
    return PreparedPosition(
        plan=plan,
        decision=decision,
        decision_fingerprint=_fingerprint(decision_payload),
        lower_tick=lower_tick,
        upper_tick=upper_tick,
        lower_price=fc.human_price_at_tick(lower_tick, token0, token1),
        upper_price=fc.human_price_at_tick(upper_tick, token0, token1),
        lower_sqrt_price_x96=sqrt_lower,
        upper_sqrt_price_x96=sqrt_upper,
        liquidity=liquidity,
        initial_amount0_raw=amount0_raw,
        initial_amount1_raw=amount1_raw,
        deployed_value_usd=deployed,
        active_liquidity_start=int(state["liquidity"]),
        fee_growth_global0_start=g0,
        fee_growth_global1_start=g1,
        lower_state_start=lower_start,
        upper_state_start=upper_start,
        token0_address=token0["address"],
        token1_address=token1["address"],
        token0_decimals=token0["decimals"],
        token1_decimals=token1["decimals"],
    )


def _batch_receipts(rpc: Rpc, hashes: Sequence[str]) -> list[Optional[dict]]:
    if not hashes:
        return []
    return rpc.batch([("eth_getTransactionReceipt", [tx_hash]) for tx_hash in hashes])


def _empirical_npm_costs_batched(
    rpc: Rpc,
    npm: str,
    end_block: int,
    lookback: int,
    max_receipts: int,
) -> dict:
    """Transport-equivalent batched form of the accepted V0.7 receipt sampler."""
    entry_hashes = cc.recent_event_tx_hashes(
        rpc,
        npm,
        "IncreaseLiquidity(uint256,uint128,uint256,uint256)",
        end_block,
        lookback,
    )[: max_receipts * 3]
    exit_hashes = cc.recent_event_tx_hashes(
        rpc,
        npm,
        "DecreaseLiquidity(uint256,uint128,uint256,uint256)",
        end_block,
        lookback,
    )[: max_receipts * 3]
    mint_samples = []
    for receipt in _batch_receipts(rpc, entry_hashes):
        if len(mint_samples) >= max_receipts:
            break
        if receipt and cc.receipt_is_nft_mint(rpc, receipt, npm):
            mint_samples.append(cc.receipt_total_fee_eth(receipt))
    exit_samples = []
    for receipt in _batch_receipts(rpc, exit_hashes):
        if len(exit_samples) >= max_receipts:
            break
        if receipt and cc.receipt_has_event(
            rpc,
            receipt,
            npm,
            "Collect(uint256,address,uint256,uint256)",
        ):
            exit_samples.append(cc.receipt_total_fee_eth(receipt))
    return {
        "mint_total_eth": cc.median([x[0] for x in mint_samples]),
        "mint_l2_eth": cc.median([x[1] for x in mint_samples]),
        "mint_l1_eth": cc.median([x[2] for x in mint_samples]),
        "mint_n": len(mint_samples),
        "exit_total_eth": cc.median([x[0] for x in exit_samples]),
        "exit_l2_eth": cc.median([x[1] for x in exit_samples]),
        "exit_l1_eth": cc.median([x[2] for x in exit_samples]),
        "exit_n": len(exit_samples),
    }


def _empirical_router_cost_batched(
    rpc: Rpc,
    pool: str,
    router_addresses: Sequence[str],
    end_block: int,
    lookback: int,
    max_receipts: int,
) -> dict:
    """Preserve V0.7 ordering/filtering while batching immutable RPC reads."""
    topic0 = rpc.keccak_text(
        "Swap(address,address,int256,int256,uint160,uint128,int24)"
    )
    logs = rpc.call(
        "eth_getLogs",
        [{
            "address": pool,
            "fromBlock": hex(max(0, end_block - lookback)),
            "toBlock": hex(end_block),
            "topics": [topic0],
        }],
    )
    seen = set()
    hashes = []
    for row in reversed(logs):
        tx_hash = row["transactionHash"]
        if tx_hash not in seen:
            seen.add(tx_hash)
            hashes.append(tx_hash)
    allowed = {address.lower() for address in router_addresses}
    samples = []
    for offset in range(0, len(hashes), max(30, max_receipts * 3)):
        if len(samples) >= max_receipts:
            break
        chunk_hashes = hashes[offset : offset + max(30, max_receipts * 3)]
        transactions = rpc.batch(
            [("eth_getTransactionByHash", [tx_hash]) for tx_hash in chunk_hashes]
        )
        eligible = [
            tx_hash
            for tx_hash, transaction in zip(chunk_hashes, transactions)
            if transaction and transaction.get("to", "").lower() in allowed
        ]
        for receipt in _batch_receipts(rpc, eligible):
            if len(samples) >= max_receipts:
                break
            if receipt:
                samples.append(cc.receipt_total_fee_eth(receipt))
    return {
        "total_eth": cc.median([x[0] for x in samples]),
        "l2_eth": cc.median([x[1] for x in samples]),
        "l1_eth": cc.median([x[2] for x in samples]),
        "n": len(samples),
    }


def _historical_cycle_cost(
    rpc: Rpc,
    prepared: PreparedPosition,
    end_state: Mapping[str, Any],
    end_price: float,
    fees0: float,
    fees1: float,
    base_config: Mapping[str, Any],
    config: BacktestConfig,
) -> dict:
    """Apply the existing V0.7 quote, empirical-gas, and scenario formulas."""
    start_tag = hex_int(prepared.plan.start_block)
    end_tag = hex_int(prepared.plan.end_block)
    weth = base_config["tokens"]["WETH"]
    usdc = base_config["tokens"]["USDC"]
    entry_weth = prepared.initial_amount0_raw / 10 ** int(weth["decimals"])
    entry_weth_raw = int(round(float(entry_weth) * 10 ** int(weth["decimals"])))
    entry_quote = cc.quote_exact_output_single(
        rpc,
        base_config["uniswap_quoter_v2"],
        usdc["address"],
        weth["address"],
        entry_weth_raw,
        prepared.plan.pool.fee_tier,
        start_tag,
    )
    entry_usdc_needed = entry_quote["amount_in"] / 10 ** int(usdc["decimals"])
    entry_spot = entry_weth * prepared.decision.start_price
    entry_friction = max(0.0, entry_usdc_needed - entry_spot)

    end0_raw, end1_raw = fc.amounts_for_liquidity(
        int(end_state["sqrtPriceX96"]),
        prepared.lower_sqrt_price_x96,
        prepared.upper_sqrt_price_x96,
        prepared.liquidity,
    )
    fee_weth_raw = int(round(float(fees0) * 10 ** int(weth["decimals"])))
    exit_weth_raw = end0_raw + fee_weth_raw
    exit_quote = cc.quote_exact_input_single(
        rpc,
        base_config["uniswap_quoter_v2"],
        weth["address"],
        usdc["address"],
        exit_weth_raw,
        prepared.plan.pool.fee_tier,
        end_tag,
    )
    exit_weth = exit_weth_raw / 10 ** int(weth["decimals"])
    exit_spot = exit_weth * end_price
    exit_usdc = exit_quote["amount_out"] / 10 ** int(usdc["decimals"])
    exit_friction = max(0.0, exit_spot - exit_usdc)

    npm_cost = _empirical_npm_costs_batched(
        rpc,
        base_config["uniswap_npm"],
        prepared.plan.end_block,
        config.cost_sample_lookback_blocks,
        config.cost_sample_max_receipts,
    )
    router_cost = _empirical_router_cost_batched(
        rpc,
        prepared.plan.pool.address,
        [
            base_config["uniswap_swaprouter02"],
            base_config["uniswap_universal_router"],
        ],
        prepared.plan.end_block,
        config.cost_sample_lookback_blocks,
        config.cost_sample_max_receipts,
    )
    if (
        npm_cost["mint_total_eth"] is None
        or npm_cost["exit_total_eth"] is None
        or router_cost["total_eth"] is None
    ):
        raise InsufficientActivityError(
            "V0.7 empirical gas sample unavailable; no non-reproducible fallback used"
        )
    mint_gas = npm_cost["mint_total_eth"] * prepared.decision.start_price
    lp_exit_gas = npm_cost["exit_total_eth"] * end_price
    entry_swap_gas = router_cost["total_eth"] * prepared.decision.start_price
    exit_swap_gas = router_cost["total_eth"] * end_price
    balanced = mint_gas + lp_exit_gas
    usdc_round_trip = (
        entry_friction
        + entry_swap_gas
        + mint_gas
        + lp_exit_gas
        + exit_friction
        + exit_swap_gas
    )
    return {
        "balanced_inventory_usd": balanced,
        "usdc_round_trip_usd": usdc_round_trip,
        "entry_swap_friction_usd": entry_friction,
        "exit_swap_friction_usd": exit_friction,
        "gas_cost_usd": {
            "mint": mint_gas,
            "lp_exit": lp_exit_gas,
            "entry_swap": entry_swap_gas,
            "exit_swap": exit_swap_gas,
        },
        "empirical_samples": {
            "mint": npm_cost["mint_n"],
            "combined_exit": npm_cost["exit_n"],
            "router_swap": router_cost["n"],
        },
    }


def _graph_validation(
    endpoint: str,
    prepared: PreparedPosition,
    onchain_tvl_usd: float,
    base_config: Mapping[str, Any],
) -> tuple[str, dict]:
    try:
        graph = graph_pool_snapshot(
            endpoint,
            prepared.plan.pool.address,
            prepared.plan.start_block,
            prepared.plan.end_block,
        )
    except Exception as exc:
        raise SourceError("Graph exact-block validation request failed") from exc
    if graph.get("has_indexing_errors"):
        raise SourceError("Graph reported an indexing error")
    head = graph.get("indexed_head")
    if head is None or head < prepared.plan.end_block:
        raise IndexLagError("Graph indexed head is behind the historical end block")
    difference = pct_diff(graph["tvl_end_usd"], onchain_tvl_usd)
    if difference is None:
        raise InvalidDataError("Graph TVL comparison is unavailable")
    if difference <= float(base_config["graph_tvl_pass_pct"]):
        status = "PASS"
    elif difference <= float(base_config["graph_tvl_warn_pct"]):
        status = "PASS_WITH_TVL_INDEX_WARNING"
    else:
        status = "FAIL_TVL_INDEX_DIVERGENCE"
    return status, {
        "indexed_head": head,
        "has_indexing_errors": False,
        "tvl_difference_pct": difference,
        "graph_tvl_usd": graph["tvl_end_usd"],
        "onchain_tvl_usd": onchain_tvl_usd,
        "tvl_authority": "ON_CHAIN_ERC20_BALANCES",
    }


def evaluate_prepared_position(
    rpc: Rpc,
    prepared: PreparedPosition,
    config: BacktestConfig,
    base_config: Mapping[str, Any],
    graph_endpoint_url: str,
) -> list[dict]:
    """Read P1 only after T0 is locked, then apply M6, M7, M11, and M12."""
    end_tag = hex_int(prepared.plan.end_block)
    end_timestamp = block_timestamp(rpc, prepared.plan.end_block)
    if end_timestamp <= prepared.decision.start_timestamp:
        raise InvalidDataError("end timestamp must be after start timestamp")
    end_state = pool_state(rpc, prepared.plan.pool.address, end_tag)
    lower_end = fc.tick_state(
        rpc, prepared.plan.pool.address, prepared.lower_tick, end_tag
    )
    upper_end = fc.tick_state(
        rpc, prepared.plan.pool.address, prepared.upper_tick, end_tag
    )
    if not lower_end["initialized"] or not upper_end["initialized"]:
        raise InvalidDataError(
            "T0-selected tick boundary was uninitialized at P1; range was not replaced"
        )
    end_price = fc.weth_usd_from_state(
        end_state,
        "WETH",
        "USDC",
        prepared.token0_decimals,
        prepared.token1_decimals,
    )
    g0_end, g1_end = fc.fee_growth_globals(
        rpc, prepared.plan.pool.address, end_tag
    )
    inside_start = fc.fee_growth_inside(
        prepared.decision.start_tick,
        prepared.lower_tick,
        prepared.upper_tick,
        prepared.fee_growth_global0_start,
        prepared.fee_growth_global1_start,
        prepared.lower_state_start,
        prepared.upper_state_start,
    )
    inside_end = fc.fee_growth_inside(
        int(end_state["tick"]),
        prepared.lower_tick,
        prepared.upper_tick,
        g0_end,
        g1_end,
        lower_end,
        upper_end,
    )
    fees0_raw = prepared.liquidity * fc.u256(inside_end[0] - inside_start[0]) // fc.Q128
    fees1_raw = prepared.liquidity * fc.u256(inside_end[1] - inside_start[1]) // fc.Q128
    fees0 = fees0_raw / 10 ** prepared.token0_decimals
    fees1 = fees1_raw / 10 ** prepared.token1_decimals
    captured_fees = fees0 * end_price + fees1

    il_input = build_position_input(
        initial_price=prepared.decision.start_price,
        end_price=end_price,
        lower_price=prepared.lower_price,
        upper_price=prepared.upper_price,
        liquidity=prepared.liquidity,
        token0_decimals=prepared.token0_decimals,
        token1_decimals=prepared.token1_decimals,
        valuation_currency="USD",
        token0_symbol="WETH",
        token1_symbol="USDC",
        initial_sqrt_price_x96=prepared.decision.start_sqrt_price_x96,
        end_sqrt_price_x96=int(end_state["sqrtPriceX96"]),
        lower_sqrt_price_x96=prepared.lower_sqrt_price_x96,
        upper_sqrt_price_x96=prepared.upper_sqrt_price_x96,
    )
    il_result = calculate_impermanent_loss(il_input)
    cycle = _historical_cycle_cost(
        rpc,
        prepared,
        end_state,
        end_price,
        fees0,
        fees1,
        base_config,
        config,
    )
    balance0 = erc20_balance_of(
        rpc, prepared.token0_address, prepared.plan.pool.address, end_tag
    ) / 10 ** prepared.token0_decimals
    balance1 = erc20_balance_of(
        rpc, prepared.token1_address, prepared.plan.pool.address, end_tag
    ) / 10 ** prepared.token1_decimals
    onchain_tvl = balance0 * end_price + balance1
    validation_status, graph = _graph_validation(
        graph_endpoint_url, prepared, onchain_tvl, base_config
    )
    if validation_status == "FAIL_TVL_INDEX_DIVERGENCE":
        raise InvalidDataError(
            "Graph TVL divergence exceeded the unchanged warning threshold"
        )

    duration_minutes = (end_timestamp - prepared.decision.start_timestamp) / 60.0
    context = AnalyticalContext(
        initial_capital_usd=config.capital_usd,
        start_block=prepared.plan.start_block,
        end_block=prepared.plan.end_block,
        observation_minutes=duration_minutes,
        pool=prepared.plan.pool.address,
        fee_tier_pct=prepared.plan.pool.fee_tier / 10_000.0,
        lower_price=prepared.lower_price,
        upper_price=prepared.upper_price,
        initial_price=prepared.decision.start_price,
        end_price=end_price,
        range_state=il_result.position_state.value,
        captured_fees_usd=captured_fees,
        il_usd=il_result.il_usd,
        il_percent=il_result.il_percent,
    )
    scenario_results = calculate_scenarios(
        context,
        cycle["balanced_inventory_usd"],
        cycle["usdc_round_trip_usd"],
    )
    records = []
    for scenario, result in scenario_results.items():
        records.append(
            {
                "window_id": prepared.plan.window_id,
                "ordinal": prepared.plan.ordinal,
                "classification": WindowClassification.VALID.value,
                "failure_reason": None,
                "pool": prepared.plan.pool.address,
                "pair": config.pair,
                "fee_tier": prepared.plan.pool.fee_tier,
                "fee_tier_pct": prepared.plan.pool.fee_tier / 10_000.0,
                "start_block": prepared.plan.start_block,
                "end_block": prepared.plan.end_block,
                "start_timestamp": prepared.decision.start_timestamp,
                "end_timestamp": end_timestamp,
                "duration_minutes": duration_minutes,
                "initial_price": prepared.decision.start_price,
                "end_price": end_price,
                "price_change_pct": float(il_result.price_change_pct),
                "lower_tick": prepared.lower_tick,
                "upper_tick": prepared.upper_tick,
                "range_low": prepared.lower_price,
                "range_high": prepared.upper_price,
                "range_state": il_result.position_state.value,
                "initial_capital_usd": config.capital_usd,
                "capital_deployed_usd": prepared.deployed_value_usd,
                "captured_fees_usd": float(result.captured_fees_usd),
                "full_cycle_cost_usd": float(result.full_cycle_cost_usd),
                "il_usd": float(result.il_usd),
                "il_percent": float(result.il_percent),
                "il_loss_usd": float(result.il_loss_usd),
                "net_opportunity_usd": float(result.net_opportunity_usd),
                "net_opportunity_percent": float(result.net_opportunity_percent),
                "scenario": scenario.value,
                "scenario_baseline": result.baseline,
                "result": result.state.value,
                "reconciles": result.reconciles,
                "source_health": {
                    "base_rpc": "PASS",
                    "onchain_erc20_tvl": "PASS",
                    "graph": "PASS",
                },
                "validation_status": validation_status,
                "validation_evidence": graph,
                "config_id": config.config_id,
                "config_fingerprint": config.fingerprint,
                "decision_fingerprint": prepared.decision_fingerprint,
                "range_policy": asdict(config.range_policy),
                "cost_evidence": cycle,
            }
        )
    return records


def invalid_records(
    plan: WindowPlan,
    config: BacktestConfig,
    classification: WindowClassification,
    reason: str,
) -> list[dict]:
    """Represent every failed attempt explicitly for both economic scenarios."""
    base = {
        "window_id": plan.window_id,
        "ordinal": plan.ordinal,
        "classification": classification.value,
        "failure_reason": reason,
        "pool": plan.pool.address,
        "pair": config.pair,
        "fee_tier": plan.pool.fee_tier,
        "fee_tier_pct": plan.pool.fee_tier / 10_000.0,
        "start_block": plan.start_block,
        "end_block": plan.end_block,
        "start_timestamp": None,
        "end_timestamp": None,
        "duration_minutes": None,
        "initial_price": None,
        "end_price": None,
        "price_change_pct": None,
        "lower_tick": None,
        "upper_tick": None,
        "range_low": None,
        "range_high": None,
        "range_state": None,
        "initial_capital_usd": config.capital_usd,
        "capital_deployed_usd": None,
        "captured_fees_usd": None,
        "full_cycle_cost_usd": None,
        "il_usd": None,
        "il_percent": None,
        "il_loss_usd": None,
        "net_opportunity_usd": None,
        "net_opportunity_percent": None,
        "result": NetResultState.INVALID.value,
        "reconciles": False,
        "source_health": {
            "base_rpc": "UNKNOWN" if classification != WindowClassification.SOURCE_ERROR else "FAIL",
            "onchain_erc20_tvl": "NOT_VALIDATED",
            "graph": "INDEX_LAG" if classification == WindowClassification.INDEX_LAG else "NOT_VALIDATED",
        },
        "validation_status": classification.value,
        "validation_evidence": None,
        "config_id": config.config_id,
        "config_fingerprint": config.fingerprint,
        "decision_fingerprint": None,
        "range_policy": asdict(config.range_policy),
        "cost_evidence": None,
    }
    rows = []
    for scenario in OpportunityScenario:
        row = dict(base)
        row["scenario"] = scenario.value
        row["scenario_baseline"] = None
        rows.append(row)
    return rows


def classify_exception(exc: Exception) -> WindowClassification:
    if isinstance(exc, IndexLagError):
        return WindowClassification.INDEX_LAG
    if isinstance(exc, InsufficientActivityError):
        return WindowClassification.INSUFFICIENT_ACTIVITY
    if isinstance(exc, InvalidDataError):
        return WindowClassification.INVALID_DATA
    if isinstance(exc, SourceError):
        return WindowClassification.SOURCE_ERROR
    return WindowClassification.OTHER_EXPLICIT_REASON


def safe_failure_reason(exc: Exception) -> str:
    """Return an explicit reason without leaking endpoints, keys, or payloads."""
    if isinstance(exc, (InvalidDataError, InsufficientActivityError, SourceError, IndexLagError)):
        return str(exc)
    return f"{type(exc).__name__}: historical window failed"


def _percentile(values: Sequence[float], percentile: float) -> Optional[float]:
    if not values:
        return None
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    rank = (len(ordered) - 1) * percentile
    lower = math.floor(rank)
    upper = math.ceil(rank)
    if lower == upper:
        return ordered[lower]
    weight = rank - lower
    return ordered[lower] * (1 - weight) + ordered[upper] * weight


def aggregate_scenario(
    records: Sequence[Mapping[str, Any]], percentile_min_sample: int = 10
) -> dict:
    attempted = len(records)
    valid = [r for r in records if r["classification"] == WindowClassification.VALID.value]
    invalid = [r for r in records if r["classification"] != WindowClassification.VALID.value]
    nets = [float(r["net_opportunity_usd"]) for r in valid]
    positive = sum(r["result"] == NetResultState.NET_POSITIVE.value for r in valid)
    neutral = sum(r["result"] == NetResultState.NET_NEUTRAL.value for r in valid)
    negative = sum(r["result"] == NetResultState.NET_NEGATIVE.value for r in valid)
    best = max(valid, key=lambda r: r["net_opportunity_usd"]) if valid else None
    worst = min(valid, key=lambda r: r["net_opportunity_usd"]) if valid else None
    supports_percentiles = len(valid) >= percentile_min_sample
    reasons: dict[str, int] = {}
    for row in invalid:
        key = row["classification"]
        reasons[key] = reasons.get(key, 0) + 1
    return {
        "attempted_windows": attempted,
        "valid_windows": len(valid),
        "invalid_windows": len(invalid),
        "invalid_reasons": reasons,
        "net_positive_count": positive,
        "net_neutral_count": neutral,
        "net_negative_count": negative,
        "historical_positive_window_share_pct": positive / len(valid) * 100 if valid else None,
        "total_net_opportunity_usd": sum(nets) if nets else None,
        "average_net_opportunity_usd": statistics.fmean(nets) if nets else None,
        "median_net_opportunity_usd": statistics.median(nets) if nets else None,
        "best_window": {
            "window_id": best["window_id"],
            "net_opportunity_usd": best["net_opportunity_usd"],
        } if best else None,
        "worst_window": {
            "window_id": worst["window_id"],
            "net_opportunity_usd": worst["net_opportunity_usd"],
        } if worst else None,
        "p10_usd": _percentile(nets, 0.10) if supports_percentiles else None,
        "p25_usd": _percentile(nets, 0.25) if supports_percentiles else None,
        "p75_usd": _percentile(nets, 0.75) if supports_percentiles else None,
        "p90_usd": _percentile(nets, 0.90) if supports_percentiles else None,
        "average_captured_fees_usd": statistics.fmean(
            float(r["captured_fees_usd"]) for r in valid
        ) if valid else None,
        "average_cycle_cost_usd": statistics.fmean(
            float(r["full_cycle_cost_usd"]) for r in valid
        ) if valid else None,
        "average_il_loss_usd": statistics.fmean(
            float(r["il_loss_usd"]) for r in valid
        ) if valid else None,
        "cumulative": {
            "label": "HISTORICAL ANALYTICAL SERIES - NOT ACTUAL PORTFOLIO PERFORMANCE",
            "capital_policy": "CONSTANT_NOMINAL_NO_COMPOUNDING",
            "sum_net_opportunity_usd": sum(nets) if nets else None,
        },
    }


def aggregate_records(
    records: Sequence[Mapping[str, Any]], percentile_min_sample: int = 10
) -> dict:
    result: dict[str, Any] = {}
    for scenario in OpportunityScenario:
        rows = [r for r in records if r["scenario"] == scenario.value]
        result[scenario.value] = aggregate_scenario(rows, percentile_min_sample)
    tiers = sorted({int(r["fee_tier"]) for r in records})
    result["by_fee_tier"] = {
        str(tier): {
            scenario.value: aggregate_scenario(
                [
                    r for r in records
                    if int(r["fee_tier"]) == tier and r["scenario"] == scenario.value
                ],
                percentile_min_sample,
            )
            for scenario in OpportunityScenario
        }
        for tier in tiers
    }
    return result


def validate_aggregate_reconciliation(records: Sequence[Mapping[str, Any]], aggregates: Mapping[str, Any]) -> bool:
    for scenario in OpportunityScenario:
        rows = [r for r in records if r["scenario"] == scenario.value]
        summary = aggregates[scenario.value]
        if summary["attempted_windows"] != len(rows):
            return False
        valid = [r for r in rows if r["classification"] == WindowClassification.VALID.value]
        if summary["valid_windows"] != len(valid):
            return False
        if summary["invalid_windows"] != len(rows) - len(valid):
            return False
        if valid and abs(
            summary["total_net_opportunity_usd"]
            - sum(float(r["net_opportunity_usd"]) for r in valid)
        ) > 1e-12:
            return False
        for row in valid:
            if not row["reconciles"]:
                return False
            expected = (
                Decimal(str(row["captured_fees_usd"]))
                - Decimal(str(row["full_cycle_cost_usd"]))
                - Decimal(str(row["il_loss_usd"]))
            )
            if abs(expected - Decimal(str(row["net_opportunity_usd"]))) > Decimal("1e-12"):
                return False
    return True


def m12_regression() -> dict:
    report_path = project_root() / "reports" / "net_opportunity_m12.json"
    if not report_path.exists():
        raise RuntimeError("M12 regression report is missing")
    payload = json.loads(report_path.read_text())
    balanced = payload["scenarios"][OpportunityScenario.BALANCED_INVENTORY.value]
    usdc = payload["scenarios"][OpportunityScenario.USDC_ROUND_TRIP.value]
    expected = {
        "pool": "0xb4cb800910b228ed3d0834cf79d697127bbb00e5",
        "start_block": 49998329,
        "end_block": 49998929,
        "balanced_net_usd": -0.01829842646287251,
        "usdc_round_trip_net_usd": -0.17137832255502932,
    }
    actual = {
        "pool": payload["context"]["pool"],
        "start_block": payload["context"]["start_block"],
        "end_block": payload["context"]["end_block"],
        "balanced_net_usd": balanced["net_opportunity_usd"],
        "usdc_round_trip_net_usd": usdc["net_opportunity_usd"],
    }
    passes = (
        actual["pool"].lower() == expected["pool"]
        and actual["start_block"] == expected["start_block"]
        and actual["end_block"] == expected["end_block"]
        and abs(actual["balanced_net_usd"] - expected["balanced_net_usd"]) < 1e-9
        and abs(actual["usdc_round_trip_net_usd"] - expected["usdc_round_trip_net_usd"]) < 1e-9
    )
    return {"status": "PASS" if passes else "FAIL", "expected": expected, "actual": actual}


def _git_commit() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=project_root(),
            text=True,
        ).strip()
    except Exception:
        return "UNAVAILABLE"


def run_backtest(
    config_path: Optional[Path] = None,
    output_path: Optional[Path] = None,
    max_windows: Optional[int] = None,
) -> dict:
    config = load_backtest_config(config_path)
    base_config = json.loads(
        (project_root() / "config" / "config.example.json").read_text()
    )
    graph_key = os.environ.get("GRAPH_API_KEY", "").strip()
    if config.graph_validation_required and not graph_key:
        raise SourceError("GRAPH_API_KEY is required for M13 validation")
    endpoint = graph_endpoint(graph_key, base_config["graph_subgraph_id"])
    rpc = connect_base(base_config)
    plans = build_window_plans(config, max_windows)
    records: list[dict] = []
    for index, plan in enumerate(plans, start=1):
        try:
            prepared = prepare_position_at_t0(rpc, plan, config, base_config)
            rows = evaluate_prepared_position(
                rpc, prepared, config, base_config, endpoint
            )
        except Exception as exc:
            classification = classify_exception(exc)
            rows = invalid_records(
                plan, config, classification, safe_failure_reason(exc)
            )
        records.extend(rows)
        print(
            f"M13 progress {index}/{len(plans)} | {plan.window_id} | "
            f"{rows[0]['classification']}",
            flush=True,
        )

    aggregates = aggregate_records(records, config.percentile_min_sample)
    aggregate_pass = validate_aggregate_reconciliation(records, aggregates)
    metadata = {
        "project_version": __version__,
        "git_commit": _git_commit(),
        "run_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "chain_id": config.chain_id,
        "pool_addresses": [pool.address for pool in config.pools],
        "block_range": {
            "start": plans[0].start_block,
            "end": plans[-1].end_block,
        },
        "window_block_span": config.window_block_span,
        "configured_windows": config.attempted_windows,
        "executed_windows": len(plans),
        "bounded_max_windows_override": max_windows,
        "sampling_method": config.sampling_method,
        "range_policy": asdict(config.range_policy),
        "capital_assumption_usd": config.capital_usd,
        "capital_policy": "CONSTANT_NOMINAL_NO_COMPOUNDING",
        "configuration_snapshot": config.snapshot(),
        "configuration_fingerprint": config.fingerprint,
        "graph_key_persisted": False,
    }
    output = {
        "model": "M13_HISTORICAL_BACKTEST",
        "historical_interpretation": (
            "HISTORICAL ANALYTICAL SERIES - NOT ACTUAL PORTFOLIO PERFORMANCE; "
            "positive-window share is not a probability of future success"
        ),
        "prediction": False,
        "recommendation": False,
        "capital_signal": "NOT_READY_FOR_CAPITAL_ACTION",
        "metadata": metadata,
        "m12_regression": m12_regression(),
        "lookahead_protection": {
            "status": "PASS",
            "control": (
                "T0 position is prepared and fingerprinted before P1 reads; "
                "range bitmap/state reads use the start block only"
            ),
        },
        "aggregate_reconciliation": "PASS" if aggregate_pass else "FAIL",
        "aggregates": aggregates,
        "records": records,
    }
    output_path = output_path or project_root() / "reports" / "historical_backtest_m13.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(output, indent=2))
    return output


def _print_summary(payload: Mapping[str, Any]) -> None:
    metadata = payload["metadata"]
    print("=" * 78)
    print("TREASURE HUNTER | M13 | HISTORICAL BACKTEST")
    print(payload["historical_interpretation"])
    print(
        f"Blocks: {metadata['block_range']['start']} -> "
        f"{metadata['block_range']['end']}"
    )
    for scenario in OpportunityScenario:
        row = payload["aggregates"][scenario.value]
        print()
        print(scenario.value)
        print(
            f"Attempted {row['attempted_windows']} | Valid {row['valid_windows']} | "
            f"Invalid {row['invalid_windows']}"
        )
        print(
            f"Positive {row['net_positive_count']} | Neutral {row['net_neutral_count']} | "
            f"Negative {row['net_negative_count']}"
        )
        print(f"Total net: {row['total_net_opportunity_usd']}")
    print()
    print(f"M12 regression: {payload['m12_regression']['status']}")
    print(f"Aggregate reconciliation: {payload['aggregate_reconciliation']}")
    print("M14: LOCKED")
    print("CAPITAL SIGNAL: NOT READY FOR CAPITAL ACTION")
    print("=" * 78)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Read-only M13 historical WETH/USDC replay"
    )
    parser.add_argument("--config", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--max-windows", type=int)
    args = parser.parse_args()
    payload = run_backtest(args.config, args.output, args.max_windows)
    _print_summary(payload)


if __name__ == "__main__":
    main()
