from __future__ import annotations

import asyncio

from unittest.mock import patch

import pytest

from dispatch_mcp.core.types import JobResult
from dispatch_mcp import server


class _FakeRouter:
    async def dispatch(self, message: str, tier: str, payload: dict | None = None) -> JobResult:
        return JobResult(ok=True, tier=tier, message=message)


def test_job_result_to_dict_omits_none_values() -> None:
    result = JobResult(ok=True, message="ok")

    assert result.to_dict() == {"ok": True, "message": "ok"}


def test_dispatch_custom_rejects_invalid_tier() -> None:
    with pytest.raises(ValueError, match="Invalid tier 'invalid-tier'"):
        asyncio.run(server.dispatch_custom("invalid-tier", "hello"))


def test_dispatch_custom_returns_serialized_result() -> None:
    with patch("dispatch_mcp.server._router", new=_FakeRouter()):
        result = asyncio.run(server.dispatch_custom("worker", "hello"))

    assert result == {"ok": True, "tier": "worker", "message": "hello"}
