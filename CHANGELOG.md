# Changelog

All notable changes to `dispatch-mcp` are recorded here. Versions follow
[Semantic Versioning](https://semver.org/).

## [0.2.0] - 2026-06-12

### Added

- **`dispatch_mcp.health` module** — production-hardening surface
  with three pure-Python functions:
  - `liveness()` — cheap process-liveness probe. Returns
    `{"status": "alive", "server", "uptime_seconds"}`. No I/O.
  - `readiness(*, check_omniroute=False, timeout=2.0)` — readiness
    probe. Validates the `OMNIROUTE_URL` configuration and, when
    `check_omniroute=True`, performs a lightweight `GET /health`
    against the upstream. Defaults to a config-only check so
    kubelet probes do not stampede the dispatch backend.
  - `metrics()` — Prometheus text exposition placeholder with `dispatch_mcp_up`,
    `dispatch_mcp_uptime_seconds`, `dispatch_mcp_dispatches_total`,
    and `dispatch_mcp_dispatch_errors_total`. Counter values are
    zeroed pending future instrumentation.
- **Tests** — `tests/test_health.py` covers liveness, readiness (config
  + upstream variants), and metrics serialization.

## [0.1.0] - 2026-06-08

### Added

- Initial MCP server with tier-based dispatch tools via OmniRoute.
- Per-tier dispatch tools (`dispatch_worker`, `dispatch_main`, … `dispatch_gemini`).
- `dispatch_custom` for arbitrary tier dispatch.
- `dispatch_health` and `dispatch_liveness` FastMCP tools.
