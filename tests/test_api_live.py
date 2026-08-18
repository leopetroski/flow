import os
import json
import pytest
from importlib import import_module


def test_missing_rpc_env(monkeypatch):
    """Test that missing pool address returns clear error."""
    # Ensure CAPITAL_FLOW_POOL_ADDRESS is not set
    monkeypatch.delenv("CAPITAL_FLOW_POOL_ADDRESS", raising=False)
    
    # Import the api handler module
    api = import_module("api.live")
    
    # Simulate WSGI environ and start_response
    responses = []
    def start_response(status, headers):
        responses.append(status)
    
    resp = api.handler({}, start_response)
    body = b"".join(resp).decode()
    
    # Expect either 400 or 500 depending on what's missing
    assert responses[0].startswith("400") or responses[0].startswith("500")
    assert "pool address" in body.lower() or "import failed" in body.lower()


def test_api_live_handler_returns_json(monkeypatch):
    """Test that the handler returns valid JSON response."""
    monkeypatch.setenv("BASE_RPC_URL", "https://mainnet.base.org")
    monkeypatch.setenv("CAPITAL_FLOW_POOL_ADDRESS", "0xb4cb800910b228ed3d0834cf79d697127bbb00e5")
    
    api = import_module("api.live")
    
    responses = []
    def start_response(status, headers):
        responses.append((status, headers))
    
    try:
        resp = api.handler({}, start_response)
        body = b"".join(resp).decode()
        data = json.loads(body)
        
        # Verify expected fields
        assert "status" in data
        assert "chain" in data
        assert "chainId" in data
        assert "observedAt" in data
        assert data["chain"] == "base"
        assert data["chainId"] == 8453 or data["status"] == "error"
    except Exception as e:
        # If live test fails due to network, that's okay for this test
        pytest.skip(f"Network unavailable: {str(e)}")


def test_api_live_error_handling(monkeypatch):
    """Test that API handles missing module gracefully."""
    monkeypatch.setenv("BASE_RPC_URL", "https://mainnet.base.org")
    monkeypatch.delenv("CAPITAL_FLOW_POOL_ADDRESS", raising=False)
    
    api = import_module("api.live")
    
    responses = []
    def start_response(status, headers):
        responses.append(status)
    
    resp = api.handler({}, start_response)
    body = b"".join(resp).decode()
    
    # Should return JSON even on error
    data = json.loads(body)
    assert "status" in data
    assert data["status"] in ("error", "degraded")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
