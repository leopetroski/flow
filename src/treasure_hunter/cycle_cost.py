#!/usr/bin/env python3
"""
TREASURE HUNTER V0.7 — FULL CYCLE COST + BREAK-EVEN

Goal
----
Take the V0.6 historical $1,000 fee-capture result and estimate the COMPLETE
economic friction of exploiting the same opportunity.

Two scenarios:
A. BALANCED INVENTORY
   User already owns the required WETH + USDC mix.
   Cost includes LP entry + LP exit transaction costs.

B. USDC ROUND TRIP
   User starts with 100% USDC and wants to finish with 100% USDC.
   Cost includes:
   - entry swap USDC -> WETH
   - LP entry
   - LP exit
   - exit swap WETH -> USDC

Method
------
- Swap price impact/fee: Uniswap QuoterV2 at exact historical blocks.
- LP and swap transaction gas: empirical recent Base transaction receipts.
- Base receipt cost includes L2 execution plus L1 fee when exposed by the RPC.
- Break-even uses V0.6's exact historical fee-capture rate.

Safety
------
READ ONLY.
No wallet.
No private key.
No transaction.

Not yet included
----------------
- Impermanent loss
- MEV / adverse selection
- approval/Permit2 one-time setup transactions
- future opportunity-duration forecast
"""

from __future__ import annotations

import json
import math
import statistics
from pathlib import Path
from typing import Optional, List, Dict, Tuple

def project_root() -> Path:
    return Path(__file__).resolve().parents[2]

def default_config_path() -> Path:
    return project_root() / 'config' / 'config.example.json'

def default_reports_path() -> Path:
    return project_root() / 'reports'


from . import api as radar
from . import fee_capture as fc


UINT256 = 1 << 256


def median(xs: List[float]) -> Optional[float]:
    vals = [x for x in xs if x is not None and math.isfinite(x)]
    return statistics.median(vals) if vals else None


def encode_uint(x: int) -> str:
    return hex(int(x))[2:].rjust(64, "0")


def encode_addr(a: str) -> str:
    return a.lower().replace("0x", "").rjust(64, "0")


def decode_uint_word(raw: str, i: int) -> int:
    return int(radar.word(raw, i), 16)


def quote_exact_output_single(
    rpc: radar.Rpc,
    quoter: str,
    token_in: str,
    token_out: str,
    amount_out: int,
    fee: int,
    block_tag: str,
) -> dict:
    sig = rpc.selector("quoteExactOutputSingle((address,address,uint256,uint24,uint160))")
    data = (
        sig
        + encode_addr(token_in)
        + encode_addr(token_out)
        + encode_uint(amount_out)
        + encode_uint(fee)
        + encode_uint(0)
    )
    raw = rpc.eth_call(quoter, data, block_tag)
    return {
        "amount_in": decode_uint_word(raw, 0),
        "sqrt_after": decode_uint_word(raw, 1),
        "ticks_crossed": decode_uint_word(raw, 2),
        "gas_estimate": decode_uint_word(raw, 3),
    }


def quote_exact_input_single(
    rpc: radar.Rpc,
    quoter: str,
    token_in: str,
    token_out: str,
    amount_in: int,
    fee: int,
    block_tag: str,
) -> dict:
    sig = rpc.selector("quoteExactInputSingle((address,address,uint256,uint24,uint160))")
    data = (
        sig
        + encode_addr(token_in)
        + encode_addr(token_out)
        + encode_uint(amount_in)
        + encode_uint(fee)
        + encode_uint(0)
    )
    raw = rpc.eth_call(quoter, data, block_tag)
    return {
        "amount_out": decode_uint_word(raw, 0),
        "sqrt_after": decode_uint_word(raw, 1),
        "ticks_crossed": decode_uint_word(raw, 2),
        "gas_estimate": decode_uint_word(raw, 3),
    }


def tx_receipt(rpc: radar.Rpc, tx_hash: str) -> Optional[dict]:
    return rpc.call("eth_getTransactionReceipt", [tx_hash])


def tx_obj(rpc: radar.Rpc, tx_hash: str) -> Optional[dict]:
    return rpc.call("eth_getTransactionByHash", [tx_hash])


def receipt_total_fee_eth(receipt: dict) -> Tuple[float, float, float]:
    """
    Returns:
      total_fee_eth, l2_execution_eth, l1_security_eth

    OP-stack RPC receipts can expose l1Fee separately.
    """
    gas_used = int(receipt.get("gasUsed", "0x0"), 16)
    eff = int(receipt.get("effectiveGasPrice", "0x0"), 16)
    l2 = gas_used * eff / 1e18

    l1_raw = receipt.get("l1Fee")
    l1 = int(l1_raw, 16) / 1e18 if isinstance(l1_raw, str) else 0.0
    return l2 + l1, l2, l1


def recent_event_tx_hashes(
    rpc: radar.Rpc,
    address: str,
    event_signature: str,
    end_block: int,
    lookback: int,
) -> List[str]:
    start = max(0, end_block - lookback)
    topic0 = rpc.keccak_text(event_signature)
    logs = rpc.call("eth_getLogs", [{
        "address": address,
        "fromBlock": hex(start),
        "toBlock": hex(end_block),
        "topics": [topic0],
    }])
    seen = set()
    out = []
    for row in reversed(logs):
        h = row["transactionHash"]
        if h not in seen:
            seen.add(h)
            out.append(h)
    return out


def receipt_has_event(
    rpc: radar.Rpc,
    receipt: dict,
    address: str,
    event_signature: str,
) -> bool:
    topic = rpc.keccak_text(event_signature).lower()
    addr = address.lower()
    for log in receipt.get("logs", []):
        if log.get("address", "").lower() == addr and log.get("topics", []):
            if log["topics"][0].lower() == topic:
                return True
    return False


def receipt_is_nft_mint(rpc: radar.Rpc, receipt: dict, npm: str) -> bool:
    """
    NonfungiblePositionManager mint emits ERC721 Transfer from address(0).
    """
    transfer_topic = rpc.keccak_text("Transfer(address,address,uint256)").lower()
    zero_topic = "0x" + "0" * 64
    for log in receipt.get("logs", []):
        topics = log.get("topics", [])
        if (
            log.get("address", "").lower() == npm.lower()
            and len(topics) >= 2
            and topics[0].lower() == transfer_topic
            and topics[1].lower() == zero_topic
        ):
            return True
    return False


def empirical_npm_costs(
    rpc: radar.Rpc,
    npm: str,
    end_block: int,
    lookback: int,
    max_receipts: int,
) -> dict:
    inc_sig = "IncreaseLiquidity(uint256,uint128,uint256,uint256)"
    dec_sig = "DecreaseLiquidity(uint256,uint128,uint256,uint256)"
    collect_sig = "Collect(uint256,address,uint256,uint256)"

    entry_hashes = recent_event_tx_hashes(rpc, npm, inc_sig, end_block, lookback)
    exit_hashes = recent_event_tx_hashes(rpc, npm, dec_sig, end_block, lookback)

    mint_samples = []
    exit_samples = []

    for h in entry_hashes[:max_receipts * 3]:
        if len(mint_samples) >= max_receipts:
            break
        rec = tx_receipt(rpc, h)
        if rec and receipt_is_nft_mint(rpc, rec, npm):
            total, l2, l1 = receipt_total_fee_eth(rec)
            mint_samples.append((total, l2, l1))

    for h in exit_hashes[:max_receipts * 3]:
        if len(exit_samples) >= max_receipts:
            break
        rec = tx_receipt(rpc, h)
        if not rec:
            continue
        # Prefer real-life combined exit calls: decrease + collect in same receipt.
        if receipt_has_event(rpc, rec, npm, collect_sig):
            total, l2, l1 = receipt_total_fee_eth(rec)
            exit_samples.append((total, l2, l1))

    return {
        "mint_total_eth": median([x[0] for x in mint_samples]),
        "mint_l2_eth": median([x[1] for x in mint_samples]),
        "mint_l1_eth": median([x[2] for x in mint_samples]),
        "mint_n": len(mint_samples),
        "exit_total_eth": median([x[0] for x in exit_samples]),
        "exit_l2_eth": median([x[1] for x in exit_samples]),
        "exit_l1_eth": median([x[2] for x in exit_samples]),
        "exit_n": len(exit_samples),
    }


def empirical_router_cost(
    rpc: radar.Rpc,
    pool: str,
    router_addresses: List[str],
    end_block: int,
    lookback: int,
    max_receipts: int,
) -> dict:
    """
    Use actual recent Swap transactions from this pool whose tx.to is an official
    Uniswap router. This gives a realistic Base tx-cost sample including router overhead.
    """
    topic0 = rpc.keccak_text("Swap(address,address,int256,int256,uint160,uint128,int24)")
    start = max(0, end_block - lookback)
    logs = rpc.call("eth_getLogs", [{
        "address": pool,
        "fromBlock": hex(start),
        "toBlock": hex(end_block),
        "topics": [topic0],
    }])

    allowed = {x.lower() for x in router_addresses}
    seen = set()
    samples = []

    for row in reversed(logs):
        if len(samples) >= max_receipts:
            break
        h = row["transactionHash"]
        if h in seen:
            continue
        seen.add(h)
        tx = tx_obj(rpc, h)
        if not tx or tx.get("to", "").lower() not in allowed:
            continue
        rec = tx_receipt(rpc, h)
        if rec:
            total, l2, l1 = receipt_total_fee_eth(rec)
            samples.append((total, l2, l1))

    return {
        "total_eth": median([x[0] for x in samples]),
        "l2_eth": median([x[1] for x in samples]),
        "l1_eth": median([x[2] for x in samples]),
        "n": len(samples),
    }


def connect_rpc(cfg: dict) -> radar.Rpc:
    errors = []
    for url in cfg.get("rpc_urls", []):
        try:
            r = radar.Rpc(url, timeout=int(cfg["rpc_timeout_sec"]))
            chain_id = int(r.call("eth_chainId", []), 16)
            if chain_id == 8453:
                return r
            errors.append(f"{url}: wrong chain {chain_id}")
        except Exception as exc:
            errors.append(f"{url}: {exc}")
    raise RuntimeError("No Base RPC available. " + " | ".join(errors))


def token_cfg(cfg: dict, address: str) -> dict:
    for symbol, row in cfg["tokens"].items():
        if row["address"].lower() == address.lower():
            return {
                "symbol": symbol,
                "address": row["address"],
                "decimals": int(row["decimals"]),
            }
    raise RuntimeError(f"Token not configured: {address}")


def main():
    cfg = json.loads(default_config_path().read_text())
    cap = json.loads((default_reports_path() / "fee_capture_v06.json").read_text())

    rpc = connect_rpc(cfg)

    pool = cap["pool"]
    start_block = int(cap["start_block"])
    end_block = int(cap["end_block"])
    start_tag = radar.hex_int(start_block)
    end_tag = radar.hex_int(end_block)

    st_start = radar.pool_state(rpc, pool, start_tag)
    st_end = radar.pool_state(rpc, pool, end_tag)

    t0 = token_cfg(cfg, st_start["token0"])
    t1 = token_cfg(cfg, st_start["token1"])

    if {t0["symbol"].upper(), t1["symbol"].upper()} != {"WETH", "USDC"}:
        raise RuntimeError("V0.7 currently supports WETH/USDC only.")

    weth = cfg["tokens"]["WETH"]
    usdc = cfg["tokens"]["USDC"]

    fee_tier = int(round(float(cap["fee_tier_pct"]) * 10_000))
    quoter = cfg["uniswap_quoter_v2"]

    start_price = float(cap["start_weth_usd"])
    end_price = float(cap["end_weth_usd"])

    # --------------------------------------------
    # Entry swap: start with all USDC, buy exact WETH required by V0.6 composition.
    # --------------------------------------------
    entry_weth_raw = int(round(float(cap["entry_weth"]) * (10 ** int(weth["decimals"]))))
    entry_quote = quote_exact_output_single(
        rpc,
        quoter,
        usdc["address"],
        weth["address"],
        entry_weth_raw,
        fee_tier,
        start_tag,
    )
    entry_usdc_needed = entry_quote["amount_in"] / (10 ** int(usdc["decimals"]))
    entry_weth_spot_value = float(cap["entry_weth"]) * start_price
    entry_swap_friction = max(0.0, entry_usdc_needed - entry_weth_spot_value)

    # --------------------------------------------
    # Exit composition: underlying position at end + accrued V0.6 fees.
    # --------------------------------------------
    sqrt_end = int(st_end["sqrtPriceX96"])
    sqrt_low = fc.sqrt_ratio_at_tick(int(cap["lower_tick"]))
    sqrt_high = fc.sqrt_ratio_at_tick(int(cap["upper_tick"]))
    L = int(cap["liquidity"])

    end0_raw, end1_raw = fc.amounts_for_liquidity(sqrt_end, sqrt_low, sqrt_high, L)

    if t0["symbol"].upper() == "WETH":
        end_weth_raw = end0_raw
        end_usdc_raw = end1_raw
    else:
        end_weth_raw = end1_raw
        end_usdc_raw = end0_raw

    fee_weth_raw = int(round(float(cap["fee_weth"]) * (10 ** int(weth["decimals"]))))
    fee_usdc_raw = int(round(float(cap["fee_usdc"]) * (10 ** int(usdc["decimals"]))))

    exit_weth_raw = end_weth_raw + fee_weth_raw
    exit_usdc_raw = end_usdc_raw + fee_usdc_raw

    exit_quote = quote_exact_input_single(
        rpc,
        quoter,
        weth["address"],
        usdc["address"],
        exit_weth_raw,
        fee_tier,
        end_tag,
    )
    exit_usdc_from_weth = exit_quote["amount_out"] / (10 ** int(usdc["decimals"]))
    exit_weth = exit_weth_raw / (10 ** int(weth["decimals"]))
    exit_weth_spot_value = exit_weth * end_price
    exit_swap_friction = max(0.0, exit_weth_spot_value - exit_usdc_from_weth)

    # --------------------------------------------
    # Empirical Base gas costs from actual recent transactions.
    # --------------------------------------------
    lookback = int(cfg["cost_sample_lookback_blocks"])
    max_receipts = int(cfg["cost_sample_max_receipts"])

    npm_cost = empirical_npm_costs(
        rpc,
        cfg["uniswap_npm"],
        end_block,
        lookback,
        max_receipts,
    )
    swap_cost = empirical_router_cost(
        rpc,
        pool,
        [cfg["uniswap_swaprouter02"], cfg["uniswap_universal_router"]],
        end_block,
        lookback,
        max_receipts,
    )

    # Conservative fallback if no empirical sample appears.
    gas_price_wei = rpc.gas_price_wei()
    fallback_mint_gas = 450_000
    fallback_exit_gas = 350_000
    fallback_swap_gas = max(entry_quote["gas_estimate"], exit_quote["gas_estimate"], 150_000)

    mint_eth = npm_cost["mint_total_eth"]
    if mint_eth is None:
        print("[WARN] No empirical mint receipt sample; using the V0.7 gas fallback.")
        mint_eth = fallback_mint_gas * gas_price_wei / 1e18

    exit_eth = npm_cost["exit_total_eth"]
    if exit_eth is None:
        print("[WARN] No empirical exit receipt sample; using the V0.7 gas fallback.")
        exit_eth = fallback_exit_gas * gas_price_wei / 1e18

    swap_eth_each = swap_cost["total_eth"]
    if swap_eth_each is None:
        print("[WARN] No empirical router receipt sample; using the V0.7 gas fallback.")
        swap_eth_each = fallback_swap_gas * gas_price_wei / 1e18

    # Value gas in USD using the relevant ETH prices.
    mint_gas_usd = mint_eth * start_price
    exit_lp_gas_usd = exit_eth * end_price
    entry_swap_gas_usd = swap_eth_each * start_price
    exit_swap_gas_usd = swap_eth_each * end_price

    balanced_cycle_cost = mint_gas_usd + exit_lp_gas_usd
    usdc_roundtrip_cost = (
        entry_swap_friction
        + entry_swap_gas_usd
        + mint_gas_usd
        + exit_lp_gas_usd
        + exit_swap_friction
        + exit_swap_gas_usd
    )

    historical_fees = float(cap["fee_usd_end_value"])
    minutes = float(cap["minutes"])
    fee_rate_per_min = historical_fees / minutes if minutes > 0 else 0.0

    be_balanced = balanced_cycle_cost / fee_rate_per_min if fee_rate_per_min > 0 else math.inf
    be_usdc = usdc_roundtrip_cost / fee_rate_per_min if fee_rate_per_min > 0 else math.inf

    net_balanced_window = historical_fees - balanced_cycle_cost
    net_usdc_window = historical_fees - usdc_roundtrip_cost

    if net_usdc_window > 0 and be_usdc < minutes:
        light = "GREEN_COST"
        reason = "Historical fee capture covered full USDC round-trip friction."
    elif historical_fees > balanced_cycle_cost:
        light = "YELLOW_COST"
        reason = "Fees covered LP gas if inventory was already balanced, but not full USDC round trip."
    else:
        light = "RED_COST"
        reason = "Historical fee capture did not cover even the balanced-inventory LP cycle cost."

    print("=" * 76)
    print("TREASURE HUNTER | V0.7 | FULL CYCLE COST")
    print(f"Pool: WETH/USDC {cap['fee_tier_pct']:.2f}%")
    print(f"Capital: ${cap['capital_deployed_usd']:,.2f}")
    print(f"Historical window: {minutes:.1f} min")
    print()
    print("GROSS TREASURE")
    print(f"Historical captured fees:     ${historical_fees:.6f}")
    print(f"Fee generation rate:          ${fee_rate_per_min:.8f}/min")
    print()
    print("ENTRY SWAP — IF STARTING 100% USDC")
    print(f"WETH required:                {float(cap['entry_weth']):.8f}")
    print(f"Spot value:                   ${entry_weth_spot_value:.4f}")
    print(f"Quoted USDC required:         ${entry_usdc_needed:.4f}")
    print(f"Swap fee/price-impact cost:   ${entry_swap_friction:.4f}")
    print(f"Quoter gas estimate:          {entry_quote['gas_estimate']:,} gas")
    print()
    print("EXIT SWAP — TO FINISH 100% USDC")
    print(f"WETH to convert:              {exit_weth:.8f}")
    print(f"Spot value:                   ${exit_weth_spot_value:.4f}")
    print(f"Quoted USDC output:           ${exit_usdc_from_weth:.4f}")
    print(f"Swap fee/price-impact cost:   ${exit_swap_friction:.4f}")
    print(f"Quoter gas estimate:          {exit_quote['gas_estimate']:,} gas")
    print()
    print("EMPIRICAL BASE TRANSACTION COST")
    print(f"Mint samples:                 {npm_cost['mint_n']}")
    print(f"Combined exit samples:        {npm_cost['exit_n']}")
    print(f"Router swap samples:          {swap_cost['n']}")
    print(f"LP entry gas est.:            ${mint_gas_usd:.4f}")
    print(f"LP exit gas est.:             ${exit_lp_gas_usd:.4f}")
    print(f"Entry swap gas est.:          ${entry_swap_gas_usd:.4f}")
    print(f"Exit swap gas est.:           ${exit_swap_gas_usd:.4f}")
    print()
    print("SCENARIO A — ALREADY BALANCED WETH + USDC")
    print(f"Full LP cycle cost:           ${balanced_cycle_cost:.4f}")
    print(f"Net after {minutes:.0f} min fees:       ${net_balanced_window:.6f}")
    print(f"Break-even time:              {be_balanced:.1f} min")
    print()
    print("SCENARIO B — USDC -> LP -> USDC")
    print(f"Full round-trip cost:         ${usdc_roundtrip_cost:.4f}")
    print(f"Net after {minutes:.0f} min fees:       ${net_usdc_window:.6f}")
    print(f"Break-even time:              {be_usdc:.1f} min")
    print()
    print(f"COST LIGHT: {light}")
    print(f"WHY: {reason}")
    print()
    print("NOT INCLUDED YET:")
    print("- Impermanent loss")
    print("- future opportunity-duration forecast")
    print("- MEV/adverse selection")
    print("- one-time approval / Permit2 setup")
    print("=" * 76)

    out = {
        "pool": pool,
        "capital_usd": float(cap["capital_deployed_usd"]),
        "historical_minutes": minutes,
        "historical_fee_usd": historical_fees,
        "fee_rate_per_min": fee_rate_per_min,
        "entry_swap": {
            "weth_required": float(cap["entry_weth"]),
            "spot_value_usd": entry_weth_spot_value,
            "quoted_usdc_required": entry_usdc_needed,
            "market_friction_usd": entry_swap_friction,
            "quoter_gas": entry_quote["gas_estimate"],
        },
        "exit_swap": {
            "weth_to_convert": exit_weth,
            "spot_value_usd": exit_weth_spot_value,
            "quoted_usdc_output": exit_usdc_from_weth,
            "market_friction_usd": exit_swap_friction,
            "quoter_gas": exit_quote["gas_estimate"],
        },
        "empirical_samples": {
            "mint": npm_cost["mint_n"],
            "combined_exit": npm_cost["exit_n"],
            "router_swap": swap_cost["n"],
        },
        "gas_cost_usd": {
            "mint": mint_gas_usd,
            "lp_exit": exit_lp_gas_usd,
            "entry_swap": entry_swap_gas_usd,
            "exit_swap": exit_swap_gas_usd,
        },
        "balanced_inventory": {
            "cycle_cost_usd": balanced_cycle_cost,
            "net_window_usd": net_balanced_window,
            "break_even_min": be_balanced,
        },
        "usdc_round_trip": {
            "cycle_cost_usd": usdc_roundtrip_cost,
            "net_window_usd": net_usdc_window,
            "break_even_min": be_usdc,
        },
        "cost_light": light,
        "reason": reason,
    }
    default_reports_path().mkdir(parents=True, exist_ok=True)
    (default_reports_path() / "full_cycle_v07.json").write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
