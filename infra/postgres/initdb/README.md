# infra/postgres/initdb

**Audience:** operators, developers, and AI agents  
**Last reviewed:** 2026-12-09

## Purpose
Bootstrap SQL files for local development and framework-owned base schema setup.

## Key files
- `00_extensions.sql`
- `01_base.sql`
- `02_demo_schema.sql`
- `05_einvoice.sql` (append-only e-invoice archive, same as Alembic `0022`)
- `90_demo_seed.sql`

## Usage notes
These files establish the local dev baseline. They are not a replacement for service-owned Alembic migrations. Keep them idempotent and limited to framework bootstrap and demo/example setup.

## Database roles
| Role | Used by | RLS |
|---|---|---|
| `dibaso` (`POSTGRES_USER`) | Postgres, Keycloak, `core-api-migrator` (Alembic, demo seed) | bypassed (owner) |
| `dibaso_app` | `core-api`, `agent-api`, `mcp-server` | enforced |
| `dibaso_worker` | `job-worker` (scans all tenants) | bypassed (`BYPASSRLS`) |

`01_base.sql` creates the two login roles with dev passwords; `99_grants.sql` and Alembic `0018` grant them; `audit.event_log` stays insert-only for both (`99_grants.sql`, Alembic `0025`).
A volume initialised before `dibaso_worker` existed needs it once:
`CREATE ROLE dibaso_worker NOSUPERUSER BYPASSRLS LOGIN PASSWORD '<password>';`.
Alembic `0018` grants it only if the role exists when `0018` runs. If the migrator already applied `0018`, re-run the idempotent grants:
`docker compose -f compose/docker-compose.yml exec -T postgres psql -U dibaso -d dibaso -f /docker-entrypoint-initdb.d/99_grants.sql`.
Production sets both passwords through `DATABASE_APP_PASSWORD` / `DATABASE_WORKER_PASSWORD`.

## Safety rules
- treat this directory as deployment infrastructure, not application business logic
- never commit generated secrets, private keys, or environment-specific confidential material
- if you change ports, routes, or service names, update compose docs and validation steps

## Related docs
- `infra/postgres/README.md`
- `apps/core_api/alembic/README.md`
- `docs/architecture/modular_migrations.md`
