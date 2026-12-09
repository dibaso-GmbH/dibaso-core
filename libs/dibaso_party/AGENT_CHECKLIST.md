# Agent Checklist — dibaso_party

**Audience:** AI agents first, humans second
**Last reviewed:** 2026-12-09

## Purpose

Guard rails for party matching (plan 200).

## Stop conditions
- Never import `dibaso_examples` or a database driver here; callers fetch candidates and pass them in.
- Never change `cologne_phonetic` without the Rust binding and `tests/unit/test_rust_bindings_parity.py`.
- A score routes to a match only by a deterministic rule; a model may rank candidates for a review,
  never decide a match.

## Guardrails
- New thresholds come from test cases with real-looking names, not from intuition.

## See also

- `libs/dibaso_party/README.md`
- `_devel/200_party_matching_and_self_approval.yaml`
