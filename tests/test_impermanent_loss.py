import unittest
from dataclasses import replace
from decimal import Decimal

from treasure_hunter.fee_capture import amounts_for_liquidity
from treasure_hunter.impermanent_loss import (
    ImpermanentLossInput,
    PositionState,
    build_position_input,
    calculate_impermanent_loss,
    price_from_sqrt_price_x96,
    raw_amount,
    sqrt_price_x96_from_price,
)


class ImpermanentLossTests(unittest.TestCase):
    def setUp(self):
        self.liquidity = 6_000_000

    def case(self, end_price):
        return build_position_input(
            initial_price=Decimal("4"),
            end_price=Decimal(str(end_price)),
            lower_price=Decimal("1"),
            upper_price=Decimal("9"),
            liquidity=self.liquidity,
            token0_decimals=0,
            token1_decimals=0,
            valuation_currency="USD",
            token0_symbol="TOKEN0",
            token1_symbol="TOKEN1",
        )

    def test_no_price_change_has_zero_il(self):
        result = calculate_impermanent_loss(self.case("4"))
        self.assertEqual(result.final_amount0, result.initial_amount0)
        self.assertEqual(result.final_amount1, result.initial_amount1)
        self.assertEqual(result.lp_value, result.hodl_value)
        self.assertEqual(result.il_usd, Decimal(0))
        self.assertEqual(result.il_percent, Decimal(0))

    def test_price_move_inside_range_composition_and_il(self):
        result = calculate_impermanent_loss(self.case("6.25"))
        self.assertEqual(result.position_state, PositionState.IN_RANGE)
        self.assertEqual(result.initial_amount0_raw, 1_000_000)
        self.assertEqual(result.initial_amount1_raw, 6_000_000)
        self.assertEqual(result.final_amount0_raw, 400_000)
        self.assertEqual(result.final_amount1_raw, 9_000_000)
        self.assertEqual(result.hodl_value, Decimal("12250000.00"))
        self.assertEqual(result.lp_value, Decimal("11500000.00"))
        self.assertEqual(result.il_usd, Decimal("-750000.00"))
        self.assertLess(result.il_percent, 0)

    def test_price_below_range_is_token0_only(self):
        result = calculate_impermanent_loss(self.case("0.25"))
        self.assertEqual(result.position_state, PositionState.BELOW_RANGE)
        self.assertEqual(result.final_amount0_raw, 4_000_000)
        self.assertEqual(result.final_amount1_raw, 0)

    def test_price_above_range_is_token1_only(self):
        result = calculate_impermanent_loss(self.case("16"))
        self.assertEqual(result.position_state, PositionState.ABOVE_RANGE)
        self.assertEqual(result.final_amount0_raw, 0)
        self.assertEqual(result.final_amount1_raw, 12_000_000)

    def test_exact_range_boundaries_use_terminal_states(self):
        lower = calculate_impermanent_loss(self.case("1"))
        upper = calculate_impermanent_loss(self.case("9"))
        self.assertEqual(lower.position_state, PositionState.BELOW_RANGE)
        self.assertEqual(lower.final_amount1_raw, 0)
        self.assertEqual(upper.position_state, PositionState.ABOVE_RANGE)
        self.assertEqual(upper.final_amount0_raw, 0)

    def test_weth_usdc_decimal_conversion(self):
        inputs = build_position_input(
            initial_price="2000",
            end_price="2100",
            lower_price="1800",
            upper_price="2200",
            liquidity=10**16,
            token0_decimals=18,
            token1_decimals=6,
            valuation_currency="USD",
            token0_symbol="WETH",
            token1_symbol="USDC",
        )
        result = calculate_impermanent_loss(inputs)
        self.assertEqual(
            raw_amount(result.initial_amount0, 18, "WETH"),
            result.initial_amount0_raw,
        )
        self.assertEqual(
            raw_amount(result.initial_amount1, 6, "USDC"),
            result.initial_amount1_raw,
        )
        sqrt_price = sqrt_price_x96_from_price("2000", 18, 6)
        round_trip = price_from_sqrt_price_x96(sqrt_price, 18, 6)
        self.assertLess(abs(round_trip - Decimal("2000")) / Decimal("2000"), Decimal("1e-20"))

    def test_final_amounts_cross_check_existing_liquidity_math(self):
        inputs = self.case("6.25")
        result = calculate_impermanent_loss(inputs)
        expected = amounts_for_liquidity(
            inputs.end_sqrt_price_x96,
            inputs.lower_sqrt_price_x96,
            inputs.upper_sqrt_price_x96,
            inputs.liquidity,
        )
        self.assertEqual(
            (result.final_amount0_raw, result.final_amount1_raw), expected
        )

    def test_inconsistent_initial_inventory_fails_explicitly(self):
        inputs = self.case("4")
        invalid = replace(inputs, initial_amount0=inputs.initial_amount0 + Decimal(1))
        with self.assertRaisesRegex(ValueError, "initial token inventory"):
            calculate_impermanent_loss(invalid)

    def test_direct_input_supports_required_fields(self):
        generated = self.case("4")
        direct = ImpermanentLossInput(
            initial_price=generated.initial_price,
            end_price=generated.end_price,
            lower_price=generated.lower_price,
            upper_price=generated.upper_price,
            liquidity=generated.liquidity,
            initial_amount0=generated.initial_amount0,
            initial_amount1=generated.initial_amount1,
            token0_decimals=generated.token0_decimals,
            token1_decimals=generated.token1_decimals,
            valuation_currency="USD",
        )
        self.assertEqual(calculate_impermanent_loss(direct).il_usd, Decimal(0))


if __name__ == "__main__":
    unittest.main()
