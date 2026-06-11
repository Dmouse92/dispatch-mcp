from __future__ import annotations

from typing import Any

import httpx


class OmniHttpAdapter:
    """HTTP adapter for OmniRoute dispatch endpoints."""

    def __init__(self, base_url: str, client: httpx.Client | None = None) -> None:
        self.base_url = base_url.rstrip("/")
        self._client = client or httpx.Client(timeout=10.0)

    def dispatch(
        self,
        message: str,
        tier: str,
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        response = self._client.post(
            f"{self.base_url}/dispatch",
            json={"message": message, "tier": tier, "payload": payload or {}},
        )
        response.raise_for_status()
        return response.json()

    def health(self) -> dict[str, Any]:
        response = self._client.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()

    def cancel(self, request_id: str) -> bool:
        response = self._client.post(f"{self.base_url}/cancel", json={"request_id": request_id})
        response.raise_for_status()
        body = response.json()
        return bool(body.get("ok", False))
