import os
import json
import time
from datetime import datetime, timezone

# Import the recovered module. Adjust path if package layout differs.
try:
    from src.treasure_hunter import live_market as live_market_module
except Exception:
    # Try alternative import path
    try:
        import src.treasure_hunter.live_market as live_market_module
    except Exception as e:
        live_market_module = None
        import traceback
        _import_error = traceback.format_exc()

BASE_RPC_URL = os.environ.get("BASE_RPC_URL", "https://mainnet.base.org")

def _now_iso():
    return datetime.now(timezone.utc).isoformat()

def _make_response(status, payload, code=200):
    body = json.dumps(payload, default=str)
    return ("200 OK", [("Content-Type", "application/json")], body)

def handler(environ, start_response):
    # WSGI-style handler for Vercel Python serverless
    if live_market_module is None:
        payload = {
            "status": "error",
            "chain": "base",
            "chainId": None,
            "observedAt": _now_iso(),
            "error": "live_market module import failed",
            "importError": _import_error
        }
        start_response("500 Internal Server Error", [("Content-Type", "application/json")])
        return [json.dumps(payload).encode()]

    # Determine pool address from repo config or environment
    pool_address = os.environ.get("CAPITAL_FLOW_POOL_ADDRESS")
    if not pool_address:
        # If the recovered module exposes a default pool, use it; otherwise error
        pool_address = getattr(live_market_module, "DEFAULT_POOL_ADDRESS", None)

    if not pool_address:
        payload = {
            "status": "error",
            "chain": "base",
            "chainId": None,
            "observedAt": _now_iso(),
            "error": "No verified pool address found in environment or live_market module"
        }
        start_response("400 Bad Request", [("Content-Type", "application/json")])
        return [json.dumps(payload).encode()]

    # Call the module's observation function. Try common names; adapt if needed.
    observe_fn = None
    for name in ("observe_pool", "observe", "get_live_market", "observe_live"):
        observe_fn = getattr(live_market_module, name, None)
        if callable(observe_fn):
            break

    if not callable(observe_fn):
        payload = {
            "status": "error",
            "chain": "base",
            "chainId": None,
            "observedAt": _now_iso(),
            "error": "live_market module does not expose an observation function. Expected one of observe_pool, observe, get_live_market, observe_live"
        }
        start_response("500 Internal Server Error", [("Content-Type", "application/json")])
        return [json.dumps(payload).encode()]

    # Execute observation with safe error handling
    try:
        result = observe_fn(pool_address=pool_address, base_rpc_url=BASE_RPC_URL)
    except TypeError:
        # try without kwargs
        try:
            result = observe_fn(pool_address, BASE_RPC_URL)
        except Exception as e:
            start_response("500 Internal Server Error", [("Content-Type", "application/json")])
            payload = {
                "status": "error",
                "chain": "base",
                "chainId": None,
                "observedAt": _now_iso(),
                "error": "Observation failed",
                "exception": str(e)
            }
            return [json.dumps(payload).encode()]
    except Exception as e:
        start_response("500 Internal Server Error", [("Content-Type", "application/json")])
        payload = {
            "status": "error",
            "chain": "base",
            "chainId": None,
            "observedAt": _now_iso(),
            "error": "Observation failed",
            "exception": str(e)
        }
        return [json.dumps(payload).encode()]

    # Normalize response shape if needed. If the module already returns normalized dict, pass through.
    # Expected minimal contract (adapt if module returns different keys)
    payload = {
        "status": "live" if result and result.get("quality", {}).get("live", False) else "degraded",
        "chain": "base",
        "chainId": 8453,
        "observedAt": _now_iso(),
        "blockNumber": result.get("blockNumber") if result else None,
        "pool": result.get("pool") if result else None,
        "quality": result.get("quality") if result else {"live": False, "missingFields": ["observation_failed"]}
    }

    start_response("200 OK", [("Content-Type", "application/json")])
    return [json.dumps(payload, default=str).encode()]
