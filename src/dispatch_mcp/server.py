from __future__ import annotations

import asyncio
import logging
import os
import signal
from collections.abc import Awaitable, Callable

from fastmcp import FastMCP

from dispatch_mcp.adapters.omni_http import OmniHttpAdapter
from dispatch_mcp.core.port import Router, Worker
from dispatch_mcp.core.types import JobResult

mcp = FastMCP("dispatch-mcp")
_logger = logging.getLogger("dispatch_mcp")
_log_level = os.environ.get("LOG_LEVEL", "").upper()
if _log_level in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"):
    _logger.setLevel(getattr(logging, _log_level, logging.WARNING))
# NOTE: Do not add DEBUG-level logging of tool arguments (message, tier, payload).
# Dispatch messages may contain sensitive context. If DEBUG is needed for
# troubleshooting, prefer logging route and timing only, never the payload content.
logger = _logger

MAX_MESSAGE_LENGTH = 4096  # bytes — prevents unbounded payload to OmniRoute
# Allowlist of valid dispatch tiers — dispatch_custom must use one of these.
VALID_TIERS = frozenset(
    {
        "worker",
        "main",
        "codeman",
        "freetier",
        "kimi",
        "kimi_thinking",
        "minimax",
        "opus",
        "haiku",
        "gemini",
    }
)

_router: Router = OmniHttpAdapter(logger)
_client = _router.client

def _make_dispatch(tier: str) -> Callable[[str], Awaitable[dict[str, str | bool | None]]]:
    @mcp.tool(name=f"dispatch_{tier}")
    async def dispatch(message: str) -> dict[str, str | bool | None]:
        if len(message.encode()) > MAX_MESSAGE_LENGTH:
            raise ValueError(
                f"message exceeds maximum length of {MAX_MESSAGE_LENGTH} bytes"
            )
        worker: Worker = _router.worker(tier)
        return (await worker(message)).to_dict()

    return dispatch


dispatch_worker = _make_dispatch("worker")
dispatch_main = _make_dispatch("main")
dispatch_codeman = _make_dispatch("codeman")
dispatch_freetier = _make_dispatch("freetier")
dispatch_kimi = _make_dispatch("kimi")
dispatch_kimi_thinking = _make_dispatch("kimi_thinking")
dispatch_minimax = _make_dispatch("minimax")
dispatch_opus = _make_dispatch("opus")
dispatch_haiku = _make_dispatch("haiku")
dispatch_gemini = _make_dispatch("gemini")


@mcp.tool()
async def dispatch_custom(tier: str, message: str) -> dict[str, str | bool | None]:
    if tier not in VALID_TIERS:
        raise ValueError(
            f"Invalid tier '{tier}'. Must be one of: {', '.join(sorted(VALID_TIERS))}"
        )
    if len(message.encode()) > MAX_MESSAGE_LENGTH:
        raise ValueError(
            f"message exceeds maximum length of {MAX_MESSAGE_LENGTH} bytes"
        )
    return (await _router.dispatch(tier=tier, message=message)).to_dict()


@mcp.tool()
async def dispatch_health() -> dict[str, str | bool | None]:
    """Check OmniRoute backend health. Requires OMNIROUTE_URL."""
    return (await _router.health()).to_dict()


@mcp.tool()
async def dispatch_liveness() -> dict[str, str | bool | None]:
    """Return server liveness status. Does not require OmniRoute."""
    return JobResult(status="alive", message="dispatch-mcp").to_dict()


def main() -> None:
    """Start the MCP server. Registers SIGTERM/SIGINT handlers that log intent;
    the event loop (mcp.run) controls its own lifecycle and does not
    guarantee immediate interruption on signal receipt."""

    def _handle_signal(signum: int, frame: object) -> None:
        sig_name = signal.Signals(signum).name
        logger.warning("Received %s, closing OmniRoute client", sig_name)
        asyncio.run(_router.close())

    signal.signal(signal.SIGTERM, _handle_signal)
    signal.signal(signal.SIGINT, _handle_signal)
    mcp.run()
    asyncio.run(_router.close())


if __name__ == "__main__":
    main()
