from __future__ import annotations

import json
import logging
import os
from urllib.parse import urlparse

import httpx

from dispatch_mcp.core.port import Worker
from dispatch_mcp.core.types import JobResult

MAX_RESPONSE_LENGTH = 1024 * 1024
_ALLOWED_RESPONSE_KEYS = frozenset({"ok", "tier", "message", "status", "error"})


class OmniHttpAdapter:
    """HTTP adapter for the OmniRoute backend."""

    def __init__(self, logger: logging.Logger) -> None:
        self._logger = logger
        self._client = httpx.AsyncClient(
            timeout=10,
            follow_redirects=False,
            limits=httpx.Limits(keepalive_expiry=60),
        )

    @property
    def client(self) -> httpx.AsyncClient:
        return self._client

    def worker(self, tier: str) -> Worker:
        async def dispatch_worker(message: str) -> JobResult:
            return await self.dispatch(tier=tier, message=message)

        return dispatch_worker

    async def dispatch(self, tier: str, message: str) -> JobResult:
        body = await self._post("dispatch", {"tier": tier, "message": message})
        return JobResult(**body)

    async def health(self) -> JobResult:
        body = await self._post("health", {})
        return JobResult(**body)

    async def close(self) -> None:
        await self._client.aclose()

    async def _post(self, route: str, payload: dict[str, str]) -> dict[str, str | bool | None]:
        base = os.environ.get("OMNIROUTE_URL")
        if not base:
            raise ValueError(
                "OMNIROUTE_URL environment variable is not set. "
                "Set it to the base URL of the dispatch backend before starting the server."
            )
        parsed = urlparse(base)
        if parsed.scheme not in ("http", "https"):
            raise ValueError(
                f"OMNIROUTE_URL must use http or https scheme, got: {parsed.scheme!r}"
            )
        try:
            response = await self._client.post(
                f"{base.rstrip('/')}/{route.lstrip('/')}",
                json=payload,
            )
            response.raise_for_status()
            body_size = len(response.content)
            if body_size > MAX_RESPONSE_LENGTH:
                raise RuntimeError(
                    f"OmniRoute response body ({body_size} bytes) exceeds "
                    f"maximum allowed size ({MAX_RESPONSE_LENGTH} bytes) for route '{route}'"
                )
            return self._sanitize_response(response.json())
        except httpx.TimeoutException as exc:
            self._logger.error("OmniRoute timeout for route %s: %s", route, exc)
            raise
        except httpx.HTTPStatusError as exc:
            self._logger.error(
                "OmniRoute HTTP error %s for route %s: %s",
                exc.response.status_code,
                route,
                exc,
            )
            raise
        except httpx.RequestError as exc:
            self._logger.error("OmniRoute request error for route %s: %s", route, exc)
            raise
        except json.JSONDecodeError as exc:
            self._logger.error(
                "OmniRoute returned non-JSON response for route %s: %s",
                route,
                exc,
            )
            raise RuntimeError(
                f"OmniRoute returned an invalid response for route '{route}'"
            ) from exc

    @staticmethod
    def _sanitize_response(response: dict[str, object]) -> dict[str, str | bool | None]:
        return {
            key: value
            for key, value in response.items()
            if key in _ALLOWED_RESPONSE_KEYS and isinstance(value, (str, bool, type(None)))
        }
