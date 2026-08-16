import hashlib
import unittest
from pathlib import Path

from treasure_hunter.absolute_quality import (
    CandidateEvidence,
    DataQuality,
    DecisionState,
    EvidenceQuality,
    evaluate_scenario,
)
from treasure_hunter.historical_backtest import load_backtest_config
from treasure_hunter.net_opportunity import (
    AnalyticalContext,
    OpportunityScenario,
    calculate_net_opportunity,
)
from treasure_hunter.traffic_light import (
    FreshnessState,
    OperationalEvidence,
    SourceValidationState,
    TrafficLight,
    map_scenarios,
    map_traffic_light,
)


ROOT = Path(__file__).resolve().parents[1]


class TrafficLightTests(unittest.TestCase):
    def m12_result(self, scenario, fees):
        context = AnalyticalContext(
            initial_capital_usd="1000",
            start_block=100,
            end_block=200,
            observation_minutes="20",
            pool="0xpool",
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
        return calculate_net_opportunity(context, scenario, "1")

    def decision(self, scenario=OpportunityScenario.BALANCED_INVENTORY, fees="5", **kwargs):
        candidate = CandidateEvidence("candidate", self.m12_result(scenario, fees), **kwargs)
        return evaluate_scenario(scenario, [candidate])

    def evidence(self, **kwargs):
        values = {
            "snapshot_id": "snapshot-1",
            "freshness": FreshnessState.FRESH,
            "evidence_sufficient": True,
            "reconciliation_passed": True,
            "data_quality": DataQuality.ACCEPTABLE,
            "source_validation": SourceValidationState.PASS,
            "source_lineage": ("accepted-m14-scenario", "supplied-snapshot"),
        }
        values.update(kwargs)
        return OperationalEvidence(**values)

    def test_qualifies_and_all_gates_pass_is_green(self):
        self.assertEqual(map_traffic_light(self.decision(), self.evidence()).traffic_light, TrafficLight.GREEN)

    def test_qualifies_and_stale_is_yellow(self):
        result = map_traffic_light(self.decision(), self.evidence(freshness=FreshnessState.STALE))
        self.assertEqual(result.traffic_light, TrafficLight.YELLOW)

    def test_qualifies_and_unknown_freshness_is_yellow(self):
        result = map_traffic_light(self.decision(), self.evidence(freshness=FreshnessState.UNKNOWN))
        self.assertEqual(result.traffic_light, TrafficLight.YELLOW)

    def test_qualifies_and_degraded_evidence_is_yellow(self):
        result = map_traffic_light(self.decision(), self.evidence(data_quality=DataQuality.DEGRADED))
        self.assertEqual(result.traffic_light, TrafficLight.YELLOW)

    def test_insufficient_m14_evidence_is_yellow(self):
        decision = self.decision(evidence_quality=EvidenceQuality.INSUFFICIENT)
        self.assertEqual(map_traffic_light(decision, self.evidence()).traffic_light, TrafficLight.YELLOW)

    def test_does_not_qualify_is_red_with_adequate_evidence(self):
        result = map_traffic_light(self.decision(fees="0"), self.evidence())
        self.assertEqual(result.traffic_light, TrafficLight.RED)

    def test_no_opportunity_qualifies_is_red(self):
        decision = self.decision(fees="0")
        self.assertEqual(decision.decision, DecisionState.NO_OPPORTUNITY_QUALIFIES)
        self.assertEqual(map_traffic_light(decision, self.evidence()).traffic_light, TrafficLight.RED)

    def test_relative_winner_with_absolute_reject_is_red(self):
        scenario = OpportunityScenario.BALANCED_INVENTORY
        candidates = [
            CandidateEvidence("winner", self.m12_result(scenario, "0.9")),
            CandidateEvidence("loser", self.m12_result(scenario, "0")),
        ]
        decision = evaluate_scenario(scenario, candidates)
        result = map_traffic_light(decision, self.evidence())
        self.assertEqual(result.relative_rank, 1)
        self.assertEqual(result.traffic_light, TrafficLight.RED)

    def test_missing_required_field_cannot_produce_green(self):
        with self.assertRaises(TypeError):
            OperationalEvidence(
                snapshot_id="incomplete",
                freshness=FreshnessState.FRESH,
                evidence_sufficient=True,
                reconciliation_passed=True,
                data_quality=DataQuality.ACCEPTABLE,
                source_validation=SourceValidationState.PASS,
            )

    def test_scenarios_remain_independent(self):
        balanced = self.decision(OpportunityScenario.BALANCED_INVENTORY, "5")
        usdc = self.decision(OpportunityScenario.USDC_ROUND_TRIP, "0")
        mapped = map_scenarios(
            {OpportunityScenario.BALANCED_INVENTORY: balanced, OpportunityScenario.USDC_ROUND_TRIP: usdc},
            {OpportunityScenario.BALANCED_INVENTORY: self.evidence(), OpportunityScenario.USDC_ROUND_TRIP: self.evidence()},
        )
        self.assertEqual(mapped[OpportunityScenario.BALANCED_INVENTORY].traffic_light, TrafficLight.GREEN)
        self.assertEqual(mapped[OpportunityScenario.USDC_ROUND_TRIP].traffic_light, TrafficLight.RED)

    def test_identical_inputs_produce_identical_output(self):
        decision, evidence = self.decision(), self.evidence()
        self.assertEqual(map_traffic_light(decision, evidence), map_traffic_light(decision, evidence))

    def test_no_transaction_or_capital_side_effect_api(self):
        import treasure_hunter.traffic_light as module
        forbidden = {"connect_wallet", "sign", "submit_transaction", "move_capital", "poll_rpc"}
        self.assertTrue(forbidden.isdisjoint(set(dir(module))))

    def test_m14_economics_are_unchanged_by_mapping(self):
        decision = self.decision()
        before = decision.assessments[0].source_result.to_dict()
        map_traffic_light(decision, self.evidence())
        self.assertEqual(before, decision.assessments[0].source_result.to_dict())

    def test_accepted_m13_and_m14_hashes_are_unchanged(self):
        expected = {
            ROOT / "reports" / "historical_backtest_m13.json": "813C02631A334D0879F9F2764D87BC63D9A1FA4672A5E1FF4503A589D1C6E354",
            ROOT / "reports" / "historical_backtest_m13_final_validation.json": "C21D992F7DD67D1DC816E967F78C6C95BDA223DA98E29D814C547F4AC92CB75B",
            ROOT / "reports" / "absolute_quality_m14_validation.json": "10F2C5A517C4028DEA2A06EC9B040D0F8C13BDB8EA60C728E63093481906E08F",
        }
        for path, digest in expected.items():
            self.assertTrue(path.exists(), path)
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest().upper(), digest)
        self.assertEqual(load_backtest_config().fingerprint, "4360506623ec6c2e36c9a583d0609b3ecd4420a18fa44a09514c5455b9c63678")


if __name__ == "__main__":
    unittest.main()

