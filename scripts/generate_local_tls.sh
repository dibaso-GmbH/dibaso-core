#!/usr/bin/env bash
set -euo pipefail

mkdir -p secrets/tls/local

mkcert -install
mkcert -cert-file secrets/tls/local/app.dibaso.test.crt -key-file secrets/tls/local/app.dibaso.test.key app.dibaso.test
mkcert -cert-file secrets/tls/local/auth.dibaso.test.crt -key-file secrets/tls/local/auth.dibaso.test.key auth.dibaso.test
mkcert -cert-file secrets/tls/local/api.dibaso.test.crt -key-file secrets/tls/local/api.dibaso.test.key api.dibaso.test
mkcert -cert-file secrets/tls/local/agent.dibaso.test.crt -key-file secrets/tls/local/agent.dibaso.test.key agent.dibaso.test
mkcert -cert-file secrets/tls/local/mcp.dibaso.test.crt -key-file secrets/tls/local/mcp.dibaso.test.key mcp.dibaso.test
mkcert -cert-file secrets/tls/local/knowledge.dibaso.test.crt -key-file secrets/tls/local/knowledge.dibaso.test.key knowledge.dibaso.test

echo ""
echo "Local TLS certificates generated in secrets/tls/local/"
echo ""
echo "[TIP] You may alternatively generate a single wildcard certificate:"
echo "  mkcert -cert-file secrets/tls/local/dibaso.test.crt \\"
echo "         -key-file secrets/tls/local/dibaso.test.key \\"
echo "         '*.dibaso.test' dibaso.test"
echo "Then update the Caddyfile to use the wildcard cert for all site blocks."
echo ""
