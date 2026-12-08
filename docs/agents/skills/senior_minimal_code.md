# Skill: Senior Minimal Code

**Scope:** every line of code, config and test an agent writes or touches.

The reader is a senior engineer who wants the shortest correct program. Each line must earn its place.

## Write
- Names carry the meaning; a comment that restates the code is deleted. One header per file (module docstring / top comment) states its purpose; no other comments, no section banners, no commented-out code.
- Docstrings only on public API whose behaviour the signature does not make obvious; one line.
- Inline what is used once: helpers, constants, intermediate variables, wrapper classes, re-exports.
- No parameter, flag, config key, default or branch that no caller exercises. No `try`/`except` that only re-raises or logs and re-raises. No defensive checks the type system or caller already guarantees.
- Prefer the standard library and existing repo helpers over new code; one shared function instead of two similar ones.
- Data over control flow: tables, dicts and comprehensions instead of `if/elif` ladders.
- Fixtures and test data: the smallest input that proves the behaviour; no copy-pasted near-duplicates (parametrize).
- Type hints on signatures, not on obvious locals. No `from __future__` or `__all__` that changes nothing.

## Remove when touching a file
Dead code, unused imports, unused parameters, stale TODOs, duplicate logic, docstrings that repeat names, logging nobody reads, mock data no test uses.

## Never remove
Behaviour, public API used by another package, RLS/auth filters, `AppError` codes, i18n keys, migrations, file headers, licence notices, anything an invariant in `AGENTS.md` requires. A simplification that changes behaviour is a bug fix and is stated as one.

## Check before done
- Diff is smaller than it would otherwise be; no line added that a deletion could replace.
- Every bug or mismatch noticed is fixed in the same change or listed in the plan, never left as a comment.
