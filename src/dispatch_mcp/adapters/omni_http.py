"""Secondary adapter for the OmniRoute HTTP API.

This module provides the outbound HTTP implementation of the worker port for
dispatching jobs into OmniRoute from the dispatch-mcp service.
"""

from __future__ import annotations

import logging
from typing import Any, Protocol

import httpx

logger = logging.getLogger(__name__)


class Worker(Protocol):
    """Protocol for worker adapters that dispatch and cancel jobs."""

    async def dispatch(self, job: dict[str, Any]) -> dict[str, Any]:
        """Dispatch a job to a backing worker implementation."""

    async def cancel(self, job_id: str) -> bool:
        """Cancel a running job by identifier."""

    def health(self) -> dict[str, Any]:
        """Return health information for the backing worker."""


class OmniHttpAdapter(Worker):
    """HTTP adapter for OmniRoute-backed worker operations."""

    def __init__(self, base_url: str, timeout: float = 30.0) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._client = httpx.AsyncClient(base_url=self._base_url, timeout=timeout)

    async def dispatch(self, job: dict[str, Any]) -> dict[str, Any]:
        """Submit a job to OmniRoute's chat completions endpoint."""
        try:
            response = await self._client.post("/v1/chat/completions", json=job)
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPStatusError:
            logger.exception("OmniRoute dispatch returned HTTP error")
            raise
        except httpx.RequestError:
            logger.exception("OmniRoute dispatch request failed")
            raise
        except ValueError:
            logger.exception("OmniRoute dispatch returned invalid JSON")
            raise

        if not isinstance(payload, dict):
            logger.error("OmniRoute dispatch response was not an object")
            raise TypeError("OmniRoute dispatch response must be a JSON object")
        return payload

    async def cancel(self, job_id: str) -> bool:
        """Cancel a previously submitted OmniRoute job."""
        try:
            response = await self._client.post(f"/v1/jobs/{job_id}/cancel")
        except httpx.RequestError:
            logger.exception("OmniRoute cancel request failed for job_id=%s", job_id)
            return False

        if response.status_code == httpx.codes.OK:
            return True

        try:
            response.raise_for_status()
        except httpx.HTTPStatusError:
            logger.exception("OmniRoute cancel returned HTTP error for job_id=%s", job_id)
            return False
        return False

    def health(self) -> dict[str, Any]:
        """Read OmniRoute health information from the HTTP health endpoint."""
        try:
            with httpx.Client(base_url=self._base_url, timeout=self._timeout) as client:
                response = client.get("/health")
                response.raise_for_status()
                payload = response.json()
        except httpx.HTTPStatusError:
            logger.exception("OmniRoute health check returned HTTP error")
            return {"status": {"ok": False}}
        except httpx.RequestError:
            logger.exception("OmniRoute health request failed")
            return {"status": {"ok": False}}
        except ValueError:
            logger.exception("OmniRoute health returned invalid JSON")
            return {"status": {"ok": False}}

        return {"status": payload}

    async def aclose(self) -> None:
        """Close the underlying async HTTP client."""
        await self._client.aclose()
