# AGENT_CHECKLIST — dibaso_collaboration

**Audience:** AI coding agents
**Last reviewed:** 2026-04-15

## Purpose

Guard rails and mandatory checks for changes to `dibaso_collaboration` — the shared collaboration library providing models, services, authorization, and visibility scopes for threads, comments, annotations, groups, and notifications.

## Before making changes
- [ ] Read `libs/dibaso_collaboration/README.md`
- [ ] Read `_devel/archive/006_collaboration_foundation_implementation.yaml` (archived plan)
- [ ] Understand the visibility scope model (6 scopes in `models.py`)
- [ ] Understand the principal boundary concept (INTERNAL vs EXTERNAL)

## After making changes
- [ ] Run `pytest tests/unit -k collab -v`
- [ ] Verify imports: `.venv/bin/python -c "import dibaso_collaboration"`
- [ ] Check no collaboration-specific logic leaked into `dibaso_common`
- [ ] Regenerate indexes if README or AGENT_CHECKLIST changed

## Cross-cutting rules (apply to all Python components)
- **Error handling:** Use `AppError("ERROR_CODE")` — never `HTTPException`. Codes must exist in both `en.json` and `de.json`. See `docs/development/error-handling-rules.md`.
- **Localisation:** Use `dibaso_common.locale.formatters` for user-facing dates, numbers, currency — never raw `.isoformat()` or `str()`. See `docs/development/localisation.md`.
- **Security:** Never use `eval()` or `exec()`. Notifications flow through `collab.notification_event` → inbox → job_worker.
- **CI:** All PRs must pass required checks. See `docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md` for the check mapping.

## Related docs

- `libs/dibaso_collaboration/README.md`
- `_devel/archive/006_collaboration_foundation_implementation.yaml`
- `docs/development/realtime_delivery.md`
- `docs/development/error-handling-rules.md`
- `docs/development/localisation.md`
- `AGENT_CHECKLIST_INDEX.md`
