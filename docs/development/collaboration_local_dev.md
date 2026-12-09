# Collaboration Foundation — Local Development Guide

**Audience:** humans and AI agents  
**Last reviewed:** 2026-03-26

## Environment modes

| Mode | SSE | Web Push | Notes |
|------|-----|----------|-------|
| `dev_fast` | ✅ | ❌ | No TLS, push requires secure context |
| `dev_secure` | ✅ | ✅ | TLS via Caddy, VAPID keys needed |

## Database setup

### 1. Ensure the `collab` schema exists

The `infra/postgres/initdb/01_base.sql` creates the schema automatically on fresh DB init. For existing databases:

```sql
CREATE SCHEMA IF NOT EXISTS collab;
```

### 2. Run Alembic migration

```bash
cd apps/core_api
alembic -c alembic.ini upgrade head
```

This runs migration `0003_collaboration_schema` which creates all 10 tables with RLS policies.

### 3. Verify migration

```bash
alembic -c alembic.ini current
# Should show: 0003 (head)
```

## Running collaboration tests

### Unit tests (no database required)

```bash
.venv/bin/python -m pytest tests/unit -k collab -v
```

Tests cover: selectors, contracts, events, authorization (64 tests).

### Security integration tests

```bash
.venv/bin/python -m pytest tests/integration/test_collab_security.py -v
```

Tests cover: visibility inheritance, principal boundary, mention visibility (7 tests).

### Full test suite

```bash
.venv/bin/python -m pytest tests/unit -k collab tests/integration -k collab -v
```

## SSE testing

1. Start core_api: `uvicorn core_api.main:app --port 8010`
2. Get a token: `TOKEN=$(scripts/get_demo_token.sh)`
3. Connect to stream: `curl -N http://localhost:8010/v1/collab/stream -H "Authorization: Bearer $TOKEN"`
4. In another terminal, create a comment and watch it arrive on the stream.

## Push notification testing (dev_secure only)

1. Generate VAPID keys: `python scripts/generate_vapid_keys.py`
2. Copy keys to `secrets/` or environment variables
3. Start in dev_secure: `scripts/dev_secure_up.sh`
4. Open `https://app.dibaso.test`, enable push in the UI
5. Create a comment via curl and verify the push arrives

## Configuration settings

| Setting | Default | Description |
|---------|---------|-------------|
| `DIBASO_COLLAB_POLL_SECONDS` | `5` | Job worker poll interval for collaboration events |
| `DIBASO_COLLAB_ATTEMPT_RETENTION_DAYS` | `30` | Age after which the hourly job worker cleanup deletes push delivery attempts |
| `DIBASO_HEARTBEAT_SECONDS` | `15` | Heartbeat loop interval |

## Related docs

- `docs/architecture/collaboration_foundation.md` — architecture
- `docs/examples/collaboration_foundation_demo.md` — demo walkthrough
- `docs/development/realtime_delivery.md` — SSE/Push conventions
