"""Tests for the protocol compliance mock backend harness.

W2.1 of the V5 plan: covers the foundation that the 5 protocol
compliance tests in W2.2+ will build on.
"""

from __future__ import annotations

import asyncio
import time

import pytest

from conftest import MockBackend


class TestMockBackendConstruction:
    """Initialization and default attribute values."""

    def test_default_tier_is_main(self) -> None:
        backend = MockBackend()
        assert backend.tier == "main"

    def test_custom_tier_is_settable(self) -> None:
        backend = MockBackend(tier="explore")
        assert backend.tier == "explore"

    def test_default_status_code_is_200(self) -> None:
        backend = MockBackend()
        assert backend.status_code == 200

    def test_default_response_delay_is_zero(self) -> None:
        backend = MockBackend()
        assert backend.response_delay_ms == 0

    def test_default_response_body_is_ok(self) -> None:
        backend = MockBackend()
        assert backend.response_body == {"ok": True}


class TestMockBackendHandle:
    """The async handle() contract."""

    def test_handle_returns_configured_response_body(self) -> None:
        body = {"answer": 42, "tier": "main"}
        backend = MockBackend(response_body=body)
        result = asyncio.run(backend.handle({"prompt": "meaning"}))
        assert result == body

    def test_handle_returns_default_body_when_none_configured(self) -> None:
        backend = MockBackend()
        result = asyncio.run(backend.handle({"prompt": "x"}))
        assert result == {"ok": True}

    def test_handle_respects_response_delay(self) -> None:
        backend = MockBackend(response_delay_ms=50)
        start = time.monotonic()
        result = asyncio.run(backend.handle({"prompt": "x"}))
        elapsed_ms = (time.monotonic() - start) * 1000.0
        assert result == {"ok": True}
        assert elapsed_ms >= 45.0  # allow scheduler slack

    def test_handle_does_not_delay_when_zero(self) -> None:
        backend = MockBackend(response_delay_ms=0)
        start = time.monotonic()
        asyncio.run(backend.handle({"prompt": "x"}))
        elapsed_ms = (time.monotonic() - start) * 1000.0
        assert elapsed_ms < 50.0  # generous bound to avoid CI flakes

    def test_handle_raises_on_error_status_with_error_key(self) -> None:
        backend = MockBackend(
            status_code=503,
            response_body={"error": "upstream_timeout"},
        )
        with pytest.raises(RuntimeError, match="upstream_timeout"):
            asyncio.run(backend.handle({"prompt": "x"}))

    def test_handle_does_not_raise_on_error_status_without_error_key(self) -> None:
        backend = MockBackend(
            status_code=404,
            response_body={"detail": "not found"},
        )
        result = asyncio.run(backend.handle({"prompt": "x"}))
        assert result == {"detail": "not found"}

    def test_handle_does_not_raise_on_success_status_with_error_key(self) -> None:
        # The "error" key is only meaningful when paired with a failure status.
        backend = MockBackend(
            status_code=200,
            response_body={"error": "ignored-on-2xx"},
        )
        result = asyncio.run(backend.handle({"prompt": "x"}))
        assert result == {"error": "ignored-on-2xx"}


class TestMockBackendFixture:
    """The pytest fixture exposed by conftest.py."""

    def test_fixture_yields_mock_backend_instance(
        self, mock_backend: MockBackend
    ) -> None:
        assert isinstance(mock_backend, MockBackend)
        assert mock_backend.tier == "main"
        assert mock_backend.status_code == 200
        assert mock_backend.response_delay_ms == 0

    def test_fixture_yields_fresh_instance_per_test(
        self, mock_backend: MockBackend
    ) -> None:
        # Mutating the fixture-provided instance must not leak across tests.
        mock_backend.tier = "mutated"
        assert mock_backend.tier == "mutated"
