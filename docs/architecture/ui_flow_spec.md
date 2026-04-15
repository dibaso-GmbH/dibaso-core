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
- `src/routes/+layout.server.ts`
- `src/routes/(app)/+layout.server.ts`
- `src/routes/(app)/+layout.svelte`

**Sequence:**
1. Browser requests route.
2. SvelteKit validates session.
3. SvelteKit calls `GET /v1/session`.
4. Backend returns principal + tenant + roles + feature flags.
5. App shell renders omnibar + drawers + navigation.

## Flow 1 — List page load

**Route:** `/e/customer/list`

**Server bootstrap calls:**
- `GET /v1/ui/entities/customer/schema`
- `GET /v1/ui/views/customer/default/list`
- `GET /v1/ui/role-profiles/customer/default`
- `GET /v1/ui/preferences/customer/default`

**Client data call:**
- `POST /v1/ui/data/customer/list`

**Notes:**
- Metadata is loaded server-side for first paint.
- Row data is managed client-side via TanStack Query.
- Personalization state is persisted through `PUT /v1/ui/preferences/customer/default`.

## Flow 2 — Card page load

**Route:** `/e/customer/<id>`

**Server bootstrap calls:**
- `GET /v1/ui/entities/customer/schema`
- `GET /v1/ui/views/customer/default/card`
- `GET /v1/ui/role-profiles/customer/default`
- `GET /v1/ui/preferences/customer/default`
- `GET /v1/ui/data/customer/<id>`

**Result:** SvelteKit SSR renders the shell and the initial card payload.

## Flow 3 — Omnibar resolve

**Input:** free-form user text.

**Call:** `POST /v1/ui/omnibar/resolve`

**Possible intents:**
- `navigate_card`
- `navigate_list`
- `quick_filter_current_list`
- `chat`
- `action`
- `disambiguate`

**Routing result:** the frontend either navigates immediately or opens the chat/action flow.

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

## Personalization merge rule

Effective UI state is always:

`system defaults -> role profile -> user preferences`

User preferences can override presentation, but **never reveal hidden fields**.
