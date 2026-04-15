# Local Development Modes

**Audience:** developers, contributors, AI agents  
**Last reviewed:** 2026-03-20

## Purpose

Document the two local development modes available in the dibaso compose stack:
**dev-fast** (HTTP-only, minimal setup) and **dev-secure** (HTTPS via Caddy + mkcert).

---

## Mode comparison

| Aspect | dev-fast | dev-secure |
|--------|---------|------------|
| Protocol | HTTP | HTTPS (TLS via mkcert) |
| Reverse proxy | None (Caddy disabled) | Caddy |
| Port binding | Direct service ports on `127.0.0.1` | `127.0.0.1:443` via Caddy |
| Hostnames | `localhost` | `*.dibaso.test` |
| Keycloak redirect | `http://localhost:8080` | `https://auth.dibaso.test` |
| Cookie security | `Secure` flag disabled | `Secure` flag enabled |
| Setup effort | Zero — just run the script | Requires mkcert + /etc/hosts |
| Use when | Backend-only development, quick iteration | Testing HTTPS redirects, cookie policies, OAuth flows |

---

## dev-fast mode

### Start

```bash
scripts/dev_fast_up.sh
# or directly:
docker compose -f compose/docker-compose.yml \
               -f compose/docker-compose.dev-fast.yml \
               up -d --build
```

### Endpoints

| Service | URL |
|---------|-----|
| UI Shell | http://localhost:4173 |
| Core API | http://localhost:8010 |
| Agent API | http://localhost:8020 |
| MCP Server | http://localhost:8030 |
| Keycloak | http://localhost:8080 |

### Notes
- Caddy is disabled via the `disabled` profile — no reverse proxy is running.
- All service ports bind to `127.0.0.1` only (loopback).
- HTTPS redirect is explicitly turned off (`DIBASO_ENFORCE_HTTPS_REDIRECT=false`).

---

## dev-secure mode

### Prerequisites

1. **Install mkcert** — https://github.com/FiloSottile/mkcert
2. **Generate local TLS certificates:**
   ```bash
   scripts/generate_local_tls.sh
   ```
   This creates per-subdomain certificates in `secrets/tls/local/`.
   Alternatively, generate a single wildcard certificate:
   ```bash
   mkcert -cert-file secrets/tls/local/dibaso.test.crt \
          -key-file secrets/tls/local/dibaso.test.key \
          '*.dibaso.test' dibaso.test
   ```
3. **Add /etc/hosts entries:**
   ```
   127.0.0.1  app.dibaso.test api.dibaso.test agent.dibaso.test auth.dibaso.test mcp.dibaso.test knowledge.dibaso.test
   ```

### Start

```bash
scripts/dev_secure_up.sh
# or directly:
docker compose -f compose/docker-compose.yml \
               -f compose/docker-compose.dev-secure.yml \
               up -d --build
```

### Endpoints

| Service | URL |
|---------|-----|
| UI Shell | https://app.dibaso.test |
| Core API | https://api.dibaso.test |
| Agent API | https://agent.dibaso.test |
| MCP Server | https://mcp.dibaso.test |
| Keycloak | https://auth.dibaso.test |
| Knowledge Service | https://knowledge.dibaso.test |

### Notes
- Caddy terminates TLS and proxies to backend services via their internal Docker hostnames.
- All ports bind to `127.0.0.1` only — services are **not** exposed to the LAN.
- HTTPS redirect is enabled (`DIBASO_ENFORCE_HTTPS_REDIRECT=true`).
- Trusted hosts are set per-service to match the expected `*.dibaso.test` subdomain.

---

## Keycloak behavior

### dev-fast
- Keycloak runs at `http://localhost:8080`.
- OAuth redirect URIs must reference `http://localhost:*`.
- Session cookies do not carry the `Secure` flag.

### dev-secure
- Keycloak runs behind Caddy at `https://auth.dibaso.test`.
- OAuth redirect URIs must reference `https://*.dibaso.test`.
- Session cookies carry the `Secure` flag, matching production behavior.

**Important:** The Keycloak realm export in `infra/keycloak/realm-export/` must include redirect URIs for **both** modes if you plan to switch between them.

---

## Loopback-only binding

Both modes bind all public ports to `127.0.0.1` only.  This means:

- Services are **not** reachable from other machines on the local network.
- This is intentional — local dev stacks use hardcoded credentials and should never be exposed.
- If you need LAN access (e.g., mobile testing), use a tunneling solution and ensure you understand the security implications.

---

## Stopping the stack

```bash
docker compose -f compose/docker-compose.yml \
               -f compose/docker-compose.dev-fast.yml \
               down          # dev-fast

docker compose -f compose/docker-compose.yml \
               -f compose/docker-compose.dev-secure.yml \
               down          # dev-secure
```

## Related docs

- [compose/README.md](../../compose/README.md)
- [infra/caddy/README.md](../../infra/caddy/README.md)
- [scripts/generate_local_tls.sh](../../scripts/generate_local_tls.sh)
- [docs/implementation/https_local_dev.md](../implementation/https_local_dev.md)
