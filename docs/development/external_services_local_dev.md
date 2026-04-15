# External Services — Local Development Guide

**Audience:** developers
**Last reviewed:** 2026-03-25

## Running with Mocks

The Enterprise Core mock service provides a contract-compliant local substitute
for the external ORPRA.AI Enterprise Core service.

### Quick start (dev-fast mode)

```bash
# Start everything including the mock
docker compose -f compose/docker-compose.yml \
  -f compose/docker-compose.dev-fast.yml \
  --profile with-mocks up -d

# Verify mock is running
curl http://localhost:8055/health
# → {"status":"ok","service":"enterprise-core-mock","version":"0.1.0"}
```

### Without Docker (local Python)

```bash
# Install the mock
uv sync --all-packages

# Run the mock directly
uv run python -m enterprise_core_mock.main
# → Uvicorn running on http://0.0.0.0:8055

# In another terminal, set the URL for your app
export DIBASO_ENTERPRISE_CORE_BASE_URL=http://localhost:8055
uv run python -m core_api.main
```

## Environment Variables

Set these in `.env` or your shell:

```bash
# Enable Enterprise Core integration
DIBASO_ENTERPRISE_CORE_ENABLED=true

# Point to mock
DIBASO_ENTERPRISE_CORE_BASE_URL=http://enterprise-core-mock:8055

# Or point to real service
# DIBASO_ENTERPRISE_CORE_BASE_URL=https://enterprise-core.example.com

# Auth mode: none (for mock/dev), bearer (for production)
DIBASO_ENTERPRISE_CORE_AUTH_MODE=none
```

## Switching Between Mock and Real

Change `DIBASO_ENTERPRISE_CORE_BASE_URL`:

| Target | URL |
|--------|-----|
| Local mock (in Docker) | `http://enterprise-core-mock:8055` |
| Local mock (bare metal) | `http://localhost:8055` |
| Gateway (in Docker) | `http://enterprise-core-gateway:8040` |
| Real service | `https://enterprise-core.example.com` |

No code changes needed — only the URL.

## Error Simulation

The mock supports error mode headers for testing degradation:

```bash
# Simulate service unavailable
curl -H "X-Mock-Error-Mode: unavailable" http://localhost:8055/v1/capabilities
# → 503

# Simulate capability denied
curl -H "X-Mock-Error-Mode: capability_denied" http://localhost:8055/v1/capabilities
# → 403

# Simulate timeout (30s delay)
curl -H "X-Mock-Error-Mode: timeout" http://localhost:8055/v1/capabilities
```

## Troubleshooting

**Port 8055 already in use:**
Check for existing processes: `lsof -i :8055`

**Mock not found in Docker Compose:**
Make sure you're using the `with-mocks` profile: `--profile with-mocks`

**Apps can't reach mock:**
Verify the URL uses the Docker service name (`enterprise-core-mock`) when both
are in Docker, or `localhost` when running bare-metal.
