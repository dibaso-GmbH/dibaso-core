#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

echo "Starting dibaso dev-fast (HTTP-only, no Caddy)..."
docker compose -f compose/docker-compose.yml \
               -f compose/docker-compose.dev-fast.yml \
               up -d "$@"

echo ""
echo "  UI:        http://localhost:4173"
echo "  Core API:  http://localhost:8010"
echo "  Agent API: http://localhost:8020"
echo "  MCP:       http://localhost:8030"
echo "  Keycloak:  http://localhost:8080"
