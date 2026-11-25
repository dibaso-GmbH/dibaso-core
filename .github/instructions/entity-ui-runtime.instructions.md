---
applyTo: "libs/dibaso_ui_runtime/**,libs/dibaso_examples/**"
---
# Generic entity UI runtime (`libs/dibaso_ui_runtime`)

- The framework-level entity UI runtime (registry, router, prefs, default card view, captcha, alias mapping) lives in `libs/dibaso_ui_runtime`. **Never** add generic UI runtime code to `libs/dibaso_examples` — that package is reserved for example domain plugins (e.g. customer).
- Per-user view preferences use sparse-override storage. Reset uses `DELETE /v1/ui/preferences/{entity}/{view_key}`. Empty payload is **not** a reset sentinel.
- PK rename and business-key rename mutate only relational child rows discovered from `pg_constraint`. Append-only history (`audit.event_log`, `collab.notification_event`) is **never** rewritten — use `ui.entity_identifier_alias` for old-id resolution.
- Authorization is per-operation via `EntityPolicy.authorize_*` methods, not a single role string.
- Optimistic concurrency uses `_etag = SHA-256(canonical JSON of full record)` everywhere. No timestamp etags.
- See [_devel/archive/010_execution_plan.yaml](../../_devel/archive/010_execution_plan.yaml) for the execution baseline and [docs/agents/skills/entity_ui_runtime_pattern.md](../../docs/agents/skills/entity_ui_runtime_pattern.md) for the registration pattern.
