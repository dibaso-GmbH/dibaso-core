# Entity UI Runtime Pattern

> **Skill scope:** how to register a new entity against the generic
> dibaso UI runtime so it picks up list, drill-down, edit, cascade
> delete, preferences, rename, and identifier-alias behaviour without
> writing entity-specific HTTP routes.
>
> Anchor: [_devel/010_execution_plan.yaml](../../../_devel/010_execution_plan.yaml)

## TL;DR

1. Live in `libs/dibaso_ui_runtime` for framework code, in
   `libs/dibaso_examples` (or a new plugin lib) for your entity plugin.
2. Implement four pieces: `SchemaProvider`, `EntityReader`,
  `EntityPolicy`, and optionally `EntityWriter`, `RenameCapability`,
  and `DeleteEntityRegistration`.
3. Register them in a single `register_*_ui_plugin(registry, pool=...)`
   function and call it from the composition root.
4. The router factory under `dibaso_ui_runtime.build_router` mounts all
   `/v1/ui/...` generic routes for you.
5. Extension-owned runtime labels and AppError messages are registered at
  startup through `dibaso_common.ui_messages.register_catalog()` and
  `dibaso_common.error_messages.register_messages()`.

## When to use this pattern

Use it for any entity that:

* Has a list + card view in the UI.
* Has per-user view preferences (visible columns, sort, pinned).
* Needs ETag concurrency on writes.
* May ever need cascade-aware delete, business-key rename, or PK rename.

Do **not** copy an existing entity-specific router. Doing so duplicates
auth, validation, ETag, preferences, and rename logic and bypasses the
guardrails encoded in `dibaso_ui_runtime`. See
[LESSONS_LEARNED.md](../../../LESSONS_LEARNED.md) entries on extension
boundary discipline.

## The four pieces

### 1. SchemaProvider

Returns JSON-shaped artefacts. The runtime never deep-validates these;
they are consumed by Zod schemas in `packages/dibaso-ui-contracts`.

```python
class _MyProvider:
    entity = "myentity"

    async def entity_schema(self, ctx): ...
    async def list_view(self, ctx, view_key): ...
    async def card_view(self, ctx, view_key): ...   # may raise NotImplementedError -> default builder used
    async def role_profile(self, ctx, view_key): ...
```

The `entity_schema` payload must conform to `EntitySchema` (Zod). Add
the plan-010 additive fields where relevant:

* `businessKeyField` — column the user types for the business-key rename
  flow (e.g. `customer_no`).
* `pkRenameEnabled` — boolean opt-in. Requires deferrable FKs (the
  runtime verifies via `pg_constraint` at registration).
* `cardViewKey` — default card view key, usually `"default"`.

### 2. EntityReader

```python
class _MyReader:
    entity = "myentity"

    async def list_records(self, ctx, request): ...   # returns {"rows":[...], "total":int}
    async def read_record(self, ctx, pk): ...          # returns dict | None
```

Always use `rls_connection(pool, ctx)` (invariant **I3**).

### 3. EntityPolicy

Authorize per operation. Inherit from `DenyAllPolicy` and only override
the methods you want to permit. Never use a single `required_role`
string (DR04).

```python
class MyPolicy(EntityPolicy):
    def __init__(self): super().__init__("myentity")
    def authorize_list(self, ctx): return None
    def authorize_read(self, ctx, pk): return None
    def authorize_patch(self, ctx, pk, patch):
        if not ctx.has_any_role("editor"):
            raise AppError("ENTITY_FORBIDDEN", meta={"entity": "myentity"})
```

### 4. EntityWriter and RenameCapability (optional)

Only implement these if your entity supports mutation through the
runtime. Patch handlers must:

* Honour the `If-Match` header (runtime injects `ETAG_MISSING` if absent).
* Re-read the record under the same transaction to compare ETag (raise
  `ETAG_MISMATCH` if it does not match the client-supplied value).
* Never mutate `audit.event_log` or `collab.notification_event`
  (invariant **I9**). Use `ui.entity_identifier_alias` for old-id
  lookups after a rename.

### 5. DeleteEntityRegistration (optional)

Register delete only when the entity has an intentional delete policy and
the service can re-read the exact record shape used for preview labels and
ETags.

```python
from dibaso_ui_runtime import DeleteEntityRegistration

delete = DeleteEntityRegistration(
    entity_key="myentity",
    principal_table="mdm.my_entity",
    pk_column="my_entity_id",
    title_key="entity.myentity.title",
    title_plural_key="entity.myentity.title_plural",
    delete_mode="hard",
    read_records=_read_my_records,
    label_for_pk=lambda record: str(record["name"]),
)
```

The generic router exposes:

* `POST /v1/ui/data/{entity}/delete-preview` with body
  `{pk_values: [...]}`.
* `DELETE /v1/ui/data/{entity}/{pk}` for one record.
* `POST /v1/ui/data/{entity}/delete-batch` for multiple records.

Commit accepts `confirmation_text`, `if_match`, and `preview_token` in
the JSON body. The single-record route also accepts `If-Match` and
`X-Delete-Preview-Token` headers for compatibility. Prefer preview-emitted
ETags in the UI; fetching a different record shape can create a false
`OPTIMISTIC_LOCK_CONFLICT`.

Delete commits append audit and notification facts but must never update
or delete append-only history rows.

## Registration

```python
from dibaso_ui_runtime import EntityRegistration, EntityRegistry
from dibaso_common.error_messages import register_messages
from dibaso_common.ui_messages import register_catalog

def register_my_ui_plugin(registry: EntityRegistry, *, pool) -> None:
  register_catalog(
    owner="my_extension",
    locale="en",
    messages={"entity.myentity.title": "My entity"},
  )
  register_messages(
    owner="my_extension",
    locale="en",
    messages={"MY_EXTENSION_RULE_FAILED": "The rule failed."},
  )
    registry.register(EntityRegistration(
        entity="myentity",
        schema_provider=_MyProvider(),
        reader=_MyReader(pool),
        policy=MyPolicy(),
        writer=_MyWriter(pool),            # optional
        rename=_MyRenameCap(pool),         # optional
    delete=delete,                      # optional
        pk_rename_enabled=False,            # set True only if FKs are deferrable
    ))
```

Add an entry to your plugin lib's `register_ui_entities(registry, pool)`
function. The composition root (`apps/core_api/src/core_api/main.py`)
already calls this once per startup.

## Label And Error Catalogs

`dibaso_common` owns framework/base catalogs. Extension/domain packages
own removable runtime text and register it at startup.

Recommended package layout:

```text
my_extension/i18n/ui/en.json
my_extension/i18n/ui/de.json
my_extension/i18n/errors/en.json
my_extension/i18n/errors/de.json
```

Use `register_catalog(owner=..., locale=..., messages=...)` for UI
labels and `register_messages(owner=..., locale=..., messages=...)` for
AppError templates. Duplicate keys/codes are allowed only when the value
is identical to the existing value; conflicting duplicates raise
`ValueError` during startup.

During the customer compatibility window, customer keys still exist in
the shared base catalog with the same values as the extension contributor.
Do not add new removable extension text to the base catalog.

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
