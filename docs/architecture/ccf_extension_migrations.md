# CCF Extension Migrations

## Separation model

| Concern | Mechanism | Tracks state in |
|---------|-----------|-----------------|
| Core schema (framework tables) | Alembic migrations | `alembic_version` |
| Extension schema (extension-added tables/columns) | CCF SQL artifacts | `platform.extension_migration_state` |

### Why separate?

Core schema and extension schema have different lifecycle, ownership, and approval models:
- **Core**: Changed by the framework team. Reviewed via PR. Applied via `alembic upgrade`.
- **Extension**: Changed by extension authors. Shipped as SQL artifacts in extension packages. Applied via CCF migrator during `activate_bundle`.

Mixing them in a single Alembic chain creates coupling that blocks independent extension development.

## Migration state ledger

`platform.extension_migration_state` records every SQL migration applied per extension:

| Column | Purpose |
|--------|---------|
| `extension_id` | Extension package identifier |
| `extension_version` | Version that shipped this migration |
| `migration_id` | Unique migration ID within the extension |
| `checksum` | SHA-256 of the migration SQL |
| `applied_at` | Timestamp |
| `applied_by_plan_id` | Activation plan that triggered it |
| `status` | APPLIED or ROLLED_BACK |

### Idempotency

Before executing a migration, the CCF migrator checks:
1. If `(extension_id, version, migration_id)` exists with matching checksum → **skip**.
2. If it exists with different checksum → **fail** (drift detection).
3. If it does not exist → **execute and record**.

## Forbidden patterns

- Extension SQL artifacts must NOT reference core tables outside their declared scope.
- Extension SQL must NOT use Alembic directives (`op.add_column`, etc.).
- Core Alembic migrations must NOT reference extension-owned tables (e.g. `mdm.customer_profile_ext`).

## In-progress repo assumption (D7)

Since the repository is in active development, tables can be dropped and recreated. No backfill migrations are needed for the separation — the 3 extension migrations are simply removed from Alembic, and their SQL artifacts (already present in extension packages) become the sole mechanism.
