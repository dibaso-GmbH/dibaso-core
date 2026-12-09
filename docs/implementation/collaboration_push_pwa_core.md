# Collaboration foundation: PWA + Web Push in the core

## Goal
Add a framework-owned notification substrate that can later carry collaboration events such as:
- document comments
- annotations
- mentions
- approvals
- shared project activity

This first slice intentionally focuses on the **device/runtime layer** rather than the full collaboration domain model.

## Initial design options considered

### Option A — only add a frontend service worker
Rejected.

That would make the UI look PWA-capable, but there would be no framework-owned registration model, no way to persist browser subscriptions per tenant/principal, and no backend contract for future notification events.

### Option B — full notification event + delivery + collaboration schema now
Rejected for this iteration.

That would overload the first slice and mix three concerns:
1. PWA runtime/device plumbing
2. notification eventing
3. collaboration/document semantics

The first step should prove the device path end-to-end.

### Option C — implement a reusable push substrate in the core
Accepted.

This creates a durable base that future collaboration services can use:
- browser registration
- PWA installability
- subscription persistence
- backend delivery primitive
- device-level testability

## What was implemented

### Backend / core API
- `apps/core_api/src/core_api/push_api.py`
- routes:
  - `GET /v1/notifications/push/public-key`
  - `POST /v1/notifications/push/subscriptions`
  - `DELETE /v1/notifications/push/subscriptions?endpoint=...`
  - `POST /v1/notifications/push/test`

### Framework-owned persistence
- `platform.push_subscription`
- keyed by tenant + principal + endpoint
- RLS-protected so a principal manages only their own subscriptions
- raw subscription JSON is kept alongside typed columns (`endpoint`, `p256dh`, `auth_secret`, timestamps)

### Shared web-push runtime
- `libs/dibaso_common/src/dibaso_common/notifications/web_push.py`
- VAPID config loading
- VAPID key generation helper
- subscription normalization
- web push send wrapper with expired-subscription detection

### UI / PWA
- `apps/ui_shell/src/service-worker/index.ts`
- `apps/ui_shell/static/manifest.webmanifest`
- installable icons in `apps/ui_shell/static/icons/`
- `apps/ui_shell/src/lib/pwa/push.ts`
- `apps/ui_shell/src/lib/components/PushNotificationPanel.svelte`

### Dev/setup support
- `.env.example` now includes `DIBASO_WEB_PUSH_*`
- `scripts/generate_vapid_keys.py`

## Critical revisions made during implementation

### Revision 1 — keep this generic, not collaboration-specific
The first draft risked coupling the push substrate to comments/documents too early.

That was revised so the payload contract stays generic and future collaboration services can publish into it.

### Revision 2 — persist raw + typed data
Storing only raw `subscription_json` would be too opaque.
Storing only fully typed columns would make future browser/runtime fields harder to preserve.

The final design uses hybrid storage:
- raw subscription JSON for fidelity/future compatibility
- typed fields for the hot path and maintenance

### Revision 3 — make expiry cleanup part of delivery
Push providers may invalidate subscriptions.

The final implementation removes expired subscriptions during test delivery when the provider signals `404/410`.

### Revision 4 — do not over-claim the current capability
The current implementation supports:
- registration
- persistence
- manual unsubscribe
- manual test delivery
- service-worker notification rendering

It does **not yet** implement:
- notification event/outbox modeling
- background workers draining queued notifications
- per-project audience resolution
- collaboration comment/annotation entities
- contact/user linking
- internal vs external portal visibility rules

## Security posture in this slice
- subscription management is authenticated
- subscriptions are isolated by tenant + principal via RLS
- the server never exposes the VAPID private key
- the browser only receives the VAPID public key

## Known limitations
- actual push delivery depends on `pywebpush` being installed at runtime
- full browser build verification was limited in this container, but the new TypeScript helper modules and service worker were type-checked with a temporary local `tsc` harness
- the framework still uses dev-auth fallback patterns in the public UI shell; a full browser-session auth flow remains a later step

## Recommended next slice
After this, the next collaboration increment should add:
1. `notification.event` + `notification.delivery`
2. project/group audience resolution
3. comment/annotation entities linked to document references
4. real event emission from comment/activity flows into the push substrate
