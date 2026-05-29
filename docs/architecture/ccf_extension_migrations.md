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

## Extension package capsule model

An extension owns its runtime surface the same way an operating-system
package owns its installed files: the package metadata and payload travel
together, activation records what was installed, and another package may
depend on or conflict with that owned surface.

Recommended package layout:

```text
extension.manifest.json
migrations/
	0001_add_fields.sql
i18n/
	ui/en.json
	ui/de.json
	errors/en.json
	errors/de.json
metadata/*.json
ui/*.json
mcp/*.json
tests/*.json
security/security_posture.md
```

The manifest should declare all package-owned artifacts, including
migrations and translations. A future structured migration entry should
replace the current loose `sql_migration` / `migrations` conventions:

```json
{
	"artifacts": {
		"migrations": [
			{
				"id": "0001_add_notes",
				"path": "migrations/0001_add_notes.sql",
				"kind": "sql",
				"phase": "expand",
				"classification": "ADDITIVE_SAFE",
				"transactional": true,
				"requires": [],
				"owns": ["mdm.customer_profile_ext.notes"],
				"checksum": "sha256:..."
			}
		]
	}
}
```

Linux package-manager ideas that translate well to CCF:

- `depends` / version ranges for required extension packages.
- `provides` for virtual capabilities that another package can depend on.
- `conflicts`, `replaces`, and `breaks` for safe package evolution.
- A local ownership ledger for migration IDs, DB objects, label keys,
	error codes, UI controls, MCP patches, checksums, and active snapshot.

One important difference: CCF should avoid arbitrary maintainer scripts in
production. Extension authors may use Alembic-style tooling at build time,
but the runtime artifact applied by CCF should be reviewed SQL plus metadata,
checksums, tests, and explicit ownership.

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
