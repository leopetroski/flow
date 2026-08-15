"""Concentrated-liquidity Impermanent Loss for a hypothetical V3 position.

The module compares the same initial token inventory under two paths:

* LP: keep the original liquidity in the configured Uniswap V3 range.
* HODL: keep the initial token0 and token1 quantities outside the pool.

Prices are expressed as valuation-currency units per whole token0, while
token1 is valued at one valuation-currency unit. For WETH/USDC, this means
WETH/USD with USDC treated as USD at par, matching the existing V0.6 model.

IL value = LP value at P1 - HODL value at P1
IL percent = (LP value at P1 / HODL value at P1 - 1) * 100

Trading fees, captured fees, gas, swaps, slippage, entry/exit costs, and the
V0.7 full-cycle cost are deliberately excluded.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from decimal import Decimal, localcontext
from enum import Enum
from pathlib import Path
from typing import Optional, Union

from .cli import connect_base
from .fee_capture import Q96, amounts_for_liquidity, sqrt_ratio_at_tick
from .sensor import load_config
from .uniswap_v3 import pool_state


DecimalLike = Union[Decimal, int, float, str]
PRICE_SQRT_RELATIVE_TOLERANCE = Decimal("1e-12")
INITIAL_RAW_UNIT_TOLERANCE = 0


def project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _decimal(value: DecimalLike, field: str) -> Decimal:
    try:
        result = value if isinstance(value, Decimal) else Decimal(str(value))
    except Exception as exc:
        raise ValueError(f"{field} must be numeric") from exc
    if not result.is_finite():
        raise ValueError(f"{field} must be finite")
    return result


def _scale(decimals: int) -> Decimal:
    return Decimal(10) ** decimals


def _validate_decimals(decimals: int) -> None:
    if not isinstance(decimals, int) or isinstance(decimals, bool) or decimals < 0:
        raise ValueError("token decimals must be non-negative integers")


def human_amount(raw_amount: int, decimals: int) -> Decimal:
    """Convert an integer ERC20 quantity to whole-token units exactly."""
    if raw_amount < 0:
        raise ValueError("raw token amount cannot be negative")
    _validate_decimals(decimals)
    return Decimal(raw_amount) / _scale(decimals)


def raw_amount(amount: DecimalLike, decimals: int, field: str) -> int:
    """Convert whole-token units to integer ERC20 units without rounding."""
    value = _decimal(amount, field)
    if value < 0:
        raise ValueError(f"{field} cannot be negative")
    _validate_decimals(decimals)
    scaled = value * _scale(decimals)
    integral = scaled.to_integral_value()
    if scaled != integral:
        raise ValueError(f"{field} exceeds token decimal precision")
    return int(integral)


def sqrt_price_x96_from_price(
    price_token1_per_token0: DecimalLike,
    token0_decimals: int,
    token1_decimals: int,
) -> int:
    """Convert a human token1/token0 price to raw Uniswap ``sqrtPriceX96``."""
    price = _decimal(price_token1_per_token0, "price")
    if price <= 0:
        raise ValueError("price must be positive")
    _validate_decimals(token0_decimals)
    _validate_decimals(token1_decimals)

    with localcontext() as ctx:
        ctx.prec = 80
        raw_ratio = price * (Decimal(10) ** (token1_decimals - token0_decimals))
        sqrt_price = int(raw_ratio.sqrt() * Decimal(Q96))
    if sqrt_price <= 0:
        raise ValueError("price is too small for sqrtPriceX96")
    return sqrt_price


def price_from_sqrt_price_x96(
    sqrt_price_x96: int,
    token0_decimals: int,
    token1_decimals: int,
) -> Decimal:
    """Convert raw Uniswap ``sqrtPriceX96`` to whole token1 per token0."""
    if sqrt_price_x96 <= 0:
        raise ValueError("sqrtPriceX96 must be positive")
    _validate_decimals(token0_decimals)
    _validate_decimals(token1_decimals)
    with localcontext() as ctx:
        ctx.prec = 80
        raw_sqrt = Decimal(sqrt_price_x96) / Decimal(Q96)
        return (raw_sqrt * raw_sqrt) * (
            Decimal(10) ** (token0_decimals - token1_decimals)
        )


class PositionState(str, Enum):
    BELOW_RANGE = "BELOW_RANGE"
    IN_RANGE = "IN_RANGE"
    ABOVE_RANGE = "ABOVE_RANGE"


@dataclass(frozen=True)
class ImpermanentLossInput:
    initial_price: DecimalLike
    end_price: DecimalLike
    lower_price: DecimalLike
    upper_price: DecimalLike
    liquidity: int
    initial_amount0: DecimalLike
    initial_amount1: DecimalLike
    token0_decimals: int
    token1_decimals: int
    valuation_currency: str
    token0_symbol: str = "token0"
    token1_symbol: str = "token1"
    initial_sqrt_price_x96: Optional[int] = None
    end_sqrt_price_x96: Optional[int] = None
    lower_sqrt_price_x96: Optional[int] = None
    upper_sqrt_price_x96: Optional[int] = None

    def __post_init__(self) -> None:
        for field in (
            "initial_price",
            "end_price",
            "lower_price",
            "upper_price",
            "initial_amount0",
            "initial_amount1",
        ):
            object.__setattr__(self, field, _decimal(getattr(self, field), field))

        if self.initial_price <= 0 or self.end_price <= 0:
            raise ValueError("initial and end prices must be positive")
        if self.lower_price <= 0 or self.upper_price <= 0:
            raise ValueError("range prices must be positive")
        if self.lower_price >= self.upper_price:
            raise ValueError("lower price must be below upper price")
        if not isinstance(self.liquidity, int) or isinstance(self.liquidity, bool):
            raise ValueError("liquidity must be an integer")
        if self.liquidity <= 0:
            raise ValueError("liquidity must be positive")
        _validate_decimals(self.token0_decimals)
        _validate_decimals(self.token1_decimals)
        if self.initial_amount0 < 0 or self.initial_amount1 < 0:
            raise ValueError("initial token amounts cannot be negative")
        if not self.valuation_currency.strip():
            raise ValueError("valuation currency is required")

        for field in (
            "initial_sqrt_price_x96",
            "end_sqrt_price_x96",
            "lower_sqrt_price_x96",
            "upper_sqrt_price_x96",
        ):
            value = getattr(self, field)
            if value is not None and (not isinstance(value, int) or value <= 0):
                raise ValueError(f"{field} must be a positive integer")


@dataclass(frozen=True)
class ImpermanentLossResult:
    initial_price: Decimal
    end_price: Decimal
    price_change_pct: Decimal
    lower_price: Decimal
    upper_price: Decimal
    liquidity: int
    initial_amount0: Decimal
    initial_amount1: Decimal
    final_amount0: Decimal
    final_amount1: Decimal
    initial_amount0_raw: int
    initial_amount1_raw: int
    final_amount0_raw: int
    final_amount1_raw: int
    hodl_value: Decimal
    lp_value: Decimal
    il_usd: Decimal
    il_percent: Decimal
    position_state: PositionState
    valuation_currency: str
    token0_symbol: str
    token1_symbol: str

    def to_dict(self) -> dict:
        return {
            "initial_price": float(self.initial_price),
            "end_price": float(self.end_price),
            "price_change_pct": float(self.price_change_pct),
            "lower_price": float(self.lower_price),
            "upper_price": float(self.upper_price),
            "liquidity": self.liquidity,
            "initial_amount0": float(self.initial_amount0),
            "initial_amount1": float(self.initial_amount1),
            "final_amount0": float(self.final_amount0),
            "final_amount1": float(self.final_amount1),
            "initial_amount0_raw": self.initial_amount0_raw,
            "initial_amount1_raw": self.initial_amount1_raw,
            "final_amount0_raw": self.final_amount0_raw,
            "final_amount1_raw": self.final_amount1_raw,
            "hodl_value": float(self.hodl_value),
            "lp_value": float(self.lp_value),
            "il_usd": float(self.il_usd),
            "il_percent": float(self.il_percent),
            "position_state": self.position_state.value,
            "valuation_currency": self.valuation_currency,
            "token0_symbol": self.token0_symbol,
            "token1_symbol": self.token1_symbol,
        }


def _resolved_sqrt_price(
    exact: Optional[int], price: Decimal, token0_decimals: int, token1_decimals: int
) -> int:
    sqrt_price = exact or sqrt_price_x96_from_price(
        price, token0_decimals, token1_decimals
    )
    reconstructed = price_from_sqrt_price_x96(
        sqrt_price, token0_decimals, token1_decimals
    )
    relative_difference = abs(reconstructed - price) / price
    if relative_difference > PRICE_SQRT_RELATIVE_TOLERANCE:
        raise ValueError("declared price does not match exact sqrtPriceX96")
    return sqrt_price


def build_position_input(
    initial_price: DecimalLike,
    end_price: DecimalLike,
    lower_price: DecimalLike,
    upper_price: DecimalLike,
    liquidity: int,
    token0_decimals: int,
    token1_decimals: int,
    valuation_currency: str,
    token0_symbol: str = "token0",
    token1_symbol: str = "token1",
    initial_sqrt_price_x96: Optional[int] = None,
    end_sqrt_price_x96: Optional[int] = None,
    lower_sqrt_price_x96: Optional[int] = None,
    upper_sqrt_price_x96: Optional[int] = None,
) -> ImpermanentLossInput:
    """Build a consistent position input from liquidity and the initial price."""
    p0 = _decimal(initial_price, "initial_price")
    p1 = _decimal(end_price, "end_price")
    pl = _decimal(lower_price, "lower_price")
    pu = _decimal(upper_price, "upper_price")
    if not isinstance(liquidity, int) or isinstance(liquidity, bool) or liquidity <= 0:
        raise ValueError("liquidity must be a positive integer")
    sqrt0 = _resolved_sqrt_price(
        initial_sqrt_price_x96, p0, token0_decimals, token1_decimals
    )
    sqrt1 = _resolved_sqrt_price(
        end_sqrt_price_x96, p1, token0_decimals, token1_decimals
    )
    sqrt_lower = _resolved_sqrt_price(
        lower_sqrt_price_x96, pl, token0_decimals, token1_decimals
    )
    sqrt_upper = _resolved_sqrt_price(
        upper_sqrt_price_x96, pu, token0_decimals, token1_decimals
    )
    if sqrt_lower >= sqrt_upper:
        raise ValueError("lower sqrt price must be below upper sqrt price")
    initial0_raw, initial1_raw = amounts_for_liquidity(
        sqrt0, sqrt_lower, sqrt_upper, liquidity
    )
    return ImpermanentLossInput(
        initial_price=p0,
        end_price=p1,
        lower_price=pl,
        upper_price=pu,
        liquidity=liquidity,
        initial_amount0=human_amount(initial0_raw, token0_decimals),
        initial_amount1=human_amount(initial1_raw, token1_decimals),
        token0_decimals=token0_decimals,
        token1_decimals=token1_decimals,
        valuation_currency=valuation_currency,
        token0_symbol=token0_symbol,
        token1_symbol=token1_symbol,
        initial_sqrt_price_x96=sqrt0,
        end_sqrt_price_x96=sqrt1,
        lower_sqrt_price_x96=sqrt_lower,
        upper_sqrt_price_x96=sqrt_upper,
    )


def calculate_impermanent_loss(inputs: ImpermanentLossInput) -> ImpermanentLossResult:
    """Calculate fee-free concentrated-liquidity IL for the same inventory."""
    sqrt0 = _resolved_sqrt_price(
        inputs.initial_sqrt_price_x96,
        inputs.initial_price,
        inputs.token0_decimals,
        inputs.token1_decimals,
    )
    sqrt1 = _resolved_sqrt_price(
        inputs.end_sqrt_price_x96,
        inputs.end_price,
        inputs.token0_decimals,
        inputs.token1_decimals,
    )
    sqrt_lower = _resolved_sqrt_price(
        inputs.lower_sqrt_price_x96,
        inputs.lower_price,
        inputs.token0_decimals,
        inputs.token1_decimals,
    )
    sqrt_upper = _resolved_sqrt_price(
        inputs.upper_sqrt_price_x96,
        inputs.upper_price,
        inputs.token0_decimals,
        inputs.token1_decimals,
    )
    if sqrt_lower >= sqrt_upper:
        raise ValueError("lower sqrt price must be below upper sqrt price")

    supplied0_raw = raw_amount(
        inputs.initial_amount0, inputs.token0_decimals, "initial_amount0"
    )
    supplied1_raw = raw_amount(
        inputs.initial_amount1, inputs.token1_decimals, "initial_amount1"
    )
    expected0_raw, expected1_raw = amounts_for_liquidity(
        sqrt0, sqrt_lower, sqrt_upper, inputs.liquidity
    )
    if (
        abs(supplied0_raw - expected0_raw) > INITIAL_RAW_UNIT_TOLERANCE
        or abs(supplied1_raw - expected1_raw) > INITIAL_RAW_UNIT_TOLERANCE
    ):
        raise ValueError(
            "initial token inventory does not match liquidity at the initial price"
        )

    final0_raw, final1_raw = amounts_for_liquidity(
        sqrt1, sqrt_lower, sqrt_upper, inputs.liquidity
    )
    final0 = human_amount(final0_raw, inputs.token0_decimals)
    final1 = human_amount(final1_raw, inputs.token1_decimals)

    if sqrt1 <= sqrt_lower:
        state = PositionState.BELOW_RANGE
    elif sqrt1 >= sqrt_upper:
        state = PositionState.ABOVE_RANGE
    else:
        state = PositionState.IN_RANGE

    hodl_value = inputs.initial_amount0 * inputs.end_price + inputs.initial_amount1
    lp_value = final0 * inputs.end_price + final1
    if hodl_value <= 0:
        raise ValueError("HODL value must be positive")
    il_usd = lp_value - hodl_value
    il_percent = (lp_value / hodl_value - Decimal(1)) * Decimal(100)
    price_change_pct = (
        inputs.end_price / inputs.initial_price - Decimal(1)
    ) * Decimal(100)

    return ImpermanentLossResult(
        initial_price=inputs.initial_price,
        end_price=inputs.end_price,
        price_change_pct=price_change_pct,
        lower_price=inputs.lower_price,
        upper_price=inputs.upper_price,
        liquidity=inputs.liquidity,
        initial_amount0=inputs.initial_amount0,
        initial_amount1=inputs.initial_amount1,
        final_amount0=final0,
        final_amount1=final1,
        initial_amount0_raw=supplied0_raw,
        initial_amount1_raw=supplied1_raw,
        final_amount0_raw=final0_raw,
        final_amount1_raw=final1_raw,
        hodl_value=hodl_value,
        lp_value=lp_value,
        il_usd=il_usd,
        il_percent=il_percent,
        position_state=state,
        valuation_currency=inputs.valuation_currency,
        token0_symbol=inputs.token0_symbol,
        token1_symbol=inputs.token1_symbol,
    )


def _token_config(cfg: dict, address: str) -> dict:
    for symbol, row in cfg["tokens"].items():
        if row["address"].lower() == address.lower():
            return {"symbol": symbol, "decimals": int(row["decimals"])}
    raise RuntimeError(f"Token {address} is not configured")


def run_historical_example(
    fee_capture_report: Optional[Path] = None,
    config_path: Optional[Path] = None,
    output_path: Optional[Path] = None,
) -> dict:
    """Run one exact-block WETH/USDC IL example from the V0.6 report."""
    root = project_root()
    fee_capture_report = fee_capture_report or root / "reports" / "fee_capture_v06.json"
    config_path = config_path or root / "config" / "config.example.json"
    output_path = output_path or root / "reports" / "impermanent_loss_m11.json"
    if not fee_capture_report.exists():
        raise RuntimeError(
            "Missing fee-capture report. Run treasure_hunter.fee_capture first."
        )

    cfg = load_config(config_path)
    source = json.loads(fee_capture_report.read_text())
    required = (
        "pool",
        "start_block",
        "end_block",
        "liquidity",
        "lower_tick",
        "upper_tick",
        "capital_target_usd",
        "capital_deployed_usd",
    )
    missing = [field for field in required if field not in source]
    if missing:
        raise RuntimeError(f"Fee-capture report missing fields: {', '.join(missing)}")

    rpc = connect_base(cfg)
    start_block = int(source["start_block"])
    end_block = int(source["end_block"])
    start_state = pool_state(rpc, source["pool"], hex(start_block))
    end_state = pool_state(rpc, source["pool"], hex(end_block))
    token0 = _token_config(cfg, start_state["token0"])
    token1 = _token_config(cfg, start_state["token1"])
    if token0["symbol"].upper() != "WETH" or token1["symbol"].upper() != "USDC":
        raise RuntimeError(
            "Historical M11 example requires pool token0=WETH and token1=USDC"
        )

    sqrt0 = int(start_state["sqrtPriceX96"])
    sqrt1 = int(end_state["sqrtPriceX96"])
    sqrt_lower = sqrt_ratio_at_tick(int(source["lower_tick"]))
    sqrt_upper = sqrt_ratio_at_tick(int(source["upper_tick"]))
    decimals0 = token0["decimals"]
    decimals1 = token1["decimals"]
    p0 = price_from_sqrt_price_x96(sqrt0, decimals0, decimals1)
    p1 = price_from_sqrt_price_x96(sqrt1, decimals0, decimals1)
    lower = price_from_sqrt_price_x96(sqrt_lower, decimals0, decimals1)
    upper = price_from_sqrt_price_x96(sqrt_upper, decimals0, decimals1)

    inputs = build_position_input(
        initial_price=p0,
        end_price=p1,
        lower_price=lower,
        upper_price=upper,
        liquidity=int(source["liquidity"]),
        token0_decimals=decimals0,
        token1_decimals=decimals1,
        valuation_currency="USD",
        token0_symbol=token0["symbol"],
        token1_symbol=token1["symbol"],
        initial_sqrt_price_x96=sqrt0,
        end_sqrt_price_x96=sqrt1,
        lower_sqrt_price_x96=sqrt_lower,
        upper_sqrt_price_x96=sqrt_upper,
    )
    result = calculate_impermanent_loss(inputs)
    payload = {
        "model": "M11_FEE_FREE_IMPERMANENT_LOSS",
        "analytical_only": True,
        "capital_signal": "NOT_READY_FOR_CAPITAL_ACTION",
        "excluded": [
            "trading_fees",
            "captured_lp_fees",
            "gas",
            "swap_costs",
            "slippage",
            "entry_costs",
            "exit_costs",
            "full_cycle_cost",
        ],
        "source": {
            "pool": source["pool"],
            "start_block": start_block,
            "end_block": end_block,
            "lower_tick": int(source["lower_tick"]),
            "upper_tick": int(source["upper_tick"]),
            "capital_target_usd": float(source["capital_target_usd"]),
            "capital_deployed_usd": float(source["capital_deployed_usd"]),
        },
        "result": result.to_dict(),
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2))
    return payload


def _print_historical(payload: dict) -> None:
    result = payload["result"]
    source = payload["source"]
    print("=" * 74)
    print("TREASURE HUNTER | M11 | IMPERMANENT LOSS")
    print("ANALYTICAL HISTORICAL EXAMPLE ONLY")
    print(f"Blocks: {source['start_block']} -> {source['end_block']}")
    print(f"Initial price: ${result['initial_price']:,.6f}")
    print(f"End price:     ${result['end_price']:,.6f}")
    print(f"Price change:  {result['price_change_pct']:.6f}%")
    print(f"Range:         ${result['lower_price']:,.6f} -> ${result['upper_price']:,.6f}")
    print(
        f"Initial:       {result['initial_amount0']:.12f} {result['token0_symbol']} + "
        f"{result['initial_amount1']:.6f} {result['token1_symbol']}"
    )
    print(
        f"Final LP:      {result['final_amount0']:.12f} {result['token0_symbol']} + "
        f"{result['final_amount1']:.6f} {result['token1_symbol']}"
    )
    print(f"HODL value:    ${result['hodl_value']:,.6f}")
    print(f"LP value:      ${result['lp_value']:,.6f}")
    print(f"IL USD:        ${result['il_usd']:,.6f}")
    print(f"IL percent:    {result['il_percent']:.8f}%")
    print(f"Range state:   {result['position_state']}")
    print("Fees and all transaction/cycle costs are excluded.")
    print("CAPITAL SIGNAL: NOT READY FOR CAPITAL ACTION")
    print("=" * 74)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Read-only M11 concentrated-liquidity Impermanent Loss"
    )
    parser.add_argument("--fee-capture-report", type=Path)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    payload = run_historical_example(
        fee_capture_report=args.fee_capture_report,
        config_path=args.config,
        output_path=args.output,
    )
    _print_historical(payload)


if __name__ == "__main__":
    main()
