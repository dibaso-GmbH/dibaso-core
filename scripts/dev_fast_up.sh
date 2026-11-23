#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

echo "Starting dibaso dev-fast (HTTP-only, no Caddy)..."
# --build: the dibaso/*:local images exist only locally. Without it, compose
# first tries to pull them from Docker Hub ("pull access denied ... repository
# does not exist") and reuses stale images after code changes. Layer caching
# keeps unchanged services fast.
docker compose -f compose/docker-compose.yml \
               -f compose/docker-compose.dev-fast.yml \
               up -d --build "$@"

echo ""
echo "  UI:        http://localhost:4173"
echo "  Core API:  http://localhost:8010"
echo "  Agent API: http://localhost:8020"
echo "  MCP:       http://localhost:8030"
echo "  Keycloak:  http://localhost:8080"
