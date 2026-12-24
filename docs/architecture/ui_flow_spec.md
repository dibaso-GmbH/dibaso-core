# UI Flow Specification (SvelteKit + dibaso APIs)

This document defines the exact request/response flows between the **SvelteKit UI shell**
and the **dibaso backend services**.

## Core rule

**SvelteKit is the rendering and interaction shell.**
**The API remains the authoritative domain, metadata, security, and agent surface.**

That means:
- SvelteKit owns routing, layouts, metadata-driven rendering, and UX composition.
- FastAPI services own business truth, multi-tenant enforcement, policy gates, reports, agent workflows, and robotics dispatch.

## Backend endpoint families

The UI depends on four endpoint families:

1. **Session**
   - `GET /v1/session`
   - `GET /v1/session/claims`

2. **Metadata**
   - `GET /v1/ui/entities/:entity/schema`
   - `GET /v1/ui/views/:entity/:viewKey/list`
   - `GET /v1/ui/views/:entity/:viewKey/card`
   - `GET /v1/ui/role-profiles/:entity/:viewKey`
   - `GET /v1/ui/preferences/:entity/:viewKey`
   - `PUT /v1/ui/preferences/:entity/:viewKey`

3. **UI Data**
   - `POST /v1/ui/data/:entity/list`
   - `GET /v1/ui/data/:entity/:id`

4. **Action / Omnibar / Chat**
   - `POST /v1/ui/omnibar/resolve`
   - `POST /v1/ui/omnibar/execute`
   - `POST /v1/chat`
   - `POST /v1/report-jobs`
   - `GET /v1/report-jobs/:id`
   - `POST /v1/hitl/approve`
   - `POST /v1/hitl/reject`

## Flow 0 — Shell bootstrap

**Trigger:** any authenticated app route.

**SvelteKit files:**
- `src/routes/+layout.ts`
- `src/routes/(app)/+layout.svelte`

**Sequence:**
1. Browser requests route. The ui-shell image sends the static `index.html`.
2. `src/routes/+layout.ts` reads the locale (`dibaso_locale` cookie, else `navigator.language`) and loads `GET /v1/ui/labels/<locale>?scope=active` through `/api/backend`.
3. App shell renders omnibar + drawers + navigation. The UI makes no session call. Plan 209 part B adds the login.

## Flow 1 — List page load

**Route:** `/e/customer/list`

**Loader calls (browser):**
- `GET /v1/ui/entities/customer/schema`
- `GET /v1/ui/views/customer/default/list`
- `GET /v1/ui/role-profiles/customer/default`
- `GET /v1/ui/preferences/customer/default`

**Client data call:**
- `POST /v1/ui/data/customer/list`

**Notes:**
- The page loader loads the metadata in the browser before the page renders.
- Row data is managed client-side via TanStack Query.
- Personalization state is persisted through `PUT /v1/ui/preferences/customer/default`.

## Flow 2 — Card page load

**Route:** `/e/customer/<id>`

**Loader calls (browser):**
- `GET /v1/ui/entities/customer/schema`
- `GET /v1/ui/views/customer/default/card`
- `GET /v1/ui/data/customer/<id>`

**Result:** The browser renders the shell and the initial card payload. The app has no server render (plan 209).

## Flow 3 — Omnibar resolve

**Input:** free-form user text.

**Call:** `POST /v1/ui/omnibar/resolve`

**Possible intents:**
- `navigate_card`
- `navigate_list`
- `navigate_create`
- `quick_filter_current_list`
- `chat`
- `action`
- `disambiguate`

**Mode classification (verb → mode):**

| Prompt verb examples                                          | `mode`   | Default page state                                              |
| ------------------------------------------------------------- | -------- | --------------------------------------------------------------- |
| "show", "list", "display", "view", "open", "find", "browse"   | `view`   | read-only (CardRenderer / GridRenderer)                          |
| "edit", "change", "modify", "update", "rename"                | `edit`   | editable (EditableCardRenderer / GridRenderer with editable=true) |
| "create", "new", "add", "register"                            | `create` | new-record form (`/e/{entity}/new`)                              |

The `mode` field is appended to navigate intents and propagated to the
URL as `?mode=edit` (omitted when `view`, since view is the default).

**Plurality rule.** If the prompt contains list hints
(`"list"`, `"all"`, `"every"`, `"overview"`) the resolver returns
`navigate_list`. Otherwise a single-card target is searched, and the
resolver returns `navigate_card` with the best match plus alternatives
for disambiguation. This guarantees that `"show me a list of all
customers"` opens the list page, not a single card.

**Routing result:** the frontend either navigates immediately
(`/e/{entity}/list`, `/e/{entity}/{id}`, `/e/{entity}/new` — with
`?mode=edit` appended for the edit case) or opens the chat / action
flow.

## Flow 3a — Page modes (view / edit / create)

Every dynamically generated page has two **modes**:

1. **view (default)** — read-only render, optimised for scanning and
   reading. Card pages use `CardRenderer`; list pages use `GridRenderer`
   without inline editing.
2. **edit** — same layout, but editable. Card pages mount
   `EditableCardRenderer` (input controls + save button); list pages
   mount `GridRenderer` with `editable=true`, which makes
   schema-flagged columns inline-editable.

Mode is encoded as `?mode=edit` on both list and card routes. The
omnibar verb classifier (Flow 3) sets the initial mode. The page
header always exposes a **toggle button** so the user can switch modes
without retyping a prompt.

The **create** flow is its own route (`/e/{entity}/new`) rather than a
mode flag, because creating an entity needs a different set of inputs
(primary key, mandatory fields) than editing an existing one. The
backend write goes to `POST /v1/ui/data/{entity}` and the UI redirects
to the new card on success.

## Flow 4 — Omnibar execute

**Call:** `POST /v1/ui/omnibar/execute`

Used when the omnibar already knows this should become:
- a command/action,
- a report job,
- a chat message,
- or a HITL-gated workflow.

**Response envelope:**
- `mode = navigate | report | chat | hitl | noop`
- `payload = ...`

The UI must treat this as an orchestration helper; it is not the business logic itself.

## Flow 5 — Chat / HITL

**Call:** `POST /v1/chat`

If the backend requires approval, it returns:
- `confirmation_required.status = awaiting_user_confirmation`

The UI opens the approval drawer and then calls:
- `POST /v1/hitl/approve`
- or `POST /v1/hitl/reject`

## Security propagation

Every server-side API call must propagate:
- bearer token
- request id / traceparent
- view key (optional)
- timezone (optional)

Backend converts Keycloak claims into `SecurityContext`, injects DB session context, and relies on RLS/policy gates for enforcement.

## Flow 6 — Omnibar command log

Every omnibar interaction is persisted in `ui.omnibar_command_log` for
audit, analytics, and user convenience (history recall).

### Table: `ui.omnibar_command_log`

| Column | Type | Notes |
|--------|------|-------|
| `log_id` | uuid PK | Auto-generated |
| `tenant_id` | uuid NOT NULL | RLS-scoped |
| `principal_id` | uuid NOT NULL | RLS-scoped (self-access only) |
| `principal_name` | text NULL | Denormalised display name from JWT claims |
| `created_at` | timestamptz | Default `now()` |
| `original_query` | text NOT NULL | Exact user input |
| `refined_query` | text NULL | AI-augmented rewrite (when applicable) |
| `query_parameters` | jsonb | Mode, intent, entity, and other system parameters |
| `query_response_references` | jsonb | Files, images, records returned by the resolution |
| `visible_in_ui` | boolean | Default `true`; set to `false` by "clear history" |

### Indexing strategy (millions of rows)

1. **B-tree** `(tenant_id, principal_id, created_at DESC)` — per-user
   history pagination, the hot-path query.
2. **BRIN** `(created_at)` — cheap range scans for analytics / admin
   queries on the append-only column.
3. **Partial B-tree** `(tenant_id, principal_id, created_at DESC)
   WHERE visible_in_ui = true` — UI history only fetches visible rows;
   the partial index avoids scanning cleared entries.

### RLS policy

`omnibar_command_log_self_access` — a user can only read/write their
own rows within their own tenant:

```sql
USING  (tenant_id = auth.current_tenant_id()
    AND principal_id = auth.current_principal_id())
WITH CHECK (same)
```

### API endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/v1/ui/omnibar/history?limit=N&offset=M` | Paginated visible history for the caller |
| POST | `/v1/ui/omnibar/history/clear` | Soft-delete: sets `visible_in_ui = false` on all visible rows |

### Frontend integration

The `<Omnibar>` component (`@dibaso/chat`) exposes:
- A **history toggle button** (⏱) that fetches and displays the 30 most
  recent visible commands in a dropdown panel.
- A **"Clear history"** button that calls the clear endpoint and resets
  the panel.
- Clicking a history item pre-fills the omnibar input for re-submission.

### Logging behaviour

`POST /v1/ui/omnibar/resolve` automatically logs every call **inside
the same RLS transaction** used for resolution. The log entry captures:
- `original_query` — the raw user input.
- `refined_query` — populated when AI rewrites the query (future).
- `query_parameters` — `{ mode, intent, entity, … }`.
- `query_response_references` — list of `{ entity, targetId, label }`
  for card/list matches, empty array otherwise.

## Personalization merge rule

Effective UI state is always:

`system defaults -> role profile -> user preferences`

User preferences can override presentation, but **never reveal hidden fields**.
