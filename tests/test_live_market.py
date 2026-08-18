import unittest
from datetime import datetime, timedelta, timezone

from treasure_hunter.live_market import (
    BaseRpcPoolAdapter,
    LivePoolObservation,
    observation_to_pool_result,
    normalize_live_observation,
)


class LiveMarketTests(unittest.TestCase):
    def test_normalize_live_observation_preserves_required_fields(self):
        now = datetime.now(timezone.utc)
        observation = normalize_live_observation({
            "chain": "Base",
            "protocol": "Uniswap V3",
            "pool_address": "0x1234567890abcdef1234567890abcdef12345678",
            "pool_id": "weth-usdc-3000",
            "token0": "WETH",
            "token1": "USDC",
            "fee_tier": 3000,
            "tvl_usd": 1200000.0,
            "volume_usd_1h": 240000.0,
            "current_price": 2600.0,
            "timestamp": now.isoformat(),
            "source": "Base JSON-RPC",
            "block_number": 50000000,
            "liquidity": 4200000000000000,
            "quality_flags": ["TVL_ESTIMATED"],
            "stale": False,
            "freshness": "FRESH",
        })

        self.assertIsInstance(observation, LivePoolObservation)
        self.assertEqual(observation.chain, "8453")
        self.assertEqual(observation.protocol, "Uniswap V3")
        self.assertEqual(observation.pool_address.lower(), "0x1234567890abcdef1234567890abcdef12345678")
        self.assertEqual(observation.token_pair, "WETH/USDC")
        self.assertEqual(observation.fee_tier, 3000)
        self.assertEqual(observation.estimated_fee_1h_usd, 720.0)
        self.assertEqual(observation.quality_flags, ["TVL_ESTIMATED"])
        self.assertEqual(observation.freshness, "FRESH")

    def test_observation_to_pool_result_adapts_to_internal_model(self):
        now = datetime.now(timezone.utc)
        observation = normalize_live_observation({
            "chain": "Base",
            "protocol": "Uniswap V3",
            "pool_address": "0xabcdefabcdefabcdefabcdefabcdefabcdefabcd",
            "pool_id": "weth-usdc-500",
            "token0": "WETH",
            "token1": "USDC",
            "fee_tier": 500,
            "tvl_usd": 850000.0,
            "volume_usd_1h": 90000.0,
            "current_price": 2590.0,
            "timestamp": now.isoformat(),
            "source": "Base JSON-RPC",
            "block_number": 50000001,
            "liquidity": 1000,
            "quality_flags": [],
            "stale": False,
            "freshness": "FRESH",
        })

        result = observation_to_pool_result(observation)
        self.assertEqual(result.pool, "0xabcdefabcdefabcdefabcdefabcdefabcdefabcd")
        self.assertEqual(result.pair, "WETH/USDC")
        self.assertAlmostEqual(result.fee_tier_pct, 0.05)
        self.assertAlmostEqual(result.gross_fee_recent_usd, 45.0)
        self.assertEqual(result.validation, "LIVE_SOURCE")

    def test_live_adapter_marks_stale_or_missing_data(self):
        stale_timestamp = (datetime.now(timezone.utc) - timedelta(minutes=20)).isoformat()
        observation = normalize_live_observation({
            "chain": "Base",
            "protocol": "Uniswap V3",
            "pool_address": "0x2222222222222222222222222222222222222222",
            "pool_id": "weth-usdc-3000",
            "token0": "WETH",
            "token1": "USDC",
            "fee_tier": 3000,
            "tvl_usd": None,
            "volume_usd_1h": None,
            "current_price": None,
            "timestamp": stale_timestamp,
            "source": "Base JSON-RPC",
            "block_number": 50000002,
            "quality_flags": [],
            "stale": True,
            "freshness": "STALE",
        })

        adapter = BaseRpcPoolAdapter(rpc=None, stale_seconds=600)
        self.assertTrue(observation.stale)
        self.assertEqual(observation.freshness, "STALE")
        self.assertIn("TVL_UNAVAILABLE", observation.quality_flags)
        self.assertIn("VOLUME_1H_UNAVAILABLE", observation.quality_flags)
        self.assertIn("PRICE_UNAVAILABLE", observation.quality_flags)

    def test_invalid_pool_address_fails_closed(self):
        with self.assertRaises((RuntimeError, ValueError)):
            BaseRpcPoolAdapter(rpc=None).fetch_observation("0x123")

    def test_missing_live_fields_are_marked_unavailable(self):
        observation = normalize_live_observation({
            "chain": "8453",
            "protocol": "Uniswap V3",
            "pool_address": "0xabcdefabcdefabcdefabcdefabcdefabcdefabcd",
            "pool_id": "weth-usdc-3000",
            "token0": "WETH",
            "token1": "USDC",
            "fee_tier": 3000,
            "tvl_usd": None,
            "volume_usd_1h": None,
            "current_price": None,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": "Base JSON-RPC",
            "block_number": 50000003,
            "quality_flags": [],
            "stale": False,
            "freshness": "FRESH",
        })

        self.assertIn("TVL_UNAVAILABLE", observation.quality_flags)
        self.assertIn("VOLUME_1H_UNAVAILABLE", observation.quality_flags)
        self.assertIn("PRICE_UNAVAILABLE", observation.quality_flags)

    def test_rpc_timeout_and_malformed_response_fail_closed(self):
        class TimeoutRpc:
            def latest_block(self):
                raise TimeoutError("RPC timeout")

        class BadRpc:
            def latest_block(self):
                return 1

            def selector(self, signature):
                return "0x" + "00" * 4

            def eth_call(self, *args, **kwargs):
                return "0x"

        with self.assertRaises(TimeoutError):
            BaseRpcPoolAdapter(rpc=TimeoutRpc(), stale_seconds=600).fetch_observation("0xabcdefabcdefabcdefabcdefabcdefabcdefabcd")

        with self.assertRaises((ValueError, RuntimeError, AttributeError)):
            BaseRpcPoolAdapter(rpc=BadRpc(), stale_seconds=600).fetch_observation("0xabcdefabcdefabcdefabcdefabcdefabcdefabcd")


if __name__ == "__main__":
    unittest.main()
