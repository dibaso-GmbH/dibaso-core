#!/usr/bin/env bash
# Start the HTTPS dev-secure stack behind Caddy (docs/development/local_dev_modes.md).
set -euo pipefail
cd "$(dirname "$0")/.."

echo "Starting dibaso dev-secure (HTTPS via Caddy)..."
docker compose -f compose/docker-compose.yml \
               -f compose/docker-compose.dev-secure.yml \
               up -d "$@"

echo ""
echo "  UI:        https://app.dibaso.test"
echo "  Core API:  https://api.dibaso.test"
echo "  Agent API: https://agent.dibaso.test"
echo "  Auth:      https://auth.dibaso.test"
echo "  MCP:       https://mcp.dibaso.test"
echo ""
echo "Requires /etc/hosts entries and mkcert certs in secrets/tls/local/"
echo "See docs/development/local_dev_modes.md for full setup instructions."
