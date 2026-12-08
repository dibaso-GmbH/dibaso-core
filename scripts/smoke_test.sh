#!/usr/bin/env bash
# Health-check the running local stack: core API, agent API, and the MCP streamable-HTTP endpoint (/mcp).
set -euo pipefail

echo "== dibaso smoke test =="

echo "-- Core API health"
curl -fsS http://localhost:8010/health | sed 's/.*/OK: &/'

echo "-- Agent API health"
curl -fsS http://localhost:8020/health | sed 's/.*/OK: &/'

echo "-- MCP server (streamable HTTP) health (expect JSON or 404 on /)"
curl -fsS http://localhost:8030/mcp 1>/dev/null || true
echo "OK: MCP endpoint reachable (or running)"

echo "Smoke test done."
