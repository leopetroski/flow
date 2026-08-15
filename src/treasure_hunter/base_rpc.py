"""Migrated, read-only Treasure Hunter logic."""

from __future__ import annotations

import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Tuple

import requests

def clamp(x: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, x))


def signed_256(word_hex: str) -> int:
    x = int(word_hex, 16)
    return x - (1 << 256) if x >= (1 << 255) else x


def word(data_hex: str, index: int) -> str:
    h = data_hex[2:] if data_hex.startswith("0x") else data_hex
    start = index * 64
    return h[start:start+64]


def hex_int(n: int) -> str:
    return hex(int(n))


def encode_address(addr: str) -> str:
    return addr.lower().replace("0x", "").rjust(64, "0")


def encode_uint(n: int) -> str:
    return hex(int(n))[2:].rjust(64, "0")


def decode_address_word(w: str) -> str:
    return "0x" + w[-40:]


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class RpcError(RuntimeError):
    pass


class Rpc:
    def __init__(self, url: str, timeout: int = 20):
        self.url = url
        self.timeout = timeout
        self.session = requests.Session()
        self._id = 0
        self._selector_cache: Dict[str, str] = {}

    def call(self, method: str, params: list) -> Any:
        self._id += 1
        payload = {"jsonrpc": "2.0", "method": method, "params": params, "id": self._id}
        r = None
        for attempt in range(5):
            r = self.session.post(self.url, json=payload, timeout=self.timeout)
            if r.status_code != 429:
                break
            time.sleep(2 ** attempt)
        r.raise_for_status()
        data = r.json()
        if "error" in data:
            raise RpcError(f"{method}: {data['error']}")
        return data["result"]

    def batch(self, calls: List[Tuple[str, list]]) -> List[Any]:
        payload = []
        ids = []
        for method, params in calls:
            self._id += 1
            ids.append(self._id)
            payload.append({"jsonrpc":"2.0","method":method,"params":params,"id":self._id})
        r = None
        for attempt in range(5):
            r = self.session.post(self.url, json=payload, timeout=self.timeout)
            if r.status_code != 429:
                break
            time.sleep(2 ** attempt)
        r.raise_for_status()
        rows = r.json()
        by_id = {x["id"]: x for x in rows}
        out = []
        for i in ids:
            row = by_id[i]
            if "error" in row:
                raise RpcError(str(row["error"]))
            out.append(row["result"])
        return out

    def keccak_text(self, text: str) -> str:
        # web3_sha3 expects hex bytes. Using the node avoids a local keccak dependency.
        encoded = "0x" + text.encode().hex()
        return self.call("web3_sha3", [encoded])

    def selector(self, signature: str) -> str:
        if signature not in self._selector_cache:
            self._selector_cache[signature] = self.keccak_text(signature)[:10]
        return self._selector_cache[signature]

    def eth_call(self, to: str, data: str, block: str = "latest") -> str:
        return self.call("eth_call", [{"to": to, "data": data}, block])

    def latest_block(self) -> int:
        return int(self.call("eth_blockNumber", []), 16)

    def block(self, n: int) -> dict:
        return self.call("eth_getBlockByNumber", [hex_int(n), False])

    def gas_price_wei(self) -> int:
        return int(self.call("eth_gasPrice", []), 16)


def block_timestamp(rpc: Rpc, n: int) -> int:
    return int(rpc.block(n)["timestamp"], 16)


def block_at_or_after(rpc: Rpc, target_ts: int, latest: int, max_lookback_blocks: int = 1900) -> int:
    """
    Exact-ish binary search within a bounded range.
    Base docs recommend keeping eth_getLogs block ranges below 2,000 blocks.
    """
    hi = latest
    lo = max(0, latest - max_lookback_blocks)
    lo_ts = block_timestamp(rpc, lo)
    if target_ts <= lo_ts:
        return lo
    while lo < hi:
        mid = (lo + hi) // 2
        ts = block_timestamp(rpc, mid)
        if ts < target_ts:
            lo = mid + 1
        else:
            hi = mid
    return lo


