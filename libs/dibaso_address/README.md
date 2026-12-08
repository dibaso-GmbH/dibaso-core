# dibaso_address

**Audience:** humans and AI agents
**Last reviewed:** 2026-12-08

Address identity from official reference data. A postal address resolves to `"<CC>:<official id>"`
(e.g. `CH:101456133`, the federal building address id EGAID), so "Rhonestrasse 14, 1204 Genf" and
"Rue du Rhône 14, 1204 Genève" are one location. Plan: `_devel/192_address_identity.yaml`.

## Purpose

Resolves postal addresses to official reference ids: country providers, sources, import and a
deterministic resolver.

- **Street key** (`street.py`): `split_street_line` and the language-neutral `street_key`
  (type classes per language, articles dropped, German compound split, place-adjective folding).
  The key only selects among official names of one postcode; it is never an identity by itself.
- **Providers** (`providers/`): one module per country, parsing its official source into
  `RefAddress` rows (`model.py`). P2 ships `CH` (swisstopo).
- **Sources** (`sources.py`): `sample` (shipped file), `open` (public download) or `licensed`
  (local path or https URL with the customer's credentials, never recorded).
- **Importer** (`importer.py`): one transaction per country load into the global
  `mdm.ref_address_load`, `mdm.ref_address`, `mdm.ref_street_name`; addresses missing from a load
  are retired, never deleted.
- **Resolver** (`resolver.py`): `resolve(conn, country, postcode, locality, street_line)`; one
  official address or None. No LLM on this path.

## Configuration

- `DIBASO_REFERENCE_ADDRESS_SOURCES` — countries to load, e.g. `CH=open` or `CH=sample`.
  Unset means no reference data; every address keeps its `address_hash` identity.
- `DIBASO_REFERENCE_ADDRESS_INTERVAL_S` — load interval in `job_worker` (default 86400).

A full `CH=open` load is 3.31 M addresses, about 3 minutes and 1.2 GB in Postgres.

## Data and attribution

`samples/ch.csv` holds 13 real rows of the swisstopo "Amtliches Verzeichnis der Gebäudeadressen",
in its original layout. Source: © swisstopo, free geodata terms of use (redistribution with
attribution). No row of a licensed source is ever committed.

## Dependencies

- `dibaso-common` — `AppError`, settings
- `asyncpg`, `httpx`

## Related docs

- `libs/dibaso_address/AGENT_CHECKLIST.md`
- `libs/dibaso_examples/README.md` — master data uses `resolve` through `master_data.locate`
- `apps/job_worker/README.md` — scheduled loads
