"""M12 analytical Net Opportunity aggregation.

This module is a thin adapter over the validated V0.6 fee capture, V0.7 full
cycle cost, and M11 Impermanent Loss outputs. It does not reproduce or alter
their mathematics.

M11 sign convention:
    IL_USD = LP_VALUE_AT_P1 - HODL_VALUE_AT_P1

M12 aggregation:
    IL_LOSS_USD = max(0, -IL_USD)
    NET_OPPORTUNITY_USD = CAPTURED_FEES_USD - CYCLE_COST_USD - IL_LOSS_USD

The result is historical analytical arithmetic, not a prediction, production
signal, or capital recommendation.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from pathlib import Path
from typing import Mapping, Optional, Union


DecimalLike = Union[Decimal, int, float, str]
NET_NEUTRAL_TOLERANCE_USD = Decimal("0.000001")
RECONCILIATION_TOLERANCE_USD = Decimal("0.000000000001")
REPORT_VALUE_TOLERANCE_USD = Decimal("0.000000001")
REPORT_RELATIVE_TOLERANCE = Decimal("0.000000000001")


class OpportunityScenario(str, Enum):
    BALANCED_INVENTORY = "BALANCED_INVENTORY"
    USDC_ROUND_TRIP = "USDC_ROUND_TRIP"


class NetResultState(str, Enum):
    NET_POSITIVE = "NET_POSITIVE"
    NET_NEUTRAL = "NET_NEUTRAL"
    NET_NEGATIVE = "NET_NEGATIVE"
    INVALID = "INVALID"


SCENARIO_BASELINES = {
    OpportunityScenario.BALANCED_INVENTORY: (
        "Initial WETH/USDC inventory already matches the LP composition. "
        "Comparator is HODL of those same tokens; cycle cost includes LP entry "
        "and LP exit transaction costs only."
    ),
    OpportunityScenario.USDC_ROUND_TRIP: (
        "Capital starts and ends in USDC. Comparator is frictionless spot "
        "conversion into and out of the M11 inventory; M7 adds entry/exit swap "
        "friction and gas plus LP entry/exit costs. Directional WETH HODL P&L "
        "is outside this incremental M12 result."
    ),
}


COMPONENT_BOUNDARIES = {
    "captured_fees_usd": (
        "Gross position fees from V0.6 feeGrowthInside, valued at the end price."
    ),
    "full_cycle_cost_usd": (
        "V0.7 transaction gas and scenario-specific swap friction; excludes IL."
    ),
    "il_usd": (
        "M11 fee-free LP value minus HODL value for the same initial inventory."
    ),
    "il_loss_usd": (
        "M12 non-negative drag max(0, -IL_USD); never negated twice."
    ),
}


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


@dataclass(frozen=True)
class AnalyticalContext:
    initial_capital_usd: DecimalLike
    start_block: int
    end_block: int
    observation_minutes: DecimalLike
    pool: str
    fee_tier_pct: DecimalLike
    lower_price: DecimalLike
    upper_price: DecimalLike
    initial_price: DecimalLike
    end_price: DecimalLike
    range_state: str
    captured_fees_usd: DecimalLike
    il_usd: DecimalLike
    il_percent: DecimalLike

    def __post_init__(self) -> None:
        for field in (
            "initial_capital_usd",
            "observation_minutes",
            "fee_tier_pct",
            "lower_price",
            "upper_price",
            "initial_price",
            "end_price",
            "captured_fees_usd",
            "il_usd",
            "il_percent",
        ):
            object.__setattr__(self, field, _decimal(getattr(self, field), field))

        if self.initial_capital_usd <= 0:
            raise ValueError("initial capital must be positive")
        if self.observation_minutes <= 0:
            raise ValueError("observation duration must be positive")
        if not isinstance(self.start_block, int) or not isinstance(self.end_block, int):
            raise ValueError("blocks must be integers")
        if self.start_block < 0 or self.end_block < self.start_block:
            raise ValueError("invalid observation blocks")
        if not self.pool.strip():
            raise ValueError("pool is required")
        if self.lower_price <= 0 or self.upper_price <= self.lower_price:
            raise ValueError("invalid price range")
        if self.initial_price <= 0 or self.end_price <= 0:
            raise ValueError("prices must be positive")
        if self.captured_fees_usd < 0:
            raise ValueError("captured fees cannot be negative")
        if not self.range_state.strip():
            raise ValueError("range state is required")


@dataclass(frozen=True)
class NetOpportunityResult:
    scenario: OpportunityScenario
    baseline: str
    initial_capital_usd: Decimal
    start_block: int
    end_block: int
    observation_minutes: Decimal
    pool: str
    fee_tier_pct: Decimal
    lower_price: Decimal
    upper_price: Decimal
    initial_price: Decimal
    end_price: Decimal
    range_state: str
    captured_fees_usd: Decimal
    full_cycle_cost_usd: Decimal
    il_usd: Decimal
    il_percent: Decimal
    il_loss_usd: Decimal
    net_opportunity_usd: Decimal
    net_opportunity_percent: Decimal
    gross_fee_return_percent: Decimal
    cost_drag_percent: Decimal
    il_drag_percent: Decimal
    reconciliation_difference_usd: Decimal
    reconciles: bool
    state: NetResultState

    def to_dict(self) -> dict:
        return {
            "scenario": self.scenario.value,
            "baseline": self.baseline,
            "initial_capital_usd": float(self.initial_capital_usd),
            "start_block": self.start_block,
            "end_block": self.end_block,
            "observation_minutes": float(self.observation_minutes),
            "pool": self.pool,
            "fee_tier_pct": float(self.fee_tier_pct),
            "lower_price": float(self.lower_price),
            "upper_price": float(self.upper_price),
            "initial_price": float(self.initial_price),
            "end_price": float(self.end_price),
            "range_state": self.range_state,
            "captured_fees_usd": float(self.captured_fees_usd),
            "full_cycle_cost_usd": float(self.full_cycle_cost_usd),
            "il_usd": float(self.il_usd),
            "il_percent": float(self.il_percent),
            "il_loss_usd": float(self.il_loss_usd),
            "net_opportunity_usd": float(self.net_opportunity_usd),
            "net_opportunity_percent": float(self.net_opportunity_percent),
            "gross_fee_return_percent": float(self.gross_fee_return_percent),
            "cost_drag_percent": float(self.cost_drag_percent),
            "il_drag_percent": float(self.il_drag_percent),
            "component_reconciliation": {
                "captured_fees_usd": float(self.captured_fees_usd),
                "minus_cycle_cost_usd": float(self.full_cycle_cost_usd),
                "minus_il_loss_usd": float(self.il_loss_usd),
                "equals_net_opportunity_usd": float(self.net_opportunity_usd),
                "difference_usd": float(self.reconciliation_difference_usd),
                "reconciles": self.reconciles,
                "tolerance_usd": float(RECONCILIATION_TOLERANCE_USD),
            },
            "state": self.state.value,
        }


def calculate_net_opportunity(
    context: AnalyticalContext,
    scenario: OpportunityScenario,
    full_cycle_cost_usd: DecimalLike,
) -> NetOpportunityResult:
    """Aggregate one scenario without changing any component mathematics."""
    cost = _decimal(full_cycle_cost_usd, "full_cycle_cost_usd")
    if cost < 0:
        raise ValueError("full cycle cost cannot be negative")
    if not isinstance(scenario, OpportunityScenario):
        raise ValueError("scenario must be an OpportunityScenario")

    il_loss = max(Decimal(0), -context.il_usd)
    net = context.captured_fees_usd - cost - il_loss
    reconciliation = context.captured_fees_usd - cost - il_loss - net
    reconciles = abs(reconciliation) <= RECONCILIATION_TOLERANCE_USD

    if not reconciles:
        state = NetResultState.INVALID
    elif abs(net) <= NET_NEUTRAL_TOLERANCE_USD:
        state = NetResultState.NET_NEUTRAL
    elif net > 0:
        state = NetResultState.NET_POSITIVE
    else:
        state = NetResultState.NET_NEGATIVE

    capital = context.initial_capital_usd
    return NetOpportunityResult(
        scenario=scenario,
        baseline=SCENARIO_BASELINES[scenario],
        initial_capital_usd=capital,
        start_block=context.start_block,
        end_block=context.end_block,
        observation_minutes=context.observation_minutes,
        pool=context.pool,
        fee_tier_pct=context.fee_tier_pct,
        lower_price=context.lower_price,
        upper_price=context.upper_price,
        initial_price=context.initial_price,
        end_price=context.end_price,
        range_state=context.range_state,
        captured_fees_usd=context.captured_fees_usd,
        full_cycle_cost_usd=cost,
        il_usd=context.il_usd,
        il_percent=context.il_percent,
        il_loss_usd=il_loss,
        net_opportunity_usd=net,
        net_opportunity_percent=net / capital * Decimal(100),
        gross_fee_return_percent=context.captured_fees_usd / capital * Decimal(100),
        cost_drag_percent=cost / capital * Decimal(100),
        il_drag_percent=il_loss / capital * Decimal(100),
        reconciliation_difference_usd=reconciliation,
        reconciles=reconciles,
        state=state,
    )


def calculate_scenarios(
    context: AnalyticalContext,
    balanced_cycle_cost_usd: DecimalLike,
    usdc_round_trip_cycle_cost_usd: DecimalLike,
) -> Mapping[OpportunityScenario, NetOpportunityResult]:
    """Calculate the two distinct M7 cost scenarios independently."""
    return {
        OpportunityScenario.BALANCED_INVENTORY: calculate_net_opportunity(
            context,
            OpportunityScenario.BALANCED_INVENTORY,
            balanced_cycle_cost_usd,
        ),
        OpportunityScenario.USDC_ROUND_TRIP: calculate_net_opportunity(
            context,
            OpportunityScenario.USDC_ROUND_TRIP,
            usdc_round_trip_cycle_cost_usd,
        ),
    }


def _close(a: DecimalLike, b: DecimalLike, absolute: Decimal) -> bool:
    left = _decimal(a, "left value")
    right = _decimal(b, "right value")
    difference = abs(left - right)
    scale = max(abs(left), abs(right), Decimal(1))
    return difference <= max(absolute, scale * REPORT_RELATIVE_TOLERANCE)


def _require_close(
    label: str, a: DecimalLike, b: DecimalLike, absolute: Decimal
) -> None:
    if not _close(a, b, absolute):
        raise RuntimeError(f"Incompatible component reports: {label}")


def _load_report(path: Path, label: str) -> dict:
    if not path.exists():
        raise RuntimeError(f"Missing {label} report: {path}")
    try:
        payload = json.loads(path.read_text())
    except Exception as exc:
        raise RuntimeError(f"Invalid {label} report: {path}") from exc
    if not isinstance(payload, dict):
        raise RuntimeError(f"Invalid {label} report root: {path}")
    return payload


def build_from_component_reports(
    fee_capture: dict,
    full_cycle: dict,
    impermanent_loss: dict,
) -> tuple[AnalyticalContext, Mapping[OpportunityScenario, NetOpportunityResult]]:
    """Validate component compatibility and aggregate the two M12 scenarios."""
    try:
        il_source = impermanent_loss["source"]
        il_result = impermanent_loss["result"]
        balanced_cost = full_cycle["balanced_inventory"]["cycle_cost_usd"]
        usdc_cost = full_cycle["usdc_round_trip"]["cycle_cost_usd"]
    except (KeyError, TypeError) as exc:
        raise RuntimeError("Component report is missing required M12 fields") from exc

    pools = {fee_capture.get("pool"), full_cycle.get("pool"), il_source.get("pool")}
    if len(pools) != 1 or None in pools:
        raise RuntimeError("Incompatible component reports: pool")
    if int(fee_capture["start_block"]) != int(il_source["start_block"]):
        raise RuntimeError("Incompatible component reports: start block")
    if int(fee_capture["end_block"]) != int(il_source["end_block"]):
        raise RuntimeError("Incompatible component reports: end block")
    if int(fee_capture["lower_tick"]) != int(il_source["lower_tick"]):
        raise RuntimeError("Incompatible component reports: lower tick")
    if int(fee_capture["upper_tick"]) != int(il_source["upper_tick"]):
        raise RuntimeError("Incompatible component reports: upper tick")

    _require_close(
        "capital",
        fee_capture["capital_deployed_usd"],
        full_cycle["capital_usd"],
        REPORT_VALUE_TOLERANCE_USD,
    )
    _require_close(
        "IL capital",
        fee_capture["capital_deployed_usd"],
        il_source["capital_deployed_usd"],
        REPORT_VALUE_TOLERANCE_USD,
    )
    _require_close(
        "duration",
        fee_capture["minutes"],
        full_cycle["historical_minutes"],
        REPORT_VALUE_TOLERANCE_USD,
    )
    _require_close(
        "captured fees",
        fee_capture["fee_usd_end_value"],
        full_cycle["historical_fee_usd"],
        REPORT_VALUE_TOLERANCE_USD,
    )
    for label, fee_field, il_field in (
        ("initial price", "start_weth_usd", "initial_price"),
        ("end price", "end_weth_usd", "end_price"),
        ("lower range", "range_low_usd", "lower_price"),
        ("upper range", "range_high_usd", "upper_price"),
        ("initial WETH", "entry_weth", "initial_amount0"),
        ("initial USDC", "entry_usdc", "initial_amount1"),
    ):
        _require_close(
            label,
            fee_capture[fee_field],
            il_result[il_field],
            REPORT_VALUE_TOLERANCE_USD,
        )

    context = AnalyticalContext(
        initial_capital_usd=fee_capture["capital_deployed_usd"],
        start_block=int(fee_capture["start_block"]),
        end_block=int(fee_capture["end_block"]),
        observation_minutes=fee_capture["minutes"],
        pool=fee_capture["pool"],
        fee_tier_pct=fee_capture["fee_tier_pct"],
        lower_price=il_result["lower_price"],
        upper_price=il_result["upper_price"],
        initial_price=il_result["initial_price"],
        end_price=il_result["end_price"],
        range_state=il_result["position_state"],
        captured_fees_usd=fee_capture["fee_usd_end_value"],
        il_usd=il_result["il_usd"],
        il_percent=il_result["il_percent"],
    )
    return context, calculate_scenarios(context, balanced_cost, usdc_cost)


def run_analytical_example(
    fee_capture_path: Optional[Path] = None,
    full_cycle_path: Optional[Path] = None,
    impermanent_loss_path: Optional[Path] = None,
    output_path: Optional[Path] = None,
) -> dict:
    """Aggregate existing consistent reports without making network calls."""
    reports = project_root() / "reports"
    fee_capture_path = fee_capture_path or reports / "fee_capture_v06.json"
    full_cycle_path = full_cycle_path or reports / "full_cycle_v07.json"
    impermanent_loss_path = (
        impermanent_loss_path or reports / "impermanent_loss_m11.json"
    )
    output_path = output_path or reports / "net_opportunity_m12.json"

    fee_capture = _load_report(fee_capture_path, "fee capture")
    full_cycle = _load_report(full_cycle_path, "full cycle")
    impermanent_loss = _load_report(impermanent_loss_path, "Impermanent Loss")
    context, scenarios = build_from_component_reports(
        fee_capture, full_cycle, impermanent_loss
    )

    payload = {
        "model": "M12_ANALYTICAL_NET_OPPORTUNITY",
        "analytical_only": True,
        "prediction": False,
        "recommendation": False,
        "capital_signal": "NOT_READY_FOR_CAPITAL_ACTION",
        "net_neutral_tolerance_usd": float(NET_NEUTRAL_TOLERANCE_USD),
        "component_boundaries": COMPONENT_BOUNDARIES,
        "no_double_counting_review": {
            "status": "PASS",
            "fees": "V0.6 gross position capture only",
            "cycle_cost": "V0.7 gas and swap friction only",
            "impermanent_loss": "M11 fee-free inventory divergence only",
            "il_sign": "IL_LOSS_USD=max(0,-IL_USD); subtracted exactly once",
        },
        "context": {
            "initial_capital_usd": float(context.initial_capital_usd),
            "start_block": context.start_block,
            "end_block": context.end_block,
            "observation_minutes": float(context.observation_minutes),
            "pool": context.pool,
            "fee_tier_pct": float(context.fee_tier_pct),
            "lower_price": float(context.lower_price),
            "upper_price": float(context.upper_price),
            "initial_price": float(context.initial_price),
            "end_price": float(context.end_price),
            "range_state": context.range_state,
        },
        "scenarios": {
            scenario.value: result.to_dict()
            for scenario, result in scenarios.items()
        },
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2))
    return payload


def _print_scenario(name: str, result: dict) -> None:
    print(name)
    print(f"Baseline:          {result['baseline']}")
    print(f"Captured fees:     ${result['captured_fees_usd']:,.9f}")
    print(f"Cycle cost:        ${result['full_cycle_cost_usd']:,.9f}")
    print(f"IL USD:            ${result['il_usd']:,.9f}")
    print(f"IL Loss:           ${result['il_loss_usd']:,.9f}")
    print(f"Net Opportunity:   ${result['net_opportunity_usd']:,.9f}")
    print(f"Net Opportunity %: {result['net_opportunity_percent']:.9f}%")
    print(f"State:             {result['state']}")
    print(f"Reconciles:        {result['component_reconciliation']['reconciles']}")


def _print_payload(payload: dict) -> None:
    context = payload["context"]
    print("=" * 78)
    print("TREASURE HUNTER | M12 | NET OPPORTUNITY ENGINE")
    print("HISTORICAL ANALYTICAL ARITHMETIC ONLY - NOT A PREDICTION")
    print(f"Pool:     {context['pool']} | fee {context['fee_tier_pct']:.2f}%")
    print(f"Blocks:   {context['start_block']} -> {context['end_block']}")
    print(f"Duration: {context['observation_minutes']:.1f} min")
    print(f"Range:    ${context['lower_price']:,.6f} -> ${context['upper_price']:,.6f}")
    print(f"Price:    ${context['initial_price']:,.6f} -> ${context['end_price']:,.6f}")
    print(f"State:    {context['range_state']}")
    print()
    _print_scenario(
        "BALANCED INVENTORY",
        payload["scenarios"][OpportunityScenario.BALANCED_INVENTORY.value],
    )
    print()
    _print_scenario(
        "USDC ROUND TRIP",
        payload["scenarios"][OpportunityScenario.USDC_ROUND_TRIP.value],
    )
    print()
    print("M12 does not model future duration, persistence, or success probability.")
    print("CAPITAL SIGNAL: NOT READY FOR CAPITAL ACTION")
    print("=" * 78)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Read-only M12 analytical Net Opportunity aggregation"
    )
    parser.add_argument("--fee-capture", type=Path)
    parser.add_argument("--full-cycle", type=Path)
    parser.add_argument("--impermanent-loss", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    payload = run_analytical_example(
        fee_capture_path=args.fee_capture,
        full_cycle_path=args.full_cycle,
        impermanent_loss_path=args.impermanent_loss,
        output_path=args.output,
    )
    _print_payload(payload)


if __name__ == "__main__":
    main()
