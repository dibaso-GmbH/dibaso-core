# Collaboration Foundation

**Audience:** humans and AI agents  
**Last reviewed:** 2026-03-26

## Why "Collaboration Foundation"

The subsystem was originally tracked as "Collaboration Core" in early planning, but the name was standardized to **Collaboration Foundation** to clarify that it provides the *foundational primitives* on which higher-level collaboration scenarios are built — not a self-contained "core" that competes with the existing Core API.

## Architecture overview

```
┌───────────────────────────────────────────────────────────┐
│                      UI Shell (Svelte 5)                  │
│  NotificationCenter │ ThreadPanel │ AnnotationSidebar     │
│  eventSource.ts     │ annotations.ts                      │
└─────────┬─────────────────────┬───────────────────────────┘
          │ SSE /v1/collab/stream          │ REST /v1/collab/*
          ▼                                ▼
┌─────────────────────────────────────────────────────────────┐
│                      Core API (FastAPI)                     │
│  collaboration_api.py → dibaso_collaboration (library)      │
└─────────────────────────────────────────────────────────────┘
          │ Service calls                  │ Event inserts
          ▼                                ▼
┌─────────────────────────┐  ┌────────────────────────────┐
│   dibaso_collaboration   │  │   collab schema (Postgres) │
│   (shared library)       │  │   10 tables + RLS          │
│   models, contracts,     │  │   Alembic 0003             │
│   services, repository,  │  └────────────────────────────┘
│   authorization, events, │
│   selectors, sse         │
└──────────┬───────────────┘
           │
           ▼
┌─────────────────────────┐
│   Job Worker             │
│   collaboration_jobs.py  │
│   fan-out, push, cleanup │
└──────────────────────────┘
```

**Library-first:** All collaboration logic lives in `libs/dibaso_collaboration`, importable by both `core_api` and `job_worker`. No business logic in the API layer.

## Data model (10 tables)

| Table | Schema | Purpose |
|-------|--------|---------|
| `principal_party_link` | platform | Links security principals to parties |
| `group` | collab | Collaboration groups (teams, projects) |
| `group_membership` | collab | Principal → group membership |
| `resource_link` | collab | Binds resources to groups for visibility |
| `thread` | collab | Discussion, review, or approval threads |
| `comment` | collab | Threaded comments with markdown + mentions |
| `annotation` | collab | W3C-inspired anchored annotations |
| `notification_event` | collab | Raw event log (type, source, data) |
| `notification_inbox` | collab | Per-principal delivery state machine |
| `notification_delivery_attempt` | collab | Push delivery audit trail |

All tables have `tenant_id` with RLS policies using `auth.current_tenant_id()`. The `notification_inbox` table additionally filters by `auth.current_principal_id()`.

## Authorization model

Four security rules govern the subsystem:

| Rule | Description |
|------|-------------|
| **COLLAB-SEC-001** | Thread/comment visibility cannot be more permissive than the resource it is attached to |
| **COLLAB-SEC-002** | EXTERNAL principals (VENDOR, CUSTOMER) cannot access TENANT_INTERNAL or PROJECT_INTERNAL content |
| **COLLAB-SEC-003** | Mentioning a principal does not grant them access — visibility is always checked |
| **COLLAB-SEC-004** | All reads are tenant-scoped and enforced by PostgreSQL RLS |

### Visibility scopes (most → least permissive)

```
TENANT_INTERNAL → PROJECT_INTERNAL → PROJECT_MEMBERS → GROUP_SHARED → EXPLICIT_ACL → OWNER_CONFIDENTIAL
```

### Principal boundary

Resolved from `SecurityContext.principal_boundary` (if set) or inferred from `principal_type`:
- **INTERNAL**: HUMAN, AGENT
- **EXTERNAL**: VENDOR, CUSTOMER

## Realtime delivery

- **SSE**: `GET /v1/collab/stream` returns `text/event-stream` with collaboration events. Polls `notification_inbox` for the current principal.
- **Web Push**: The `job_worker` poll loop fans out `notification_event` rows to `notification_inbox`, then attempts push delivery.
- **Transport matrix**: See `docs/development/realtime_delivery.md`.

## Non-goals (first wave)

- Full real-time cursor sync or presence
- Document-level collaborative editing
- External webhook fan-out
- @channel or @here mentions
- Full RBAC for collaboration permissions (uses visibility scopes only)

## Related docs

- `docs/development/realtime_delivery.md` — SSE/Push transport conventions
- `docs/development/collaboration_local_dev.md` — local development guide
- `docs/examples/collaboration_foundation_demo.md` — step-by-step demo
- `docs/architecture/extensions_model.md` — extension lifecycle events
- `libs/dibaso_collaboration/README.md` — library reference
