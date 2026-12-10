# dibaso_collaboration

**Audience:** humans and AI agents
**Last reviewed:** 2026-12-08

## Purpose
`dibaso_collaboration` is the shared collaboration library for the Collaboration Foundation: threads, comments, annotations and the notification inbox, used by `core_api` routes, `dibaso_workflows` and `dibaso_ui_runtime`. The `job_worker` fans its notification events out (`apps/job_worker/src/job_worker/collaboration_jobs.py`).

## Responsibilities
- Pydantic request/response contracts for the `/v1/collab` API
- Visibility rules COLLAB-SEC-001..003 on every create and read path: a thread is never wider than the `collab.resource_link` scopes of its resource; external principals (VENDOR, CUSTOMER, or `principal_boundary = EXTERNAL`) neither see nor comment on TENANT_INTERNAL / PROJECT_INTERNAL threads, and a principal whose `platform.principal_party_link.link_type` is VENDOR or CUSTOMER cannot be mentioned there
- Annotation selector validation (W3C Web Annotation model)
- Notification events: `collab.<kind>.created` with a `ui_messages` key as subject (`notification.collab.<kind>_created`), resolved in the reader's locale by the inbox and the SSE stream
- Inbox reads and state changes bound to the caller's tenant and principal; SSE stream of the caller's new inbox rows

## Key modules
- `contracts.py` — API request/response models
- `models.py` — enums (VisibilityScope, ThreadKind, DeliveryState, SelectorType, PrincipalBoundary)
- `authorization.py` — visibility rules; errors `COLLAB_SCOPE_DENIED`, `COLLAB_MENTION_DENIED`
- `selectors.py` — selector rule table; error `COLLAB_SELECTOR_INVALID`
- `repository.py` — reads, inbox state, `create_notification_event` (also used by `dibaso_workflows` and `dibaso_ui_runtime`)
- `services.py` — create thread, comment and annotation with their notification event
- `sse.py` — `text/event-stream` of new inbox rows

## Related docs
- `docs/architecture/collaboration_foundation.md`
- `docs/development/realtime_delivery.md`
- `libs/dibaso_collaboration/AGENT_CHECKLIST.md`
