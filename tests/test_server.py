"""Tests for dispatch_mcp.server."""

from __future__ import annotations

import asyncio
from unittest.mock import AsyncMock, patch

import pytest

from dispatch_mcp.core.types import JobResult


def run_async(result: object) -> object:
    return asyncio.run(result)


class TestDispatchCustom:
    def test_dispatch_custom_success(self) -> None:
        with patch("dispatch_mcp.server._router") as mock_router:
            mock_router.dispatch = AsyncMock(
                return_value=JobResult(ok=True, tier="worker", message="hello")
            )

            from dispatch_mcp.server import dispatch_custom

            result = run_async(dispatch_custom("worker", "hello"))
            mock_router.dispatch.assert_awaited_once_with(tier="worker", message="hello")
            assert result == {"ok": True, "tier": "worker", "message": "hello"}

    def test_dispatch_custom_propagates_router_error(self) -> None:
        with patch("dispatch_mcp.server._router") as mock_router:
            mock_router.dispatch = AsyncMock(side_effect=RuntimeError("boom"))

            from dispatch_mcp.server import dispatch_custom

            with pytest.raises(RuntimeError, match="boom"):
                run_async(dispatch_custom("main", "test"))

    def test_invalid_tier_raises(self) -> None:
        from dispatch_mcp.server import dispatch_custom

        with pytest.raises(ValueError, match="Invalid tier 'rogue'"):
            run_async(dispatch_custom("rogue", "test"))

    def test_missing_omniroute_url_bubbles_from_router(self) -> None:
        with patch("dispatch_mcp.server._router") as mock_router:
            mock_router.dispatch = AsyncMock(side_effect=ValueError("OMNIROUTE_URL missing"))

            from dispatch_mcp.server import dispatch_custom

            with pytest.raises(ValueError, match="OMNIROUTE_URL"):
                run_async(dispatch_custom("worker", "test"))


class TestDispatchHealth:
    def test_dispatch_health_success(self) -> None:
        with patch("dispatch_mcp.server._router") as mock_router:
            mock_router.health = AsyncMock(return_value=JobResult(status="ok", error=None))

            from dispatch_mcp.server import dispatch_health

            result = run_async(dispatch_health())
            mock_router.health.assert_awaited_once_with()
            assert result == {"status": "ok"}


class TestNamedDispatchTools:
    @pytest.mark.parametrize(
        "tool_func,tier",
        [
            ("dispatch_worker", "worker"),
            ("dispatch_main", "main"),
            ("dispatch_codeman", "codeman"),
            ("dispatch_freetier", "freetier"),
            ("dispatch_kimi", "kimi"),
            ("dispatch_kimi_thinking", "kimi_thinking"),
            ("dispatch_minimax", "minimax"),
            ("dispatch_opus", "opus"),
            ("dispatch_haiku", "haiku"),
            ("dispatch_gemini", "gemini"),
        ],
    )
    def test_named_tool_exists_and_callable(self, tool_func: str, tier: str) -> None:
        with patch("dispatch_mcp.server._router") as mock_router:
            mock_router.worker.return_value = AsyncMock(
                return_value=JobResult(ok=True, tier=tier, message="hello")
            )

            from dispatch_mcp import server

            func = getattr(server, tool_func)
            assert callable(func)
            result = run_async(func("hello"))
            mock_router.worker.assert_called_with(tier)
            assert result == {"ok": True, "tier": tier, "message": "hello"}

    def test_dispatch_worker_rejects_oversized_message(self) -> None:
        with patch("dispatch_mcp.server._router") as mock_router:
            from dispatch_mcp.server import dispatch_worker

            oversized = "x" * (4096 + 1)
            with pytest.raises(ValueError, match="exceeds maximum length"):
                run_async(dispatch_worker(oversized))
            mock_router.worker.assert_not_called()


class TestSanitizeResponse:
    def test_sanitize_response_strips_internal_keys(self) -> None:
        from dispatch_mcp.adapters.omni_http import OmniHttpAdapter
        from dispatch_mcp.server import logger

        response = {
            "ok": True,
            "tier": "worker",
            "message": "hello",
            "internal_host": "omniroute-1.internal",
            "stack_trace": "Traceback (most recent call last):\n  ...",
            "db_password": "hunter2",
        }
        result = OmniHttpAdapter(logger)._sanitize_response(response)
        assert result == {"ok": True, "tier": "worker", "message": "hello"}


class TestDispatchLiveness:
    def test_dispatch_liveness_returns_status(self) -> None:
        from dispatch_mcp.server import dispatch_liveness

        result = run_async(dispatch_liveness())
        assert result == {"status": "alive", "message": "dispatch-mcp"}
