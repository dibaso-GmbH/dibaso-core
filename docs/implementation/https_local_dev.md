# Local HTTPS development workflow

## Prerequisites

1. Install [mkcert](https://github.com/FiloSottile/mkcert) on the developer machine.
2. Run `mkcert -install` to set up the local CA.

## Generate local certificates

```bash
./scripts/generate_local_tls.sh
```

This generates certificates into `secrets/tls/local/` for:
- app.dibaso.test
- auth.dibaso.test
- api.dibaso.test
- agent.dibaso.test
- mcp.dibaso.test
- knowledge.dibaso.test

## Configure local DNS

Add to `/etc/hosts` (Linux/macOS) or `C:\Windows\System32\drivers\etc\hosts` (Windows):

```
127.0.0.1 app.dibaso.test auth.dibaso.test api.dibaso.test agent.dibaso.test mcp.dibaso.test knowledge.dibaso.test
```

## Start the stack

```bash
cp .env.example .env
docker compose -f compose/docker-compose.yml --profile full up -d --build
```

## Access

Open https://app.dibaso.test in your browser.

- The browser should show a valid certificate (trusted via mkcert local CA).
- HTTP requests to any `*.dibaso.test` hostname are automatically redirected to HTTPS by Caddy.
- API endpoints: https://api.dibaso.test/health, https://agent.dibaso.test/health
- Keycloak: https://auth.dibaso.test

## Rules

- Never commit generated certificate or private-key files.
- All TLS material lives under `secrets/tls/` which is gitignored.
- The mkcert root CA private key should never be shared or committed.

## Architecture

```
Browser → Caddy (TLS termination, 80→443 redirect)
  → ui-shell:4173
  → core-api:8010
  → agent-api:8020
  → mcp-server:8030
  → keycloak:8080
  → knowledge-service:8040
```

Internal service-to-service traffic remains plain HTTP in Phase 1.
East-west TLS is deferred to Phase 2.
