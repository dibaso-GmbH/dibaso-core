# dibaso_ui_runtime

Framework-level generic entity UI runtime for the dibaso platform.

This package is the **only** home for the framework-level entity UI
runtime (registry, FastAPI router factory, per-user preferences
service, default card view builder, math-CAPTCHA service, identifier
alias service). It must never be moved into `libs/dibaso_examples`,
which is reserved for example domain plugins.

See [_devel/archive/010_execution_plan.yaml](../../_devel/archive/010_execution_plan.yaml)
for the execution baseline and
[LESSONS_LEARNED.md](../../LESSONS_LEARNED.md) for the design history.

## Status

P0 + P1 shipped (010 plan): registry, FastAPI router factory under
`/v1/ui`, sparse-override preferences, default card-view builder,
math-CAPTCHA service, identifier-alias service, FK-deferrability
discovery, canonical-JSON ETag, validators.

Delete (`delete_service`, `cascade_discovery`, `preview_tokens`) was
shipped under plan 020 and is exposed by the generic router when an
entity registers `EntityRegistration.delete`.

The customer plugin (`libs/dibaso_examples/src/dibaso_examples/customer_ui_plugin.py`)
registers reader, writer, rename (incl. PK rename), delete and an omnibar
resolver; the legacy `ui_customer_views` router is gone, and
`assert_no_route_collisions` refuses startup if two `/v1/ui` routes share a
method and path.

Also mounted under `/v1/ui`: the label catalog (`/labels/{locale}`, incl. the
`en-XA` pseudo-locale), the i18n-miss telemetry sink, extension card-view
overlays (`UiDiffOverlay`) and the omnibar (`build_omnibar_router`).

## Public surface

```python
from dibaso_ui_runtime import (
    EntityRegistry, EntityRegistration, EntityPolicy, DenyAllPolicy,
    SchemaProvider, EntityReader, EntityWriter, RenameCapability,
    DeleteEntityRegistration, DeleteService, PreviewTokenStore,
    PreferencesService, CaptchaService, AliasService,
    OmnibarService, UiDiffOverlay, assert_no_route_collisions,
    bootstrap_ui_runtime, build_router, build_omnibar_router, build_default_card_view,
    compute_etag, validate_patch,
    discover_fk_children, ensure_deferrable_fks,
)
```

## Generic delete routes

When `EntityRegistration.delete` is present, `build_router` exposes:

* `POST /v1/ui/data/{entity}/delete-preview`
* `DELETE /v1/ui/data/{entity}/{pk}`
* `POST /v1/ui/data/{entity}/delete-batch`

Preview returns a `previewToken`, cascade roots, per-record labels and
ETags, total impact counts, and a locale-specific confirmation prompt.
Commit requires the typed confirmation text, preview token, and ETags.
The single-record route accepts token/ETags either in the body or through
`X-Delete-Preview-Token` / `If-Match` headers for compatibility.

Plugins provide only entity-specific wiring: principal table, primary-key
column, localised title keys, a read callback, and a label callback. The
runtime handles RLS-bound preview, token validation, optimistic-lock
recheck, cascade divergence checks, audit emission, and notification
emission.

See [docs/agents/skills/entity_ui_runtime_pattern.md](../../docs/agents/skills/entity_ui_runtime_pattern.md)
for the registration walkthrough.
