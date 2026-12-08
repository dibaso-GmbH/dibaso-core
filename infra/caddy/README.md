# infra/caddy

**Audience:** operators, developers, and AI agents
**Last reviewed:** 2026-05-28

## Purpose

This directory contains the Caddy reverse-proxy configuration and Dockerfile used for local HTTPS (dev-secure mode) in the compose stack.

## Contents

| File | Purpose |
|------|---------|
| `Caddyfile` | One wildcard site for `*.DIBASO_DOMAIN`: TLS termination and per-subdomain upstream routing. Compose mounts it. |
| `Dockerfile.caddy` | Builds Caddy with the Scaleway and Hetzner DNS plugins used by `TLS_MODE=dynamic`. |

## How local HTTPS / dev-secure mode uses these files

When running the stack with `scripts/dev_secure_up.sh` or the dev-secure compose overlay (`compose/docker-compose.dev-secure.yml`), Caddy acts as the TLS-terminating reverse proxy in front of backend services. `TLS_MODE=static` (default) loads the wildcard certificate `secrets/tls/local/<DIBASO_DOMAIN>.crt` from `scripts/generate_local_tls.sh`; `TLS_MODE=dynamic` obtains it via ACME DNS-01 from `DNS_PROVIDER` (`hetzner` or `scaleway`) with `DNS_API_TOKEN` (Scaleway also needs `SCW_ORGANIZATION_ID`).

See also:
- [docs/implementation/https_local_dev.md](../../docs/implementation/https_local_dev.md)
- [scripts/generate_local_tls.sh](../../scripts/generate_local_tls.sh)

## What not to edit casually

- **`Caddyfile` upstream routes** — changing service names or ports here will break the dev-secure stack. Always update compose docs and the corresponding service definitions if you change routing.
- **TLS settings** — local TLS is for development only. Do not commit production certificates or private keys.

## Related docs

- [compose/README.md](../../compose/README.md)
- [scripts/README.md](../../scripts/README.md)
- [docs/development/local_dev_modes.md](../../docs/development/local_dev_modes.md)
