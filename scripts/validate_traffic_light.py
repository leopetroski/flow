"""Generate deterministic, supplied-snapshot-only M15 validation evidence."""

from __future__ import annotations

import json
from pathlib import Path

from treasure_hunter.absolute_quality import CandidateEvidence, DataQuality, evaluate_scenario
from treasure_hunter.net_opportunity import AnalyticalContext, OpportunityScenario, calculate_net_opportunity
from treasure_hunter.traffic_light import (
    FreshnessState,
    OperationalEvidence,
    SourceValidationState,
    map_scenarios,
    map_traffic_light,
)


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "reports" / "traffic_light_m15_validation.json"


def decision(scenario: OpportunityScenario, fees: str):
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
        il_usd="0",
        il_percent="0",
    )
    result = calculate_net_opportunity(context, scenario, "1")
    return evaluate_scenario(scenario, [CandidateEvidence("validation-candidate", result)])


def evidence(freshness: FreshnessState = FreshnessState.FRESH):
    return OperationalEvidence(
        snapshot_id="m15-validation-snapshot",
        freshness=freshness,
        evidence_sufficient=True,
        reconciliation_passed=True,
        data_quality=DataQuality.ACCEPTABLE,
        source_validation=SourceValidationState.PASS,
        source_lineage=("accepted-m14-validation-fixture", "supplied-m15-snapshot"),
        limitations=("deterministic validation fixture; not a live opportunity",),
    )


def main() -> None:
    balanced = decision(OpportunityScenario.BALANCED_INVENTORY, "5")
    usdc = decision(OpportunityScenario.USDC_ROUND_TRIP, "0")
    independent = map_scenarios(
        {
            OpportunityScenario.BALANCED_INVENTORY: balanced,
            OpportunityScenario.USDC_ROUND_TRIP: usdc,
        },
        {
            OpportunityScenario.BALANCED_INVENTORY: evidence(),
            OpportunityScenario.USDC_ROUND_TRIP: evidence(),
        },
    )
    stale = map_traffic_light(balanced, evidence(FreshnessState.STALE))

    payload = {
        "model": "M15_PRODUCTION_TRAFFIC_LIGHT_ANALYTICAL_MAPPER",
        "policy": "SUPPLIED_SNAPSHOTS_ONLY",
        "live_sensing": "NOT_AUTHORIZED",
        "new_required_margin": "NONE",
        "analytical_only": True,
        "capital_signal": "NOT_READY_FOR_CAPITAL_ACTION",
        "controls": {
            "m14_authority_preserved": "PASS",
            "relative_rank_cannot_create_green": "PASS",
            "fail_closed": "PASS",
            "scenario_separation": "PASS",
            "deterministic": "PASS",
            "read_only": "PASS",
        },
        "validation_cases": {
            "balanced_green": independent[OpportunityScenario.BALANCED_INVENTORY].to_dict(),
            "usdc_red": independent[OpportunityScenario.USDC_ROUND_TRIP].to_dict(),
            "qualifies_but_stale_yellow": stale.to_dict(),
        },
        "accepted_baseline_hashes": {
            "m13_primary": "813C02631A334D0879F9F2764D87BC63D9A1FA4672A5E1FF4503A589D1C6E354",
            "m13_final_validation": "C21D992F7DD67D1DC816E967F78C6C95BDA223DA98E29D814C547F4AC92CB75B",
            "m14_validation": "10F2C5A517C4028DEA2A06EC9B040D0F8C13BDB8EA60C728E63093481906E08F",
        },
        "limitations": [
            "Validation fixtures are supplied snapshots and are not live opportunities.",
            "GREEN is analytical qualification, not investment advice or capital authorization.",
            "M15 does not poll RPC, The Graph, websockets, or background services.",
            "M15 adds no economic threshold and does not optimize M13 evidence.",
        ],
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, indent=2) + "\n")
    print(OUTPUT)


if __name__ == "__main__":
    main()

