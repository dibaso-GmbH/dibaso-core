# Skill: Entity UI Runtime Pattern

**Scope:** Registering new entities with the generic `dibaso_ui_runtime`.

## Core Rules

- **Use the Runtime:** Do NOT write custom REST routers for standard entity views. Implement `SchemaProvider`, `EntityReader`, `EntityPolicy`, and register them.
- **Directories:** Framework code = `libs/dibaso_ui_runtime`. Domain plugins = `libs/dibaso_examples` (or new plugin).
- **Security:** Use `rls_connection(pool, ctx)`. Extend `DenyAllPolicy` per entity. No single `required_role` overrides.
- **Concurrency:** Honor `If-Match` ETags on mutation. Re-check ETag inside the update transaction.
- **Append-Only:** NEVER mutate `audit.event_log` or `collab.notification_event`.
- **Delete Logic:** Cascade deletes must drop references but keep append-only history. Use `DeleteEntityRegistration`.
- **Text & i18n:** Register static text via `register_catalog()` and `register_messages()`. Store bundles inside the plugin directory (`my_extension/i18n/ui/en.json`).

## Framework Error Codes

Add every new code to **both** `en.json` and `de.json` in
`libs/dibaso_common/src/dibaso_common/error_messages/` only when the code
is framework-owned or intentionally shared across extensions. Reuse
existing codes wherever possible:

| Situation | Code |
|---|---|
| Unknown entity name | `ENTITY_UNKNOWN` |
| Unknown field on patch | `ENTITY_UNKNOWN_FIELD` |
| Non-editable field on patch | `ENTITY_FIELD_NOT_EDITABLE` |
| Missing capability (writer / rename) | `ENTITY_CAPABILITY_UNSUPPORTED` |
| Authorization denied | `ENTITY_FORBIDDEN` |
| ETag missing | `ETAG_MISSING` |
| ETag mismatch | `ETAG_MISMATCH` |
| Generic validation failure | `VALIDATION_FAILED` |
| Per-rule override | declare `errorCode` on the rule (DR06) |
| Delete not supported | `ENTITY_DELETE_NOT_SUPPORTED` |
| Delete confirmation mismatch | `ENTITY_DELETE_CONFIRMATION_MISMATCH` |
| Delete preview expired/diverged | `ENTITY_DELETE_PREVIEW_EXPIRED`, `ENTITY_DELETE_PREVIEW_DIVERGED` |

## Preferences

Storage is **sparse-override** (DR02):

* GET returns `{preferences: <effective>, meta: {hasOverride, source}}`.
* PUT computes a diff vs the role-profile defaults and stores only the
  diff. Empty diff deletes the row.
* DELETE is the explicit reset path. Empty payload is **never** a reset
  sentinel.

The runtime handles this in `PreferencesService`. Plugins do nothing
preferences-specific.

## CAPTCHA + Alias

For business-key rename the runtime issues a single math CAPTCHA via
`GET /v1/ui/security/captcha/math`. For PK rename it requires two
distinct challenge ids. The default implementation is in-process; in
multi-replica deployments replace with a Redis store (R07).

After any rename, record an alias row via `AliasService.record(...)` so
`GET /v1/ui/alias/{entity}/{old_id}` keeps resolving the old identifier.

## Writer + Rename capability shape

Reference implementation: [`_CustomerWriter` / `_CustomerRename`](../../../libs/dibaso_examples/src/dibaso_examples/customer_ui_plugin.py).

`EntityWriter` protocol — implement two coroutines:

```python
class _CustomerWriter:
    entity = "customer"

    async def create_record(self, ctx: SecurityContext, payload: dict) -> dict: ...
    async def patch_record(
        self, ctx: SecurityContext, pk: str, patch: dict, if_match: str
    ) -> dict: ...
```

* Validate the payload **before** opening the pool — empty/whitespace
  required fields must raise `AppError("VALIDATION_FAILED", meta={...})`
  immediately. Unit-tested in
  [`tests/unit/test_customer_writer_rename.py`](../../../tests/unit/test_customer_writer_rename.py).
* All SQL runs inside `async with rls_connection(self._pool, ctx) as conn`.
* On collision against a business-key uniqueness constraint, raise
  `AppError("VALIDATION_FAILED")` with `meta` describing the colliding
  value — never let the underlying integrity error escape unmapped.

`RenameCapability` — two methods:

```python
class _CustomerRename:
    entity = "customer"

    async def rename_business_key(
        self, ctx: SecurityContext, pk: str, new_value: str
    ) -> dict: ...
    async def rename_pk(
        self, ctx: SecurityContext, old_pk: str, new_pk: str
    ) -> dict: ...
```

PK-rename invariants (non-negotiable):

* Run inside `async with conn.transaction(): await conn.execute("SET CONSTRAINTS ALL DEFERRED")`.
* Discover relational children via
  `dibaso_ui_runtime.fk_discovery.discover_fk_children(conn, schema, table)`.
* Update child rows first, then the parent. Skip the append-only
  history tables — hardcoded set
  `{("audit", "event_log"), ("collab", "notification_event")}`. These
  rows are resolved at read time via
  `ui.entity_identifier_alias`, never rewritten.
* Append an alias row OUTSIDE the rename transaction via
  `AliasService.record(ctx, entity=..., alias_kind="pk", old_value=...,
  new_value=...)` so the alias survives even if a downstream re-read
  fails.
* Refuse `new_pk == old_pk` and `new_pk` collisions with
  `AppError("VALIDATION_FAILED")`.

Database prerequisite: every FK pointing at the parent table must be
declared `DEFERRABLE INITIALLY IMMEDIATE`. Stub Alembic migration:
[`apps/core_api/alembic/versions/0007_deferrable_fk_for_pk_rename.py`](../../../apps/core_api/alembic/versions/0007_deferrable_fk_for_pk_rename.py)
(currently DRAFT — review before applying). To extend to a new
rename-enabled parent, add `(schema, table)` to its
`RENAME_ENABLED_PARENTS` list.

## Checklist for a new entity

* [ ] Provider / Reader / Policy implemented.
* [ ] Delete capability registered only if `authorize_delete` and preview
  reads are implemented.
* [ ] Plugin module imports nothing from `dibaso_examples` if you live
  outside it.
* [ ] Extension-owned UI labels registered with en/de parity.
* [ ] Extension-owned AppError messages registered with en/de parity.
* [ ] `register_*_ui_plugin(registry, pool=...)` added.
* [ ] `register_ui_entities` calls it.
* [ ] EntitySchema includes `businessKeyField` if the entity has one.
* [ ] FK deferrability verified before flipping `pk_rename_enabled=True`.
* [ ] Error codes added to **both** language catalogs.
* [ ] Unit tests for provider + reader + policy.
* [ ] Contract test against `build_router` with the plugin registered.
* [ ] Integration test against the real DB schema.

## Anti-patterns

* Per-entity FastAPI router. ❌
* `raise HTTPException`. ❌ Always `AppError`.
* Adding extension-owned labels or errors to shared base catalogs. ❌ Use
  contributor registration.
* `required_role` strings on registration. ❌ Use `EntityPolicy.authorize_*`.
* Mutating `audit.event_log` or `collab.notification_event` during rename. ❌
* Empty payload as preferences reset sentinel. ❌ Use DELETE.
* Timestamp-based ETags. ❌ Use `compute_etag(record)`.
* Frontend CEL evaluation. ❌ Server-side only.
