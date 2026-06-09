from __future__ import annotations

import httpx
import respx

from dispatch_mcp.adapters.omni_http import OmniHttpAdapter


@respx.mock
def test_dispatch_returns_dict() -> None:
    route = respx.post("https://omni.example/dispatch").mock(
        return_value=httpx.Response(200, json={"ok": True, "status": "queued"})
    )
    adapter = OmniHttpAdapter("https://omni.example")

    result = adapter.dispatch("hello", "worker", {"priority": "high"})

    assert route.called
    assert isinstance(result, dict)
    assert result == {"ok": True, "status": "queued"}


@respx.mock
def test_health_handles_200() -> None:
    route = respx.get("https://omni.example/health").mock(
        return_value=httpx.Response(200, json={"status": "ok"})
    )
    adapter = OmniHttpAdapter("https://omni.example")

    result = adapter.health()

    assert route.called
    assert result["status"] == "ok"


@respx.mock
def test_cancel_returns_bool() -> None:
    route = respx.post("https://omni.example/cancel").mock(
        return_value=httpx.Response(200, json={"ok": True})
    )
    adapter = OmniHttpAdapter("https://omni.example")

    result = adapter.cancel("req-123")

    assert route.called
    assert isinstance(result, bool)
    assert result is True
