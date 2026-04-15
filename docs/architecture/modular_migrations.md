# Modular per-service migrations

`dibaso-framework` uses **service-owned migration streams**.

## Why

A single monolithic migration history becomes a bottleneck in modular systems.
Each deployable service owns the schemas it mutates and therefore owns:
- its Alembic environment
- its version table
- its deployment sequencing

## Pattern

- `apps/core_api/alembic` → `alembic_version_core`
- `apps/agent_api/alembic` → `alembic_version_agent`
- `apps/enterprise_core_gateway/alembic` → `alembic_version_knowledge`

## Runtime bridge with expand/contract

When dual schema versions are live, the application container must set the correct
`search_path` / view set expected by that container version.

## Example

The public customer-notes example starts with the framework base SQL in
`infra/postgres/initdb/04_customer_role_example.sql` (no `notes` column), then applies
`apps/core_api/alembic/versions/20260226_0001_add_notes_to_customer_profile_ext.py`.


Public example revision chain:
- `20260226_0001_add_notes_to_customer_profile_ext.py`
- `20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py`
