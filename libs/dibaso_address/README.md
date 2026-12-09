# dibaso_address

**Audience:** humans and AI agents
**Last reviewed:** 2026-12-09

Address identity from official reference data. A postal address resolves to `"<CC>:<official id>"`
(e.g. `CH:101456133`, the federal building address id EGAID), so "Rhonestrasse 14, 1204 Genf" and
"Rue du Rhône 14, 1204 Genève" are one location. Plan: `_devel/archive/192_address_identity.yaml`.

## Purpose

Resolves postal addresses to official reference ids: country providers, sources, import and a
deterministic resolver.

- **Street key** (`street.py`): `split_street_line` and the language-neutral `street_key`
  (type classes per language, articles dropped, German compound split, place-adjective folding).
  The key only selects among official names of one postcode; it is never an identity by itself.
- **Providers** (`providers/`): one module per country, parsing its official source into
  `RefAddress` rows (`model.py`): `AT` (BEV Adressregister), `CH` (swisstopo), `CZ` (ČÚZK
  RÚIAN), `DE` (Deutsche Post Direkt DATAFACTORY BUILDINGS, licensed only, assumed layout until
  the record description arrives), `FR` (Base Adresse Nationale). Each address carries its official house-number form
  first, then the other accepted spellings (`3/4` and `4` in CZ, `10B` and `10BIS` in FR).
  `files.py` reads a source as zip, directory, gzip or plain file.
- **Sources** (`sources.py`): `sample` (shipped file), `open` (public download) or `licensed`
  (local path or https URL with the customer's credentials, never recorded).
- **Importer** (`importer.py`): one transaction per country load into the global
  `mdm.ref_address_load`, `mdm.ref_address`, `mdm.ref_street_name`, `mdm.ref_address_number`;
  an address listed several times (BAN lists one row per position) is stored once, addresses
  missing from a load are retired, never deleted, and the tables are analysed at the end.
- **Resolver** (`resolver.py`): `resolve(conn, country, postcode, locality, street_line)`; one
  official address or None. No LLM on this path. A street also matches through a steward-approved
  `mdm.street_alias` (tenant RLS, migration 0021) of the connection's tenant (`app.tenant_id`):
  the alias maps the input's `street_key` to an official `ref_street_id`.
- **Backfill** (in `dibaso_examples.master_data`, run by `job_worker` after each load cycle):
  locations without a live ref are resolved again once per newer load of their country; a ref held
  by another location, or a retired ref, becomes a steward review (`address-ref-review`).
- **Street-alias proposals** (opt-in, same backfill): for a location still unresolved after the
  latest load, an `ai_step` proposes one official street of its postcode (`street-alias-review`);
  only a listed candidate reaches the steward, and an approved alias is used by the next backfill.

## Configuration

- `DIBASO_REFERENCE_ADDRESS_SOURCES` — countries to load, e.g. `CH=open,AT=open,CZ=open,FR=open`
  or `CH=sample`. A path or https URL instead of `open` loads that file, e.g. one BAN
  département file (`adresses-75.csv.gz`) instead of the national one. `DE` has no open source:
  `DE=open` raises `REFERENCE_ADDRESS_NO_OPEN_SOURCE`; use `DE=<path or URL of the licensed file>`.
  Unset means no reference data; every address keeps its `address_hash` identity.
- `DIBASO_REFERENCE_ADDRESS_INTERVAL_S` — load interval in `job_worker` (default 86400).
- `DIBASO_ADDRESS_ALIAS_PROPOSALS_PER_CYCLE` — new AI street-alias reviews per tenant and backfill
  cycle (default 0 = off). The address, postcode, locality and the postcode's official street
  names go to the LLM configured for `AIRuntimeService` (on-prem or EU by default).

Full `open` loads measured on 2026-12-08:

| Country | Addresses | Load |
|---|---|---|
| AT | 2.53 M | 163 s |
| CH | 3.31 M | about 3 min, 1.2 GB in Postgres |
| CZ | 3.02 M | 225 s |
| FR | 26.1 M rows (national file) | parse alone 7 min; estimated about 30 min and 10 GB |

## Data and attribution

Samples hold real rows in the original layout of each source:

- `samples/ch.csv` — swisstopo "Amtliches Verzeichnis der Gebäudeadressen". © swisstopo, free
  geodata terms of use (redistribution with attribution).
- `samples/at/` — BEV Adressregister, relational tables. © Österreichisches Adressregister,
  CC BY 4.0; the record date is read from `Aktualitaetsstand.txt` into the load's licence.
- `samples/cz/` — ČÚZK RÚIAN address points (CSV, cp1250). © ČÚZK, CC BY 4.0.
- `samples/fr.csv` — Base Adresse Nationale. Licence Ouverte / Open Licence 2.0.
- `samples/de.txt` — synthetic mock in the assumed DATAFACTORY BUILDINGS layout: invented ids;
  the combinations of postcode, place and street are illustrative, not Deutsche Post data.

No row of a licensed source is ever committed.

## Dependencies

- `dibaso-common` — `AppError`, settings
- `asyncpg`, `httpx`

## Related docs

- `libs/dibaso_address/AGENT_CHECKLIST.md`
- `libs/dibaso_examples/README.md` — master data uses `resolve` through `master_data.locate` and the backfill
- `apps/job_worker/README.md` — scheduled loads
