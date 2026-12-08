# dibaso_ui_runtime — AGENT CHECKLIST

- **Audience:** AI coding agents first, humans second.
- **Last reviewed:** 2026-12-08

## Purpose

`libs/dibaso_ui_runtime` is the **only** home for the framework-level
generic entity UI runtime. It owns:

- `EntityRegistry` and registration interfaces (`SchemaProvider`,
  `EntityReader`, `EntityWriter`, `EntityPolicy`, `RenameCapability`).
- FastAPI router factory mounted under `/v1/ui`.
- Per-user view preferences service (sparse-override model;
  effective = defaults + override; reset via DELETE).
- `DefaultCardViewBuilder` for entities whose plugin returns no
  explicit card view.
- Math-CAPTCHA service for rename flows (in-process; DEV-ONLY; logs
  WARN under multi-worker prod env).
- Identifier alias service (`ui.entity_identifier_alias`) so renamed
  PKs / business keys remain resolvable without mutating
  append-only history.
- `_etag = SHA-256(canonical_json(record))` utility.

## Before making changes

1. Read [_devel/archive/010_execution_plan.yaml](../../_devel/archive/010_execution_plan.yaml).
   It is the execution baseline.
2. Read the relevant entries of [LESSONS_LEARNED.md](../../LESSONS_LEARNED.md)
   — especially the 2026-05-18 entry that motivates this library.
3. Confirm you are NOT moving generic runtime code into
   `libs/dibaso_examples`. That package hosts example domain plugins
   only.

## Cross-cutting rules

- AppError only — never `raise HTTPException`. Every error code lives
  in both `en.json` and `de.json`.
- RLS binding via `rls_connection(pool, ctx)` on every DB access.
- No `eval()` / `exec()` — CEL only via `cel-python`, server-side.
- Notifications only via `dibaso_collaboration.create_notification_event`.
- Audit only via `dibaso_common.observability.audit.write_audit_event`.
- Renames must never mutate `audit.event_log` or
  `collab.notification_event` row content. Use the alias table.
- Preferences reset: DELETE endpoint only. Empty payload is **not** a
  reset sentinel.
- Authorization: per-operation `EntityPolicy.authorize_*` methods.
  Never a single `required_role` string.

## After making changes

- Run `.venv/bin/python -m pytest tests/unit/test_ui_runtime*.py tests/contracts/test_ui_runtime_router.py -q`
  and, with Docker, `tests/integration/test_ui_runtime*.py tests/integration/test_customer_ui_plugin.py`.
- Run `ruff` on the package.
- Confirm every new error code is in both locale files.
- If you discovered a non-trivial AI error during the work, add an
  entry to `LESSONS_LEARNED.md` per
  [docs/agents/skills/lessons_learned_discipline.md](../../docs/agents/skills/lessons_learned_discipline.md).

## Related docs

- [_devel/archive/010_execution_plan.yaml](../../_devel/archive/010_execution_plan.yaml)
- [LESSONS_LEARNED.md](../../LESSONS_LEARNED.md)
- [docs/agents/skills/lessons_learned_discipline.md](../../docs/agents/skills/lessons_learned_discipline.md)
- [.github/instructions/entity-ui-runtime.instructions.md](../../.github/instructions/entity-ui-runtime.instructions.md)
  — generic entity UI runtime rules
