"""Port interfaces for the hexagonal architecture core layer.

These protocols define the boundary contracts that infrastructure adapters
must implement for worker dispatch and request routing behavior.
"""

from __future__ import annotations

from typing import Protocol


class Worker(Protocol):
    """Worker-side contract for dispatch lifecycle operations."""

    async def dispatch(self, job: dict[str, object]) -> dict[str, object]:
        """Dispatch a job payload and return the worker response."""

    async def cancel(self, job_id: str) -> bool:
        """Cancel a previously submitted job by identifier."""

    def health(self) -> dict[str, object]:
        """Return health details for the worker implementation."""


class Router(Protocol):
    """Router-side contract for profile-based request dispatch."""

    async def route(self, request: dict[str, object]) -> dict[str, object]:
        """Route a request payload and return the routing result."""

    def get_backend(self, profile: str) -> str | None:
        """Resolve the backend name for a profile, if configured."""
