# Example: Master Data & Address Management

This example shows how to model **universal party master data** on top of the public dibaso-core framework.

## What it demonstrates

- **Universal Party Model**: one `party` can later carry multiple roles.
- **Deduplicated locations**: addresses normalize to a deterministic `address_hash`.
- **Chat-first collision handling**: the API returns one of four outcomes that a chat/agent UI can convert into a human-friendly review flow.
- **FastAPI endpoint coverage**: the public example is exercised through the actual ASGI app, not just the domain function.
- **Mock HITL branch**: the `agent_api` exposes a lightweight review/resolve flow for `POSSIBLE_DUPLICATE_REVIEW_REQUIRED`.
- **Multi-tenant safety**: all example tables are protected by PostgreSQL RLS.
- **Process-oriented testing**: the integration tests create an isolated database per test and verify the business outcomes end to end.

## Example outcomes

- `CREATED_NEW_PARTY_NEW_LOCATION`
- `CREATED_NEW_PARTY_LINKED_EXISTING_LOCATION`
- `POSSIBLE_DUPLICATE_REVIEW_REQUIRED`
- `EXISTING_MATCH_FOUND`

## HTTP endpoint

`POST /v1/examples/master-data/contacts`

Example body:

```json
{
  "first_name": "Rainer",
  "last_name": "Meyer",
  "street_line": "Rhonestrasse 14",
  "postal_code": "1204",
  "city": "Genf",
  "country_code": "CH"
}
```

## Chat/HITL mock flow

`POST /v1/examples/master-data/chat`

Example message:

```json
{
  "message": "Create new contact Jean-Luc Meyer, Rue de Lausanne 15, 1201 Geneve, CH"
}
```

If a similar party already exists at another normalized address, the service returns:

- `status = "awaiting_user_confirmation"`
- a `response_id`
- `confirmation_required.options = ["create_new_at_new_location", "cancel"]`

The follow-up is:

`POST /v1/examples/master-data/chat/resolve`

```json
{
  "response_id": "...",
  "decision": "create_new_at_new_location"
}
```

## Rust-backed normalization hook

The example explicitly exposes where a production-grade Rust implementation plugs in:

- Python fallback: `dibaso_examples.rust_hooks.PythonFallbackNormalizer`
- Optional Rust binding: `dibaso_rust.normalize_contact(...)`

The normalization pipeline currently implements:

- **Cologne Phonetic (Kölner Phonetik)** — inline implementation in both Rust (`cologne_phonetic()`) and Python (`dibaso_party.text.cologne_phonetic()`). Stored as `surname_cologne` with a btree index.
- **Daitch-Mokotoff Soundex** — computed by a PostgreSQL trigger on `INSERT`/`UPDATE` of `surname_norm`. Stored as `surname_dm TEXT[]` with a GIN index.
- **Double Metaphone** — computed by the same PostgreSQL trigger via `dmetaphone()` / `dmetaphone_alt()`.
- **GeoNames Place Alias Resolver** — resolves place exonyms (Genf↔Genève, Hermannstadt↔Sibiu) via the `PlaceAliasResolver` trait backed by `semantic_place_alias` data.
- **Title stripping** — every leading title ("Prof. Dr. med.", "Dipl.-Ing.", "Herr", "Frau", etc.) is stripped and stored separately.
- **Surname** — all words of the last name: "Müller-Lüdenscheid" → `MULLER LUDENSCHEID`, "von der Leyen" → `VON DER LEYEN`. After a rule change, `scripts/backfill_phonetic_columns.py` recomputes the stored name keys.
- **Hyphen normalization and initial detection** — "Jean-Luc" → tokens `JEAN`, `LUC`; single-char tokens flagged as initials.
- **Five-tier match scoring** — (1) exact normalized match, (2) phonetic shortlist (Cologne/DM), (3) fuzzy similarity (pg_trgm), (4) contextual enrichment (address), (5) threshold routing with extension-scoped thresholds.

**Deferred:** libpostal address text normalization is deferred. Evaluation of the `rust-postal` crate determined incompatibility with the current Rust toolchain. Street normalization uses the aliases.toml fallback.

## Why this is a framework example and not product logic

The full dibaso product would use:
- libpostal-backed address normalization (when toolchain-compatible),
- full role and relationship workflows,
- evidence bundles and heartbeat verification agents.

The public framework example keeps the logic deterministic, small, and easy to understand while demonstrating the five-tier match scoring architecture, HITL routing, and extension-scoped threshold configuration.
