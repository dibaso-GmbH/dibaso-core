# dibaso_party

**Audience:** humans and AI agents
**Last reviewed:** 2026-12-09

Party matching shared by the master-data examples and e-invoices (plan
`_devel/200_party_matching_and_self_approval.yaml`, first part of plan 195 B1). Pure functions,
no database.

## Purpose

- **Text keys** (`text.py`): `strip_accents`, `canonical_token` (upper-case ASCII tokens) and
  `cologne_phonetic` (Kölner Phonetik; the Rust binding `dibaso_rust.encode_cologne` must agree).
- **Person scoring** (`scoring.py`): `score_name` (surname exact, Cologne code or Jaro-Winkler,
  times the given-name factor), `score_address`, and `route_match`, which weights both and routes
  to `AUTO_MERGE`, `HITL_REVIEW` or `NO_MERGE` by the thresholds of `MatchConfig`.
- Organization scoring for supplier matching follows in plan 200 P2.

## Tests

`tests/unit/test_match_scoring.py`, `tests/unit/test_normalization_parity.py` and
`tests/unit/test_rust_bindings_parity.py`.
