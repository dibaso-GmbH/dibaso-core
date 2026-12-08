#!/usr/bin/env bash
# Start the HTTP-only dev-fast stack. --build because the dibaso/*:local images exist only locally: without it
# compose tries Docker Hub and reuses stale images; layer caching keeps unchanged services fast.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "Starting dibaso dev-fast (HTTP-only, no Caddy)..."
docker compose -f compose/docker-compose.yml \
               -f compose/docker-compose.dev-fast.yml \
               up -d --build "$@"

echo ""
echo "  UI:        http://localhost:4173"
echo "  Core API:  http://localhost:8010"
echo "  Agent API: http://localhost:8020"
echo "  MCP:       http://localhost:8030"
echo "  Keycloak:  http://localhost:8080"
