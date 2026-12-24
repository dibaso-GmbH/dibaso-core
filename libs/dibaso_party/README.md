# dibaso_party

**Audience:** humans and AI agents
**Last reviewed:** 2026-12-09

Party matching shared by the master-data examples and e-invoices (plan
`_devel/archive/200_party_matching_and_self_approval.yaml`, first part of plan 195 B1). Scoring is pure;
`organizations.py` takes a database connection from the caller.

## Purpose

- **Text keys** (`text.py`): `strip_accents`, `canonical_token` (upper-case ASCII tokens) and
  `cologne_phonetic` (Kölner Phonetik; the Rust binding `dibaso_rust.encode_cologne` must agree).
- **Person scoring** (`scoring.py`): `score_name` (surname exact, Cologne code or Jaro-Winkler,
  times the given-name factor), `score_address`, and `route_match`, which weights both and routes
  to `AUTO_MERGE`, `HITL_REVIEW` or `NO_MERGE` by the thresholds of `MatchConfig`.
- **Organization keys** (`text.py`): `organization_key` drops legal forms (GmbH, AG, KG, e.K.,
  Sàrl, S.p.A., ...), joiners and punctuation and folds ß, ä/ae, ö/oe, ü/ue, so spellings of one
  company share a key (stored as `mdm.organization.legal_name_key`); `vat_key`; `address_hash`,
  the contact normalizer's location hash.
- **Organization scoring** (`scoring.py`): `score_organization`: the same VAT ID is a `MATCH`, two
  different VAT IDs are `NONE`; otherwise only the same name key at the same place (same
  `address_ref`, or same postcode and city) is a `MATCH`, and a weighted name and address score of
  at least 0.75 is a `REVIEW`. A near-identical name never matches on its own.
- **Organizations in mdm** (`organizations.py`): `find_organizations` prefilters by trigram on the
  name key (index from Alembic `0023`), VAT ID or `address_ref`, and returns MATCH and REVIEW
  candidates best first, one per party; `create_organization` writes party, organization, role and
  the location of its address (reusing a stored location of the same address).

## Tests

`tests/unit/test_match_scoring.py`, `tests/unit/test_organization_matching.py`,
`tests/unit/test_normalization_parity.py`, `tests/unit/test_rust_bindings_parity.py`;
`tests/integration/test_organization_candidates.py` against Postgres.
