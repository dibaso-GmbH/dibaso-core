# Agent Checklist — dibaso_query_introspection

**Audience:** AI agents first, humans second
**Last reviewed:** 2026-03-25

## Purpose

Guard rails for the query introspection library — SQLAlchemy and extension metadata scanning.

## Stop conditions
- Every column scanned MUST have all 8 required Column.info keys — fail-fast if any are missing.
- Extension-owned fields must have `field_owner_kind = "extension"` — never classify them as `"core"`.
- Do NOT write to the database from scan modules — only `compile_catalog` writes.

## Guardrails
- FK detection uses SQLAlchemy's `ForeignKey` objects — do not parse SQL text for relationships.
- Deduplication key is `(table_fqn, column_name)` — if the same column appears from multiple sources, raise a conflict error.
- The `--audit` CLI mode must produce a human-readable report, not modify any database state.

## See also

- `libs/dibaso_query_introspection/README.md` — full library documentation
- `libs/dibaso_query_contracts/README.md` — Pydantic models and enums
