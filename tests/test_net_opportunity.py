import unittest
from decimal import Decimal

from treasure_hunter.net_opportunity import (
    NET_NEUTRAL_TOLERANCE_USD,
    AnalyticalContext,
    NetResultState,
    OpportunityScenario,
    calculate_net_opportunity,
    calculate_scenarios,
)


class NetOpportunityTests(unittest.TestCase):
    def context(self, fees="0", il_usd="0", il_percent="0"):
        return AnalyticalContext(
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
            il_percent=il_percent,
        )

    def calculate(self, fees="0", cost="0", il_usd="0"):
        return calculate_net_opportunity(
            self.context(fees=fees, il_usd=il_usd),
            OpportunityScenario.BALANCED_INVENTORY,
            cost,
        )

    def test_zero_everything_is_neutral(self):
        result = self.calculate()
        self.assertEqual(result.net_opportunity_usd, Decimal(0))
        self.assertEqual(result.state, NetResultState.NET_NEUTRAL)

    def test_fees_only_equals_fees(self):
        result = self.calculate(fees="10")
        self.assertEqual(result.net_opportunity_usd, Decimal("10"))

    def test_cost_only_is_negative_cost(self):
        result = self.calculate(cost="2")
        self.assertEqual(result.net_opportunity_usd, Decimal("-2"))

    def test_il_only_uses_negative_m11_il_once(self):
        result = self.calculate(il_usd="-3")
        self.assertEqual(result.il_loss_usd, Decimal("3"))
        self.assertEqual(result.net_opportunity_usd, Decimal("-3"))

    def test_il_sign_protection_prevents_double_negation(self):
        result = self.calculate(fees="10", cost="2", il_usd="-3")
        self.assertEqual(result.il_loss_usd, Decimal("3"))
        self.assertEqual(result.net_opportunity_usd, Decimal("5"))
        self.assertNotEqual(result.net_opportunity_usd, Decimal("11"))

    def test_positive_net_state(self):
        result = self.calculate(fees="10", cost="2", il_usd="-3")
        self.assertEqual(result.state, NetResultState.NET_POSITIVE)

    def test_negative_net_state(self):
        result = self.calculate(fees="1", cost="2", il_usd="-3")
        self.assertEqual(result.state, NetResultState.NET_NEGATIVE)

    def test_component_reconciliation_is_exact(self):
        result = self.calculate(fees="10.123", cost="2.456", il_usd="-3.789")
        self.assertTrue(result.reconciles)
        self.assertEqual(result.reconciliation_difference_usd, Decimal(0))
        self.assertEqual(
            result.captured_fees_usd
            - result.full_cycle_cost_usd
            - result.il_loss_usd,
            result.net_opportunity_usd,
        )

    def test_balanced_inventory_uses_balanced_m7_cost(self):
        results = calculate_scenarios(self.context(fees="1"), "0.25", "2.50")
        balanced = results[OpportunityScenario.BALANCED_INVENTORY]
        self.assertEqual(balanced.full_cycle_cost_usd, Decimal("0.25"))
        self.assertIn("already matches", balanced.baseline)

    def test_usdc_round_trip_uses_round_trip_m7_cost_and_baseline(self):
        results = calculate_scenarios(self.context(fees="1"), "0.25", "2.50")
        round_trip = results[OpportunityScenario.USDC_ROUND_TRIP]
        self.assertEqual(round_trip.full_cycle_cost_usd, Decimal("2.50"))
        self.assertIn("starts and ends in USDC", round_trip.baseline)
        self.assertIn("Directional WETH HODL P&L", round_trip.baseline)

    def test_near_zero_tolerance_is_neutral(self):
        result = self.calculate(fees=NET_NEUTRAL_TOLERANCE_USD / 2)
        self.assertEqual(result.state, NetResultState.NET_NEUTRAL)

    def test_v07_regression_remains_negative_before_and_after_il(self):
        fees = Decimal("0.009570016512971305")
        balanced_cost = Decimal("0.01126768569025604")
        usdc_cost = Decimal("0.16434758178241285")
        il_usd = Decimal("-0.016600757285587773")
        self.assertLess(fees - balanced_cost, 0)
        self.assertLess(fees - usdc_cost, 0)

        results = calculate_scenarios(
            self.context(fees=fees, il_usd=il_usd),
            balanced_cost,
            usdc_cost,
        )
        self.assertEqual(
            results[OpportunityScenario.BALANCED_INVENTORY].state,
            NetResultState.NET_NEGATIVE,
        )
        self.assertEqual(
            results[OpportunityScenario.USDC_ROUND_TRIP].state,
            NetResultState.NET_NEGATIVE,
        )


if __name__ == "__main__":
    unittest.main()
