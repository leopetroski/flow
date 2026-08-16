import unittest

from treasure_hunter.absolute_quality import (
    AbsoluteQuality,
    CandidateEvidence,
    DataQuality,
    DecisionState,
    EvidenceQuality,
    evaluate_scenario,
    evaluate_scenarios,
)
from treasure_hunter.net_opportunity import (
    AnalyticalContext,
    OpportunityScenario,
    calculate_net_opportunity,
)


class AbsoluteQualityTests(unittest.TestCase):
    def result(self, scenario, fees, cost="1", il_usd="0"):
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
            il_usd=il_usd,
            il_percent="0",
        )
        return calculate_net_opportunity(context, scenario, cost)

    def candidate(self, candidate_id, scenario, fees, **kwargs):
        return CandidateEvidence(
            candidate_id=candidate_id,
            result=self.result(scenario, fees),
            **kwargs,
        )

    def test_strong_candidate_with_adequate_evidence_qualifies(self):
        decision = evaluate_scenario(
            OpportunityScenario.BALANCED_INVENTORY,
            [self.candidate("strong", OpportunityScenario.BALANCED_INVENTORY, "5")],
        )
        self.assertEqual(decision.decision, DecisionState.OPPORTUNITY_QUALIFIES)
        self.assertEqual(decision.assessments[0].absolute_quality, AbsoluteQuality.QUALIFIES)

    def test_highest_ranked_negative_candidate_does_not_qualify(self):
        decision = evaluate_scenario(
            OpportunityScenario.BALANCED_INVENTORY,
            [
                self.candidate("least-negative", OpportunityScenario.BALANCED_INVENTORY, "0.9"),
                self.candidate("more-negative", OpportunityScenario.BALANCED_INVENTORY, "0.2"),
            ],
        )
        self.assertEqual(decision.assessments[0].candidate_id, "least-negative")
        self.assertEqual(decision.assessments[0].absolute_quality, AbsoluteQuality.DOES_NOT_QUALIFY)

    def test_all_candidates_fail_supports_no_opportunity_qualifies(self):
        decision = evaluate_scenario(
            OpportunityScenario.BALANCED_INVENTORY,
            [self.candidate("a", OpportunityScenario.BALANCED_INVENTORY, "0")],
        )
        self.assertEqual(decision.decision, DecisionState.NO_OPPORTUNITY_QUALIFIES)

    def test_insufficient_evidence_fails_closed(self):
        candidate = self.candidate(
            "unknown",
            OpportunityScenario.BALANCED_INVENTORY,
            "5",
            evidence_quality=EvidenceQuality.INSUFFICIENT,
        )
        decision = evaluate_scenario(OpportunityScenario.BALANCED_INVENTORY, [candidate])
        self.assertEqual(decision.decision, DecisionState.INSUFFICIENT_EVIDENCE)
        self.assertEqual(decision.assessments[0].absolute_quality, AbsoluteQuality.INSUFFICIENT_EVIDENCE)

    def test_degraded_data_quality_fails_closed(self):
        candidate = self.candidate(
            "degraded",
            OpportunityScenario.BALANCED_INVENTORY,
            "5",
            data_quality=DataQuality.DEGRADED,
        )
        decision = evaluate_scenario(OpportunityScenario.BALANCED_INVENTORY, [candidate])
        self.assertEqual(decision.decision, DecisionState.INSUFFICIENT_EVIDENCE)

    def test_balanced_and_usdc_round_trip_remain_separate(self):
        decisions = evaluate_scenarios(
            {
                OpportunityScenario.BALANCED_INVENTORY: [
                    self.candidate("pool", OpportunityScenario.BALANCED_INVENTORY, "5")
                ],
                OpportunityScenario.USDC_ROUND_TRIP: [
                    self.candidate("pool", OpportunityScenario.USDC_ROUND_TRIP, "0")
                ],
            }
        )
        self.assertEqual(decisions[OpportunityScenario.BALANCED_INVENTORY].decision, DecisionState.OPPORTUNITY_QUALIFIES)
        self.assertEqual(decisions[OpportunityScenario.USDC_ROUND_TRIP].decision, DecisionState.NO_OPPORTUNITY_QUALIFIES)

    def test_relative_winner_does_not_automatically_qualify(self):
        decision = evaluate_scenario(
            OpportunityScenario.USDC_ROUND_TRIP,
            [
                self.candidate("winner", OpportunityScenario.USDC_ROUND_TRIP, "0.5"),
                self.candidate("loser", OpportunityScenario.USDC_ROUND_TRIP, "0"),
            ],
        )
        self.assertEqual(decision.assessments[0].relative_rank, 1)
        self.assertEqual(decision.assessments[0].absolute_quality, AbsoluteQuality.DOES_NOT_QUALIFY)

    def test_repeated_input_is_deterministic(self):
        candidates = [
            self.candidate("b", OpportunityScenario.BALANCED_INVENTORY, "5"),
            self.candidate("a", OpportunityScenario.BALANCED_INVENTORY, "5"),
        ]
        first = evaluate_scenario(OpportunityScenario.BALANCED_INVENTORY, candidates)
        second = evaluate_scenario(OpportunityScenario.BALANCED_INVENTORY, candidates)
        self.assertEqual(first, second)
        self.assertEqual(first.assessments[0].candidate_id, "a")

    def test_empty_candidates_fail_closed(self):
        decision = evaluate_scenario(OpportunityScenario.BALANCED_INVENTORY, [])
        self.assertEqual(decision.decision, DecisionState.INSUFFICIENT_EVIDENCE)

    def test_both_scenarios_are_mandatory(self):
        with self.assertRaisesRegex(ValueError, "both accepted M12 scenarios"):
            evaluate_scenarios({OpportunityScenario.BALANCED_INVENTORY: []})

    def test_thesis_exposes_rank_quality_risk_and_limitation(self):
        candidate = self.candidate(
            "explained",
            OpportunityScenario.BALANCED_INVENTORY,
            "0",
            risks=("fee persistence unknown",),
            limitations=("historical observation only",),
        )
        thesis = evaluate_scenario(
            OpportunityScenario.BALANCED_INVENTORY, [candidate]
        ).assessments[0].thesis
        self.assertIn("ranks #1", thesis)
        self.assertIn("DOES_NOT_QUALIFY", thesis)
        self.assertIn("fee persistence unknown", thesis)
        self.assertIn("historical observation only", thesis)

    def test_scenario_mismatch_is_rejected(self):
        candidate = self.candidate("wrong", OpportunityScenario.USDC_ROUND_TRIP, "5")
        with self.assertRaisesRegex(ValueError, "scenario does not match"):
            evaluate_scenario(OpportunityScenario.BALANCED_INVENTORY, [candidate])

    def test_engine_has_no_capital_or_transaction_api(self):
        import treasure_hunter.absolute_quality as module

        forbidden = {"connect_wallet", "sign", "submit_transaction", "move_capital"}
        self.assertTrue(forbidden.isdisjoint(set(dir(module))))


if __name__ == "__main__":
    unittest.main()

