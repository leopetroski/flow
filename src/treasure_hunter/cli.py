"""Command-line entry point for the migrated sensor."""

from __future__ import annotations

import argparse
import os
import time
from pathlib import Path
from typing import List

from .base_rpc import Rpc
from .validation import apply_graph_validation
from .report import build_text_message, save_outputs
from .sensor import analyze_pool, assign_opportunity_scores, build_candidates, load_config, load_revert_refs
from .uniswap_v3 import PoolResult

ROOT = Path(__file__).resolve().parents[2]


def connect_base(cfg: dict) -> Rpc:
    errors = []
    for url in cfg.get("rpc_urls", [cfg.get("rpc_url")]):
        if not url:
            continue
        try:
            rpc = Rpc(url, timeout=int(cfg["rpc_timeout_sec"]))
            chain_id = int(rpc.call("eth_chainId", []), 16)
            if chain_id != 8453:
                raise RuntimeError(f"wrong chain {chain_id}")
            return rpc
        except Exception as exc:
            errors.append(f"{url}: {exc}")
    raise RuntimeError("No Base RPC available. " + " | ".join(errors))


def scan_once(cfg: dict, refs: dict) -> List[PoolResult]:
    rpc = connect_base(cfg)
    results: List[PoolResult] = []
    for candidate in build_candidates(cfg):
        try:
            result = analyze_pool(rpc, candidate, cfg, refs)
            if result is not None and (result.tvl_usd or 0) >= float(cfg["min_tvl_usd"]):
                results.append(result)
        except Exception as exc:
            print(f"[WARN] {candidate.pair} fee={candidate.fee}: {exc}")
    apply_graph_validation(results, os.environ.get("GRAPH_API_KEY", "").strip(), cfg)
    assign_opportunity_scores(results, cfg)
    message = build_text_message(results, cfg)
    print(message)
    save_outputs(results, message, ROOT / "reports")
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Read-only Treasure Hunter sensor")
    parser.add_argument("--config", type=Path, default=ROOT / "config" / "config.example.json")
    parser.add_argument("--revert-reference", type=Path, default=ROOT / "config" / "revert_reference.json")
    parser.add_argument("--loop", action="store_true")
    args = parser.parse_args()
    cfg = load_config(args.config)
    refs = load_revert_refs(args.revert_reference)
    while True:
        scan_once(cfg, refs)
        if not args.loop:
            break
        time.sleep(int(cfg["scan_interval_sec"]))


if __name__ == "__main__":
    main()
