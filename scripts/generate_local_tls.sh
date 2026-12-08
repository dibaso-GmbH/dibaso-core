#!/usr/bin/env bash
# Create mkcert certificates for the *.dibaso.test hosts in secrets/tls/local/.
set -euo pipefail

mkdir -p secrets/tls/local

mkcert -install
for host in app auth api agent mcp knowledge; do
  mkcert -cert-file "secrets/tls/local/$host.dibaso.test.crt" -key-file "secrets/tls/local/$host.dibaso.test.key" "$host.dibaso.test"
done

echo ""
echo "Local TLS certificates generated in secrets/tls/local/"
echo ""
echo "[TIP] You may alternatively generate a single wildcard certificate:"
echo "  mkcert -cert-file secrets/tls/local/dibaso.test.crt \\"
echo "         -key-file secrets/tls/local/dibaso.test.key \\"
echo "         '*.dibaso.test' dibaso.test"
echo "Then update the Caddyfile to use the wildcard cert for all site blocks."
echo ""
