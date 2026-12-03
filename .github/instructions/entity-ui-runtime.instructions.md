---
applyTo: "libs/dibaso_ui_runtime/**,libs/dibaso_examples/**"
---
# Generic entity UI runtime (`libs/dibaso_ui_runtime`)

- The framework entity UI runtime (registry, router, prefs, default card view, captcha, alias mapping) lives in `libs/dibaso_ui_runtime`. **Never** put generic UI runtime code in `libs/dibaso_examples`, which is reserved for example domain plugins (e.g. customer).
- Per-user view preferences use sparse-override storage. Reset is `DELETE /v1/ui/preferences/{entity}/{view_key}`; an empty payload is **not** a reset sentinel.
- PK and business-key renames mutate only relational child rows discovered from `pg_constraint`. Append-only history (`audit.event_log`, `collab.notification_event`) is **never** rewritten; old ids resolve via `ui.entity_identifier_alias`.
- Authorization is per operation via `EntityPolicy.authorize_*`, not a single role string.
- Optimistic concurrency: `_etag = SHA-256(canonical JSON of full record)` everywhere; no timestamp etags.
- Baseline: [_devel/archive/010_execution_plan.yaml](../../_devel/archive/010_execution_plan.yaml). Registration pattern: [docs/agents/skills/entity_ui_runtime_pattern.md](../../docs/agents/skills/entity_ui_runtime_pattern.md).
