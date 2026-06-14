# Changelog

All notable changes to `dispatch-mcp` are recorded here. Versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- **T0 hygiene pass** (`chore/t0-python-hygiene-2026-06-08`):
  - **Tooling** — extended `[tool.ruff]` configuration:
    - `line-length` raised from 88 to 100.
    - Lint rule set expanded to `["E", "F", "W", "I", "N", "UP", "B",
      "A", "C4", "DTZ", "T20", "PT", "Q", "RET", "SIM", "ARG", "PL",
      "RUF"]`.
    - Added `[tool.ruff.lint.per-file-ignores]` to allow `PLC0415`
      (inline imports) in `tests/**` — required for the existing
      late-binding `from dispatch_mcp.server import ...` pattern used
      inside `with patch(...)` blocks.
  - **Test config** — added `addopts` to `[tool.pytest.ini_options]`:
    `-v --tb=short --cov=dispatch_mcp --cov-report=term-missing
    --cov-fail-under=80`. Plain `pytest` now produces a coverage report
    and enforces the 80% threshold.
  - **gitleaks** — added `.github/workflows/gitleaks.yml` to scan pushes
    and pull requests for leaked secrets.
  - **`.env.example`** — documents `OMNIROUTE_URL` (default
    `http://localhost:20128`) and the optional `LOG_LEVEL` knob.
  - **`py.typed` marker** — added `src/dispatch_mcp/py.typed` so
    downstream type checkers consume the inline annotations as a
    typed distribution.
  - **README** — added explicit `## Build`, `## Test` (with
    `Lint & type check` subsection), and clarified `## Run` to use
    the canonical OmniRoute default port.
  - **CHANGELOG** — this file.

### Changed

- `src/dispatch_mcp/server.py` — five `raise ValueError(...)` /
  `raise RuntimeError(...)` statements that previously wrapped onto
  two lines now fit on a single line under the new `line-length = 100`
  budget (auto-applied by `ruff format`).
- `src/dispatch_mcp/server.py:164` — `_handle_signal` second parameter
  renamed `frame` → `_frame` to satisfy `ARG001` (the parameter is
  required by the `signal.signal` callback contract but unused).
- `README.md` — `OMNIROUTE_URL` example port changed from
  `localhost:8080` to `localhost:20128` to match the documented
  OmniRoute default.

### Notes

- `[tool.mypy]` already matched the T0 spec (`strict = true`,
  `python_version = "3.13"`); no change.
- Existing CI workflow (`.github/workflows/ci.yml`) already runs ruff
  format/lint, mypy strict, bandit, safety, and pytest with coverage.
  No new CI steps were added to avoid duplication.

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
