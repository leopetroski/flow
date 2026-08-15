import unittest

from treasure_hunter.fee_capture import Q96, amount0_for_liquidity, amount1_for_liquidity, amounts_for_liquidity, compressed_ceil, compressed_floor, fee_growth_inside, sqrt_ratio_at_tick


class FeeCaptureMathTests(unittest.TestCase):
    def test_tick_zero_is_q96(self):
        self.assertEqual(sqrt_ratio_at_tick(0), Q96)

    def test_negative_tick_compression(self):
        self.assertEqual(compressed_floor(-1, 10), -1)
        self.assertEqual(compressed_ceil(-1, 10), 0)

    def test_amount_branching_matches_component_formulas(self):
        lower, current, upper, liquidity = Q96, Q96 * 2, Q96 * 3, 1_000_000
        self.assertEqual(amounts_for_liquidity(current, lower, upper, liquidity), (amount0_for_liquidity(current, upper, liquidity), amount1_for_liquidity(lower, current, liquidity)))

    def test_fee_growth_inside_in_range(self):
        lower = {"feeGrowthOutside0X128": 10, "feeGrowthOutside1X128": 20}
        upper = {"feeGrowthOutside0X128": 30, "feeGrowthOutside1X128": 40}
        self.assertEqual(fee_growth_inside(0, -10, 10, 100, 200, lower, upper), (60, 140))


if __name__ == "__main__":
    unittest.main()
