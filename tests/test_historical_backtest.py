import unittest
from dataclasses import fields
from unittest.mock import patch

from treasure_hunter.historical_backtest import (
    T0DecisionInput,
    WindowClassification,
    WindowPlan,
    aggregate_records,
    build_window_plans,
    load_backtest_config,
    m12_regression,
    select_initialized_range_at_t0,
    validate_aggregate_reconciliation,
)
from treasure_hunter.net_opportunity import NetResultState, OpportunityScenario


class HistoricalBacktestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = load_backtest_config()

    def record(
        self,
        scenario=OpportunityScenario.BALANCED_INVENTORY,
        fees=10.0,
        cost=2.0,
        il_loss=3.0,
        result=NetResultState.NET_POSITIVE,
        classification=WindowClassification.VALID,
        window_id="W-1",
        fee_tier=100,
    ):
        net = fees - cost - il_loss if classification == WindowClassification.VALID else None
        return {
            "window_id": window_id,
            "scenario": scenario.value,
            "classification": classification.value,
            "failure_reason": None if classification == WindowClassification.VALID else "fixture invalid",
            "fee_tier": fee_tier,
            "result": result.value if classification == WindowClassification.VALID else NetResultState.INVALID.value,
            "initial_capital_usd": 1000.0,
            "captured_fees_usd": fees if net is not None else None,
            "full_cycle_cost_usd": cost if net is not None else None,
            "il_loss_usd": il_loss if net is not None else None,
            "net_opportunity_usd": net,
            "reconciles": net is not None,
        }

    def test_chronological_order_requires_end_after_start(self):
        with self.assertRaises(ValueError):
            WindowPlan("bad", 0, self.config.pools[0], 100, 100)

    def test_primary_schedule_is_globally_non_overlapping_and_rotates_pools(self):
        plans = build_window_plans(self.config, max_windows=6)
        for previous, current in zip(plans, plans[1:]):
            self.assertEqual(previous.end_block, current.start_block)
        self.assertEqual(plans[0].pool, self.config.pools[0])
        self.assertEqual(plans[1].pool, self.config.pools[1])

    def test_t0_decision_schema_contains_no_future_fields(self):
        names = {field.name.lower() for field in fields(T0DecisionInput)}
        self.assertFalse(any("end" in name or "p1" in name or "future" in name for name in names))

    def test_range_selection_reads_only_start_block(self):
        decision = T0DecisionInput(
            pool="0x" + "1" * 40,
            fee_tier=100,
            start_block=100,
            start_timestamp=1000,
            start_tick=0,
            start_sqrt_price_x96=2**96,
            start_price=2000.0,
            tick_spacing=1,
            token0_symbol="WETH",
            token1_symbol="USDC",
            target_width_pct=2.0,
        )

        def nearest(*args):
            return -100 if args[5] == "lower" else 100

        with patch(
            "treasure_hunter.historical_backtest.fc.nearest_initialized_tick",
            side_effect=nearest,
        ) as nearest_mock, patch(
            "treasure_hunter.historical_backtest.fc.tick_state",
            return_value={"initialized": True},
        ) as state_mock:
            self.assertEqual(
                select_initialized_range_at_t0(object(), decision, 20),
                (-100, 100),
            )
        self.assertTrue(all(call.args[4] == "0x64" for call in nearest_mock.call_args_list))
        self.assertTrue(all(call.args[3] == "0x64" for call in state_mock.call_args_list))

    def test_m12_reconciliation_is_preserved(self):
        rows = [
            self.record(OpportunityScenario.BALANCED_INVENTORY),
            self.record(OpportunityScenario.USDC_ROUND_TRIP, cost=4.0),
        ]
        aggregates = aggregate_records(rows, percentile_min_sample=1)
        self.assertTrue(validate_aggregate_reconciliation(rows, aggregates))

    def test_positive_window(self):
        summary = aggregate_records([self.record()], 1)["BALANCED_INVENTORY"]
        self.assertEqual(summary["net_positive_count"], 1)

    def test_negative_window(self):
        row = self.record(fees=1.0, cost=2.0, il_loss=3.0, result=NetResultState.NET_NEGATIVE)
        summary = aggregate_records([row], 1)["BALANCED_INVENTORY"]
        self.assertEqual(summary["net_negative_count"], 1)

    def test_neutral_window(self):
        row = self.record(fees=5.0, cost=2.0, il_loss=3.0, result=NetResultState.NET_NEUTRAL)
        summary = aggregate_records([row], 1)["BALANCED_INVENTORY"]
        self.assertEqual(summary["net_neutral_count"], 1)

    def test_invalid_window_is_explicit_and_excluded_from_averages(self):
        valid = self.record()
        invalid = self.record(
            classification=WindowClassification.INVALID_DATA,
            window_id="W-2",
        )
        summary = aggregate_records([valid, invalid], 1)["BALANCED_INVENTORY"]
        self.assertEqual(summary["attempted_windows"], 2)
        self.assertEqual(summary["valid_windows"], 1)
        self.assertEqual(summary["invalid_windows"], 1)
        self.assertEqual(summary["average_net_opportunity_usd"], 5.0)

    def test_scenarios_remain_separate(self):
        rows = [
            self.record(OpportunityScenario.BALANCED_INVENTORY),
            self.record(OpportunityScenario.USDC_ROUND_TRIP, cost=9.0, result=NetResultState.NET_NEGATIVE),
        ]
        aggregate = aggregate_records(rows, 1)
        self.assertEqual(aggregate["BALANCED_INVENTORY"]["attempted_windows"], 1)
        self.assertEqual(aggregate["USDC_ROUND_TRIP"]["attempted_windows"], 1)

    def test_fixed_capital_cumulative_series_does_not_compound(self):
        rows = [
            self.record(window_id="W-1"),
            self.record(window_id="W-2"),
            self.record(window_id="W-3"),
        ]
        self.assertTrue(all(row["initial_capital_usd"] == 1000.0 for row in rows))
        cumulative = aggregate_records(rows, 1)["BALANCED_INVENTORY"]["cumulative"]
        self.assertEqual(cumulative["sum_net_opportunity_usd"], 15.0)
        self.assertEqual(cumulative["capital_policy"], "CONSTANT_NOMINAL_NO_COMPOUNDING")

    def test_config_reproducibility(self):
        first = load_backtest_config()
        second = load_backtest_config()
        self.assertEqual(first.snapshot(), second.snapshot())
        self.assertEqual(first.fingerprint, second.fingerprint)
        self.assertEqual(build_window_plans(first, 5), build_window_plans(second, 5))

    def test_aggregate_statistics_reconcile_with_rows(self):
        rows = [
            self.record(fees=10 + index, window_id=f"W-{index}")
            for index in range(12)
        ]
        summary = aggregate_records(rows, 10)["BALANCED_INVENTORY"]
        nets = [5 + index for index in range(12)]
        self.assertEqual(summary["valid_windows"], 12)
        self.assertAlmostEqual(summary["total_net_opportunity_usd"], sum(nets))
        self.assertAlmostEqual(summary["average_net_opportunity_usd"], sum(nets) / 12)
        self.assertIsNotNone(summary["p10_usd"])
        self.assertIsNotNone(summary["p90_usd"])

    def test_m12_historical_regression(self):
        self.assertEqual(m12_regression()["status"], "PASS")


if __name__ == "__main__":
    unittest.main()
