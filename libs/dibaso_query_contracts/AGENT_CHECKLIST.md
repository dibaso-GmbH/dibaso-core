# Agent Checklist — dibaso_query_contracts

**Audience:** AI agents first, humans second
**Last reviewed:** 2026-03-25

## Purpose

Guard rails for the query contracts package — pure Pydantic models and enums, no runtime logic.

## Stop conditions
- Do NOT add runtime logic (DB access, HTTP calls) to this library — it is pure models + enums.
- Do NOT import from `dibaso_common`, `dibaso_composition`, or any other library — this is the leaf dependency.
- All enum values must use `StrEnum` for JSON serialisation compatibility.
- Every model field with a default must use a Pydantic-safe default (no mutable defaults without `Field(default_factory=...)`).

## Guardrails
- Adding a new enum member is additive and safe.
- Removing an enum member is a breaking change — requires migration audit.
- Adding a new field to `QueryContract` requires a matching column in `platform.query_catalog`.

## See also

- `libs/dibaso_query_contracts/README.md` — full library documentation
- `libs/dibaso_query_catalog/README.md` — catalog compiler and runtime loader
