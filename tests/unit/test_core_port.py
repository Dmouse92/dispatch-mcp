from __future__ import annotations

from typing import Any

from dispatch_mcp.core.port import Router, Worker


class FakeWorker:
    def dispatch(
        self,
        message: str,
        tier: str,
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        return {"message": message, "tier": tier, "payload": payload or {}}


class FakeRouter:
    def health(self) -> dict[str, Any]:
        return {"status": "ok"}

    def cancel(self, request_id: str) -> bool:
        return request_id == "req-123"


class NotARouter:
    def health(self) -> dict[str, Any]:
        return {"status": "partial"}


def test_worker_protocol_accepts_structural_implementation() -> None:
    worker = FakeWorker()

    assert isinstance(worker, Worker)
    assert worker.dispatch("hello", "worker", {"trace": True})["tier"] == "worker"


def test_router_protocol_accepts_structural_implementation() -> None:
    router = FakeRouter()

    assert isinstance(router, Router)
    assert router.health() == {"status": "ok"}
    assert router.cancel("req-123") is True


def test_non_conforming_type_is_rejected_by_protocol_checks() -> None:
    candidate = NotARouter()

    assert not isinstance(candidate, Router)
    assert not isinstance(candidate, Worker)
