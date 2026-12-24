# Agent Checklist — dibaso_party

**Audience:** AI agents first, humans second
**Last reviewed:** 2026-12-09

## Purpose

Guard rails for party matching (plan 200).

## Stop conditions
- Never import `dibaso_examples` or a database driver here; database functions take the caller's
  connection, which carries its tenant scope.
- Never change `cologne_phonetic` without the Rust binding and `tests/unit/test_rust_bindings_parity.py`.
- A score routes to a match only by a deterministic rule; a model may rank candidates for a review,
  never decide a match.

## Guardrails
- New thresholds come from test cases with real-looking names, not from intuition.
- An organization match without the same VAT ID needs the same name key and the same place; a
  fuzzy name alone is at most a review (a wrong supplier means a payment to the wrong party).
- `address_hash` must stay equal to the Rust normalizer's hash (`tests/unit/test_rust_bindings_parity.py`).

## See also

- `libs/dibaso_party/README.md`
- `_devel/archive/200_party_matching_and_self_approval.yaml`
