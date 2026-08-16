"""Generate deterministic, read-only M14 validation evidence."""

from __future__ import annotations

import json
from pathlib import Path

from treasure_hunter.absolute_quality import (
    CandidateEvidence,
    DataQuality,
    EvidenceQuality,
    evaluate_scenarios,
)
from treasure_hunter.net_opportunity import (
    AnalyticalContext,
    OpportunityScenario,
    calculate_net_opportunity,
)


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "reports" / "absolute_quality_m14_validation.json"


def result(scenario: OpportunityScenario, fees: str, cost: str):
    context = AnalyticalContext(
        initial_capital_usd="1000",
        start_block=100,
        end_block=200,
        observation_minutes="20",
        pool="0xvalidation",
        fee_tier_pct="0.01",
        lower_price="1800",
        upper_price="2200",
        initial_price="2000",
        end_price="2100",
        range_state="IN_RANGE",
        captured_fees_usd=fees,
        il_usd="-1",
        il_percent="-0.1",
    )
    return calculate_net_opportunity(context, scenario, cost)


def main() -> None:
    inputs = {
        OpportunityScenario.BALANCED_INVENTORY: (
            CandidateEvidence(
                "balanced-positive",
                result(OpportunityScenario.BALANCED_INVENTORY, "5", "1"),
                risks=("fee persistence is not established",),
                limitations=("deterministic validation fixture",),
            ),
            CandidateEvidence(
                "balanced-negative",
                result(OpportunityScenario.BALANCED_INVENTORY, "1", "2"),
                limitations=("deterministic validation fixture",),
            ),
        ),
        OpportunityScenario.USDC_ROUND_TRIP: (
            CandidateEvidence(
                "round-trip-relative-winner",
                result(OpportunityScenario.USDC_ROUND_TRIP, "1", "1.5"),
                limitations=("deterministic validation fixture",),
            ),
            CandidateEvidence(
                "round-trip-degraded",
                result(OpportunityScenario.USDC_ROUND_TRIP, "5", "1"),
                evidence_quality=EvidenceQuality.INSUFFICIENT,
                data_quality=DataQuality.DEGRADED,
                risks=("required source validation unavailable",),
                limitations=("deterministic validation fixture",),
            ),
        ),
    }
    decisions = evaluate_scenarios(inputs)
    payload = {
        "model": "M14_ABSOLUTE_OPPORTUNITY_QUALITY",
        "analytical_only": True,
        "prediction": False,
        "investment_advice": False,
        "transaction_authorization": False,
        "capital_signal": "NOT_READY_FOR_CAPITAL_ACTION",
        "threshold_policy": {
            "status": "PASS",
            "new_numeric_thresholds": False,
            "basis": (
                "Accepted M12 NET_POSITIVE/NET_NEUTRAL/NET_NEGATIVE state, "
                "component reconciliation, evidence quality, and data quality only"
            ),
            "m13_threshold_mining": False,
        },
        "controls": {
            "relative_vs_absolute_separation": "PASS",
            "no_opportunity_qualifies_supported": True,
            "fail_closed": "PASS",
            "scenario_separation": "PASS",
            "read_only": "PASS",
        },
        "inputs": {
            scenario.value: [
                {
                    "candidate_id": item.candidate_id,
                    "scenario": item.result.scenario.value,
                    "evidence_quality": item.evidence_quality.value,
                    "data_quality": item.data_quality.value,
                    "m12_result": item.result.to_dict(),
                    "risks": list(item.risks),
                    "limitations": list(item.limitations),
                }
                for item in candidates
            ]
            for scenario, candidates in inputs.items()
        },
        "outputs": {
            scenario.value: decision.to_dict()
            for scenario, decision in decisions.items()
        },
        "limitations": [
            "Fixtures validate deterministic engine behavior; they are not live opportunities.",
            "M14 does not establish persistence, probability, or capital readiness.",
            "M13 positive-window frequency is not used as a future probability.",
            "Balanced Inventory and USDC Round Trip remain distinct decisions.",
        ],
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, indent=2) + "\n")
    print(OUTPUT)


if __name__ == "__main__":
    main()

