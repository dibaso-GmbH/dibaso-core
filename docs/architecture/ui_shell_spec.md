# UI Shell Implementation Spec (SvelteKit + AG Grid + Metadata Renderer)

This document defines the public framework frontend architecture introduced in v9.

## Stack
- SvelteKit for app shell and layouts: a static build with client-side routing and no server render (plan 209)
- TanStack Query for server state
- AG Grid JavaScript core behind an internal Svelte wrapper
- Custom metadata-driven card renderer
- Safe conditional formatting DSL

## View types
- ListView
- CardView
- SplitView (future)
- WorkspaceView (future)

## Metadata endpoints
The UI shell expects:
- `GET /v1/ui/entities/:entity/schema`
- `GET /v1/ui/views/:entity/:viewKey/list`
- `GET /v1/ui/views/:entity/:viewKey/card`
- `GET /v1/ui/role-profiles/:entity/:viewKey`
- `GET|PUT /v1/ui/preferences/:entity/:viewKey`
- `POST /v1/ui/data/:entity/list`
- `GET /v1/ui/data/:entity/:id`
- `POST /v1/ui/omnibar/resolve`

## Personalization merge
Effective state = system defaults -> role profile -> user preferences.

## Current public example
The public repo implements a dynamic `customer` entity example driven by:
- Universal Party Model (`mdm.party`, `mdm.person`, `mdm.location`)
- Customer companion table (`mdm.customer_profile_ext`)
- runtime-aware field discovery for RAD extensions (`notes`, `linkedin_profile_url`)

## Omnibar execution split

The omnibar uses two backend calls:

1. `POST /v1/ui/omnibar/resolve`  
   Determine whether the input is a navigation, current-list filter, action, or chat query.

2. `POST /v1/ui/omnibar/execute`  
   Execute non-navigation results in a structured way. The execution response uses:
   - `mode = report` to create a report job
   - `mode = hitl` to open an approval flow
   - `mode = chat` to forward into chat orchestration
   - `mode = noop` for no-op cases
