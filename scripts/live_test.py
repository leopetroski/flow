"""Verify live Base RPC connectivity without a wallet or transaction."""

import argparse
import json
from pathlib import Path

from treasure_hunter.cli import ROOT, connect_base


def main() -> None:
    parser = argparse.ArgumentParser(description="Read-only Base RPC smoke test")
    parser.add_argument("--config", type=Path, default=ROOT / "config" / "config.example.json")
    args = parser.parse_args()
    cfg = json.loads(args.config.read_text())
    rpc = connect_base(cfg)
    print(f"Base RPC live: chain_id=8453 latest_block={rpc.latest_block()}")


if __name__ == "__main__":
    main()
