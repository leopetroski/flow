import unittest

from treasure_hunter.base_rpc import signed_256
from treasure_hunter.validation import pct_diff
from treasure_hunter.uniswap_v3 import acceleration_pct, fee_momentum_state, fee_velocity_per_1000, gross_fee_estimate_usd, price_token1_per_token0
from treasure_hunter.uniswap_v3 import PoolCandidate, SwapPoint, Token


class NotebookMathSelfTests(unittest.TestCase):
    def test_migrated_data_models_are_constructible(self):
        weth = Token("WETH", "0x1", 18)
        usdc = Token("USDC", "0x2", 6)
        self.assertEqual(PoolCandidate("WETH/USDC", 500, weth, usdc).fee, 500)
        self.assertEqual(SwapPoint(1, 1.0, -2.0, 2.0).block, 1)

    def test_existing_self_tests(self):
        self.assertEqual(signed_256("f" * 64), -1)
        self.assertLess(abs(gross_fee_estimate_usd(100_000, 500) - 50), 1e-9)
        self.assertLess(abs(fee_velocity_per_1000(10, 1_000_000, 10) - 0.01), 1e-12)
        self.assertLess(abs(acceleration_pct(2, 1) - 100), 1e-12)
        self.assertIsNone(acceleration_pct(1, 0.0))
        state, ratio, _ = fee_momentum_state(0.002, 0.0005)
        self.assertEqual(state, "SURGING")
        self.assertLess(abs(ratio - 4.0), 1e-12)
        state, _, _ = fee_momentum_state(0.001, 0.0)
        self.assertEqual(state, "NEW_BURST")
        self.assertLess(abs(pct_diff(101, 100) - 1.0), 1e-12)
        self.assertLess(abs(price_token1_per_token0(2**96, 18, 18) - 1.0), 1e-12)


if __name__ == "__main__":
    unittest.main()
