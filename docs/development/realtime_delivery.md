# Realtime Delivery Conventions

**Audience:** humans and AI agents
**Last reviewed:** 2026-03-26

## Purpose

Documents the conventions for delivering real-time events to clients.  All platform subsystems that need to push information to the browser or background worker should follow these patterns.

---

## Transport matrix

| Channel | Use case | Protocol | Direction |
|---------|----------|----------|-----------|
| **SSE** | Inbox updates, worker progress, extension activation status, service availability | `text/event-stream` (HTTP/1.1+) | Server → Client |
| **Web Push** | Background delivery when tab is closed or user is away | RFC 8030 via `pywebpush` | Server → Browser |
| **WebSocket** | **Deferred** — not justified in current phase | — | — |

---

## SSE conventions

### Event shape

All SSE data payloads **must** be a serialised `EventEnvelope` (from `dibaso_common.eventing`):

```
event: <EventEnvelope.type>
data: <serialize_envelope(envelope)>
id: <EventEnvelope.event_id>
```

Example:

```
event: collab.comment.created
data: {"event_id":"...","type":"collab.comment.created","source":"core_api","category":"collaboration","tenant_id":"...","data":{"comment_id":"abc"}, ...}
id: d4e5f6a7-...
```

### Connection lifecycle

1. Client connects to `GET /v1/collab/stream` with `Authorization` header.
2. Server opens `text/event-stream` response.
3. Server emits events as they occur (via `LISTEN/NOTIFY` or polling).
4. Client reconnects with `Last-Event-ID` on disconnect.
5. Exponential backoff: 1 s → 2 s → 4 s → 8 s → max 30 s.

### Connection density

- **Current model:** one SSE connection per browser tab per user.
- **Future:** `edge_gateway` may act as an SSE proxy / fan-out to reduce `core_api` connection pressure.
- **Guidance:** do not design callers that open multiple SSE connections from the same tab.

---

## Web Push conventions

### When to use

- User is **not active** in the application (tab closed, device idle).
- **High-priority** notifications (approval requests, mentions).

### Secure-context requirements

Web Push requires HTTPS (or `localhost` for development):

| Mode | Push available | Notes |
|------|---------------|-------|
| `dev_fast` | **No** | HTTP only — push subscription will fail |
| `dev_secure` | **Yes** | mTLS via Caddy + localhost certificate |
| Production | **Yes** | HTTPS required |

### Existing substrate

| Component | Location | Role |
|-----------|----------|------|
| Push API | `apps/core_api/src/core_api/push_api.py` | Subscription CRUD (`/v1/notifications/push`) |
| VAPID delivery | `libs/dibaso_common/src/dibaso_common/notifications/web_push.py` | Server-side push via `pywebpush` |
| Service worker | `apps/ui_shell/src/service-worker/index.ts` | Push event listener in the browser |
| UI opt-in panel | `apps/ui_shell/src/lib/components/PushNotificationPanel.svelte` | User-facing subscription toggle |

---

## Non-collaboration use cases

These subsystems should also emit `EventEnvelope` over SSE when real-time feedback is appropriate:

| Subsystem | Example event types | Category |
|-----------|-------------------|----------|
| Extension activation | `extension.activated`, `extension.snapshot.created` | `EXTENSION` |
| Worker jobs | `worker.heartbeat`, `worker.job.completed` | `WORKER` |
| Service availability | `system.service.unavailable`, `system.service.restored` | `SYSTEM` |

---

## What is deferred

| Transport | Reason for deferral |
|-----------|-------------------|
| **WebSockets** | Adds bidirectional complexity not needed for one-way event streams.  Reconsider if interactive features (collaborative editing, live cursors) are added. |
| **NATS / Kafka / Redis Streams** | No external message broker in the current architecture.  Events are DB-backed (`LISTEN/NOTIFY` or polling).  Introduce if connection density becomes a bottleneck. |

---

## Related docs

- `libs/dibaso_common/src/dibaso_common/eventing/` — EventEnvelope and EventCategory
- `docs/development/local_dev_modes.md` — dev_fast vs dev_secure setup
- `_devel/008_platform_event_envelope.yaml` — plan that introduced these conventions
