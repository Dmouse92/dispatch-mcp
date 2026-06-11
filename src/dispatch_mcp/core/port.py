from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Protocol

from dispatch_mcp.core.types import JobResult

Worker = Callable[[str], Awaitable[JobResult]]


class Router(Protocol):
    """Port for dispatch and health transport."""

    def worker(self, tier: str) -> Worker:
        """Return a worker bound to a dispatch tier."""

    async def dispatch(self, tier: str, message: str) -> JobResult:
        """Dispatch a message to a named tier."""

    async def health(self) -> JobResult:
        """Fetch backend health."""

    async def close(self) -> None:
        """Release transport resources."""
