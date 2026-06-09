from __future__ import annotations

from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class Worker(Protocol):
    """Port for dispatching work through an adapter."""

    def dispatch(self, message: str, tier: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        """Dispatch a message and return the backend response."""


@runtime_checkable
class Router(Protocol):
    """Port for adapter health and cancellation operations."""

    def health(self) -> dict[str, Any]:
        """Return backend health information."""

    def cancel(self, request_id: str) -> bool:
        """Cancel a previously created request."""
