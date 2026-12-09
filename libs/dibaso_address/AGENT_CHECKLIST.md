# Agent Checklist — dibaso_address

**Audience:** AI agents first, humans second
**Last reviewed:** 2026-12-08

## Purpose

Guard rails for address identity from official reference data (plan 192).

## Stop conditions
- No LLM or fuzzy score decides an address identity; the resolver returns one official id or None.
- Never delete `mdm.ref_address` rows; locations reference them. Missing rows are retired.
- Never commit rows of a licensed source; samples are open data with attribution or synthetic.
  `DE` (DATAFACTORY) is licensed: its sample stays a synthetic mock, and when the real record
  description arrives only `providers/de.py` and the pinned-layout test change.
- Never store credentials of a licensed source; `Source.location` is what the load log records.

## Guardrails
- A new country is a new module in `providers/` (`SAMPLE`, `open_url()`, `licence(path)`,
  `parse(path)`) plus real sample rows and a parser unit test; the importer and resolver stay
  unchanged. Country conventions live in the provider: several accepted house-number forms per
  address (the first is the official one), the street id scheme, the encoding.
- Sample and test addresses of an open source are rows copied from the official file, never
  written from memory. Before a provider ships, load a full real file and measure id
  uniqueness: the importer stores each id once, but a source that repeats ids with different
  content needs a provider rule.
- `street_key` changes need the real-data check: run every provider over its full file and
  compare ambiguity after locality narrowing before and after. Add a type word only when an
  abbreviation or a translation needs it; two words that name different streets in one place
  (Chemin / Sentier) stay apart.
- Providers decode with `errors="replace"`: one broken byte in an official file (BAN has one in
  26 M rows) must not abort a load.
- Reference tables are global (no `tenant_id`, no RLS) and framework-owned
  (`dibaso_composition.framework_objects`); schema changes go into Alembic and
  `infra/postgres/initdb/03_master_data_example.sql` together.
- Parsing runs in worker-thread batches inside `importer.load`; keep national loads off the
  event loop. The load ends with `ANALYZE`: on stale statistics the resolver query picked a plan
  that ran for 16 minutes instead of 1 ms.

## See also

- `libs/dibaso_address/README.md`
- `_devel/archive/192_address_identity.yaml`
