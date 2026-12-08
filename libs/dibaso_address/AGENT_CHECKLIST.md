# Agent Checklist — dibaso_address

**Audience:** AI agents first, humans second
**Last reviewed:** 2026-12-08

## Purpose

Guard rails for address identity from official reference data (plan 192).

## Stop conditions
- No LLM or fuzzy score decides an address identity; the resolver returns one official id or None.
- Never delete `mdm.ref_address` rows; locations reference them. Missing rows are retired.
- Never commit rows of a licensed source; samples are open data with attribution or synthetic.
- Never store credentials of a licensed source; `Source.location` is what the load log records.

## Guardrails
- A new country is a new module in `providers/` (`OPEN_URL`, `LICENCE`, `parse`) plus a sample
  file and a parser unit test against it; the importer and resolver stay unchanged.
- `street_key` changes need the real-data check: run a provider over its full file and compare
  postcode + house number + key collisions before and after.
- Reference tables are global (no `tenant_id`, no RLS) and framework-owned
  (`dibaso_composition.framework_objects`); schema changes go into Alembic and
  `infra/postgres/initdb/03_master_data_example.sql` together.
- Parsing runs in worker-thread batches inside `importer.load`; keep national loads off the
  event loop.

## See also

- `libs/dibaso_address/README.md`
- `_devel/192_address_identity.yaml`
