# infra/postgres/initdb

**Audience:** operators, developers, and AI agents  
**Last reviewed:** 2026-05-28

## Purpose
Bootstrap SQL files for local development and framework-owned base schema setup.

## Key files
- `00_extensions.sql`
- `01_base.sql`
- `02_demo_core_schema.sql`
- `90_demo_seed.sql`

## Usage notes
These files establish the local dev baseline. They are not a replacement for service-owned Alembic migrations. Keep them idempotent and limited to framework bootstrap and demo/example setup.

## Database roles
| Role | Used by | RLS |
|---|---|---|
| `dibaso` (`POSTGRES_USER`) | Postgres, Keycloak, `core-api-migrator` (Alembic, demo seed) | bypassed (owner) |
| `dibaso_app` | `core-api`, `agent-api`, `mcp-server` | enforced |
| `dibaso_worker` | `job-worker` (scans all tenants) | bypassed (`BYPASSRLS`) |

`01_base.sql` creates the two login roles with dev passwords; `99_grants.sql` and Alembic `0018` grant them.
A volume initialised before `dibaso_worker` existed needs it once, then a migrator run:
`CREATE ROLE dibaso_worker NOSUPERUSER BYPASSRLS LOGIN PASSWORD '<password>';`.
Production sets both passwords through `DATABASE_APP_PASSWORD` / `DATABASE_WORKER_PASSWORD`.

## Safety rules
- treat this directory as deployment infrastructure, not application business logic
- never commit generated secrets, private keys, or environment-specific confidential material
- if you change ports, routes, or service names, update compose docs and validation steps

## Related docs
- `infra/postgres/README.md`
- `apps/core_api/alembic/README.md`
- `docs/architecture/modular_migrations.md`
