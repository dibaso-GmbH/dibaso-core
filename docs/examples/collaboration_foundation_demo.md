# Collaboration Foundation — Demo Walkthrough

**Audience:** humans and AI agents  
**Last reviewed:** 2026-03-26

## Prerequisites

- `dev_fast` or `dev_secure` mode running (`scripts/dev_fast_up.sh` or `scripts/dev_secure_up.sh`)
- Database migrated to head: `alembic -c apps/core_api/alembic.ini upgrade head`
- A valid demo token: `TOKEN=$(scripts/get_demo_token.sh)`

## 1. Create a thread

```bash
curl -s -X POST http://localhost:8010/v1/collab/threads \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"resource_urn": "urn:dibaso:customer:CUST-001"}' | jq .
```

Response:
```json
{
  "thread_id": "<uuid>",
  "resource_urn": "urn:dibaso:customer:CUST-001",
  "thread_kind": "discussion",
  "visibility_scope": "TENANT_INTERNAL",
  "status": "open",
  ...
}
```

## 2. Add a comment

```bash
THREAD_ID="<thread_id from step 1>"
curl -s -X POST http://localhost:8010/v1/collab/comments \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"thread_id\": \"$THREAD_ID\", \"body_markdown\": \"Please review the address change.\"}" | jq .
```

## 3. Check inbox

```bash
curl -s http://localhost:8010/v1/collab/inbox \
  -H "Authorization: Bearer $TOKEN" | jq .
```

## 4. Mark inbox item read

```bash
INBOX_ID="<inbox_id from step 3>"
curl -s -X POST "http://localhost:8010/v1/collab/inbox/$INBOX_ID/read" \
  -H "Authorization: Bearer $TOKEN"
# Returns 204
```

## 5. Create an annotation with text-quote selector

```bash
curl -s -X POST http://localhost:8010/v1/collab/annotations \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "resource_urn": "urn:dibaso:customer:CUST-001",
    "selector_type": "TEXT_QUOTE",
    "target_selector_json": {"exact": "quarterly revenue", "prefix": "the "},
    "body_markdown": "Verify this figure with finance."
  }' | jq .
```

## 6. SSE stream verification

Open a long-lived connection:
```bash
curl -N http://localhost:8010/v1/collab/stream \
  -H "Authorization: Bearer $TOKEN"
```

In a separate terminal, create a comment (step 2). The SSE stream should emit:
```
event: collab.comment.created
data: {"type":"collab.comment.created","tenant_id":"...","data":{"thread_id":"...","comment_id":"..."}}
id: <event-uuid>
```

## 7. Push notification verification (dev_secure only)

If running in `dev_secure` mode with VAPID keys configured:

1. Open the UI shell at `https://app.dibaso.test`
2. Enable push notifications in the NotificationCenter panel
3. Create a comment via curl (step 2)
4. A browser push notification should appear within the poll interval (~5s)

## Related docs

- `docs/architecture/collaboration_foundation.md` — full architecture
- `docs/development/collaboration_local_dev.md` — local dev guide
