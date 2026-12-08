#!/usr/bin/env bash
# Generates the mkcert wildcard certificate that infra/caddy/Caddyfile loads in TLS_MODE=static.
set -euo pipefail

mkdir -p secrets/tls/local
mkcert -install
mkcert -cert-file secrets/tls/local/dibaso.test.crt -key-file secrets/tls/local/dibaso.test.key '*.dibaso.test' dibaso.test
