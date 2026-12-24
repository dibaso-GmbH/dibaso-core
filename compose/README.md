# Local compose stack

**Audience:** humans and AI agents
**Last reviewed:** 2026-12-09

## Purpose

The compose stack defines the complete local development environment. Services are organized into a **basic** (default) profile, a **full** profile and a **storage** profile for the planned Garage object storage.

## Validate first

Before using this compose file, validate it:

```bash
docker compose -f compose/docker-compose.yml config --quiet
docker compose -f compose/docker-compose.yml --profile full config --quiet
docker compose -f compose/docker-compose.yml --profile storage config --quiet
```

## Host prerequisites (even with Docker)

The compose stack containerizes service runtime dependencies, but several developer commands are host-executed and still require host tooling.

Required on host for local run/test workflows:
- `docker` + `docker compose`
- `python3` + `uv`
- `rustc` + `cargo`
- `node` + `npm` + `corepack`

Run this before local development:

```bash
make doctor
```

Why this is still required:
- Commands like `make doctor`, `uv run ...`, `cargo test`, and `corepack pnpm ...` run in your host shell unless you explicitly invoke them inside a container.

## Docker daemon socket and rootless setups

If `docker compose` fails to reach the daemon (e.g. "Cannot connect to the
Docker daemon"), point the CLI at the daemon socket explicitly:

```bash
export DOCKER_HOST="unix:///var/run/docker.sock"
```

Export it in every shell that runs `docker`/`docker compose` (it is not
persisted automatically). Add it to your shell profile to make it permanent.

## Building images on IPv6-only / restricted-DNS hosts

On hosts where the Docker default bridge network cannot resolve public
package mirrors (`deb.debian.org`, `pypi.org`) — common on IPv6-only-DNS
machines — image builds fail at the `apt-get`/`uv sync` steps. Build with the
host network so the build containers inherit working DNS:

```bash
export DOCKER_HOST="unix:///var/run/docker.sock"
DOCKER_BUILDKIT=0 docker build --network=host \
  -f apps/core_api/Dockerfile --target runtime -t dibaso/core-api:local .
```

Notes:
- Use `DOCKER_BUILDKIT=0` (legacy builder) when `docker buildx` is not
  installed; BuildKit refuses to run without buildx.
- `apps/core_api/Dockerfile` copies `crates/` and `Cargo.toml` so the
  `dibaso-rust-bindings` (maturin/PyO3) wheel can be built during
  `uv sync`. `dibaso-common` declares `dibaso-rust-bindings` as a
  workspace dependency because `dibaso_common.observability.logging`
  imports the `dibaso_rust` native module at import time.
- Keep `uv.lock` in sync with every workspace member listed under
  `[tool.uv.workspace]` in the root `pyproject.toml`. A stale lock forces a
  network `uv sync` at container start. Regenerate with `uv lock` (run it in
  a `python:3.14-slim` container with `--network=host` if `uv` is not on the
  host).

## Profiles and modes

### Basic stack (default)

```bash
docker compose -f compose/docker-compose.yml up -d --build
```

Starts the foundation services required for core development:

| Service | Role |
|---------|------|
| `postgres` | Primary relational database |
| `keycloak` | Identity provider / auth bootstrap |
| `otel-collector` | OpenTelemetry trace/metric collector |
| `core-api-migrator` | Runs Alembic migrations before core-api starts |
| `core-api` | Main backend API |
| `agent-api` | Agent/AI workflow API |
| `mcp-server` | MCP (Model Context Protocol) server |
| `ui-shell` | Static SvelteKit UI shell, served by Caddy with the `/api/backend` proxy |

### Full stack (`--profile full`)

```bash
docker compose -f compose/docker-compose.yml --profile full up -d --build
```

Adds observability, search, UI, and background processing services:

| Service | Role |
|---------|------|
| `prometheus` | Metrics scraping and alerting |
| `grafana` | Dashboard visualization |
| `opensearch` | Full-text search (knowledge service backend) |
| `enterprise-core-gateway` | Enterprise core gateway (OpenSearch-backed adapter) |
| `job-worker` | Background task processing |
| `kosit-validator` | KoSIT validator for XRechnung (EN 16931), internal only; on in dev-fast too |
| `edge-gateway` | Edge orchestration service |
| `caddy` | TLS-terminating reverse proxy (dev-secure mode) |

### Object storage (`--profile storage`, planned)

No service stores or reads files in Garage yet, so it is opt-in and no service waits for it:

```bash
docker compose -f compose/docker-compose.yml --profile storage up -d --build
```

| Service | Role |
|---------|------|
| `garage` | S3-compatible object storage |
| `garage-bootstrap` | Runs Garage CLI bootstrap: initializes layout, imports access key, creates bucket, and grants bucket/key permissions |

Garage image policy:
- Compose pins Garage to a fixed Docker Hub tag by default: `dxflrs/garage:v2.2.0`.
- Override with `GARAGE_IMAGE=...` if you need to test another version.
- Prefer fixed tags over `latest`.

Garage bootstrap defaults (local dev only, public with the repository):
- `GARAGE_ACCESS_KEY=GK0123456789abcdef01234567`
- `GARAGE_SECRET_KEY=0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef`
- `GARAGE_BUCKET=dibaso-artifacts`

### Dev-fast mode

For a quicker startup focused on backend services:

### Local observability

With the **full** profile running:

1. **Prometheus**: http://localhost:9090 — query `dibaso_*` metrics
2. **Grafana**: http://localhost:3000 — pre-provisioned dashboards:
   - **HTTP Overview** — request rates, error rates, latency percentiles, HITL, push
   - **AI Runtime** — AI request rates, token usage, retries, fallbacks, circuit breaker state
3. **Backend metrics** endpoints (Prometheus exposition format):
   - http://localhost:8010/metrics (core-api)
   - http://localhost:8020/metrics (agent-api)
   - http://localhost:8030/metrics (mcp-server)

Grafana dashboards are sourced from `infra/grafana/dashboards/`.
Prometheus config is at `infra/prometheus/prometheus.yml`.
Alert rules are at `infra/prometheus/alerts/backend-runtime.yml`.

See [Observability + AI Runtime docs](../docs/architecture/observability_ai_runtime.md) for full details.

```bash
scripts/dev_fast_up.sh
# or directly:
docker compose -f compose/docker-compose.dev-fast.yml up -d --build
```

### Dev-secure mode (local HTTPS)

For local HTTPS development with Caddy and mkcert:

```bash
scripts/dev_secure_up.sh
# or directly:
docker compose -f compose/docker-compose.yml \
               -f compose/docker-compose.dev-secure.yml \
               up -d --build
```

See `docs/development/local_dev_modes.md` for full prerequisites and setup instructions, including mkcert installation and /etc/hosts configuration.

## Startup order

- `core-api` depends on `core-api-migrator` completing successfully (ensures DB schema is up to date).
- With `--profile storage`, `garage-bootstrap` waits for Garage health and runs Garage CLI bootstrap idempotently:
   layout initialization (`layout assign` + `layout apply` for single-node),
   key import, bucket creation, and permission grants (`bucket allow`, `key allow --create-bucket`).
   No other service waits for it.
- Other service images may expose `migrator` targets for deployment uniformity even if they are currently no-ops.
- `postgres` must be healthy before any migrator or API service starts.
- `keycloak` must be ready before services that perform token validation.

## Garage networking note

This repository runs Garage in bridge networking mode for local compose interoperability.
For multi-node/cluster deployments, Garage upstream guidance recommends host networking
to avoid peer-discovery and IPv6 issues. Keep this compose setup as local-dev oriented.

## Volumes

| Volume | Purpose |
|--------|---------|
| `postgres_data` | Persistent PostgreSQL data |
| `garage_data` | Persistent Garage object storage (`storage` profile) |
| `caddy_data` | Caddy certificate storage |
| `caddy_config` | Caddy runtime config |

## Related docs

- [infra/postgres/README.md](../infra/postgres/README.md)
- [infra/keycloak/README.md](../infra/keycloak/README.md)
- [infra/otel/README.md](../infra/otel/README.md)
- [infra/caddy/README.md](../infra/caddy/README.md)
- [scripts/README.md](../scripts/README.md)
- [docs/development/local_dev_modes.md](../docs/development/local_dev_modes.md)
