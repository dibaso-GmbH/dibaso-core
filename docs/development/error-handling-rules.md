# Error Handling Rules

This document defines the mandatory error handling conventions for **all**
contributors — human and AI agent alike.  The rules apply to every Python
module under `apps/` and `libs/`.

---

## 1. Always use `AppError` with error codes

**Never** raise `HTTPException`, bare `ValueError`, or bare `RuntimeError`
for conditions that can reach an API consumer.

```python
# ✅ Correct
from dibaso_common.errors import AppError

raise AppError("WF_RUN_NOT_FOUND")
raise AppError("DB_NOT_READY")
raise AppError("WF_INVALID_DEFINITION", meta={"detail": str(e)})

# ❌ Wrong — will be rejected in review
raise HTTPException(status_code=404, detail="Run not found")
raise ValueError("Workflow definition must be a YAML mapping")
raise RuntimeError("DB not ready")
```

The only acceptable exceptions to this rule are:

* **Startup/config validation** (`__post_init__`, guardrail checks that
  crash the process intentionally) — these may remain `ValueError` or
  `RuntimeError` because they fire before the HTTP server is up.
* **Pure-library invariants** that represent programming bugs (e.g.
  `assert`, `NotImplementedError`) — these should never be triggered by
  end-user input.


## 2. Every error code must be in the translation catalog

The base files under
`libs/dibaso_common/src/dibaso_common/error_messages/` are the source of
truth for framework-owned and shared cross-extension error codes.
Extension/domain packages own removable runtime error messages through
startup contributors.

When you add a new framework-owned error code:

1. Add the English message in `en.json` **first**.
2. Add the German message in `de.json` in the same change.
3. Use `{placeholder}` in the template for dynamic values
   (e.g. `"Task not found or not in {state} state."`).
4. Pass dynamic values via the `meta` dict —
   `AppError("WF_TASK_NOT_FOUND", meta={"state": "WAITING_APPROVAL"})`.

When `message` is omitted, `AppError.__post_init__` auto-resolves it
from the catalog using the `meta` dict as template parameters.

When the code belongs to an installable extension/domain package, keep
the code stable but register its message catalog at startup instead of
adding removable messages to the base files:

```python
from dibaso_common.error_messages import register_messages

register_messages(
  owner="customer_extension",
  locale="en",
  messages={"CUSTOMER_RULE_FAILED": "Customer rule failed."},
)
```

Duplicate codes with conflicting templates raise `ValueError` during
startup. During compatibility migrations, registering the same template
as the base catalog is allowed; adding new extension-owned messages to
the base catalog is not.


## 3. Error code naming conventions

Codes follow the pattern `DOMAIN_DESCRIPTION` in UPPER_SNAKE_CASE.

| Domain prefix   | Scope                              |
| --------------- | ---------------------------------- |
| `AUTH_`         | Authentication & authorization     |
| `DB_`           | Database / connection pool         |
| `WF_`           | Workflow engine                    |
| `COMP_`         | Composition / extensions           |
| `QC_`           | Query catalog                      |
| `EC_`           | Enterprise Core boundary           |
| `AI_`           | AI runtime                         |
| `WEB_PUSH_`     | Web push notifications             |
| `HITL_`         | Human-in-the-loop                  |
| `MASTER_DATA_`  | Master data / MDM                  |
| `MCP_`          | MCP server tool results            |
| `COMP_`         | Composition / bundles              |
| `CONFIG_`       | Configuration / startup            |
| `SERVICE_`      | Service availability               |
| `VALIDATION_`   | Generic input validation           |
| `INTERNAL_`     | Internal / unexpected errors       |

Suffix conventions (these drive HTTP status code mapping):

| Suffix              | HTTP status |
| ------------------- | ----------- |
| `_NOT_FOUND`        | 404         |
| `_CONFLICT`         | 409         |
| `_ALREADY_RESOLVED` | 409         |
| `_UNAVAILABLE`      | 503         |
| `_NOT_READY`        | 503         |
| `_NOT_CONFIGURED`   | 503         |
| `_NOT_INITIALIZED`  | 503         |
| `_TIMEOUT`          | 504         |
| `_WRONG_TENANT`     | 403         |
| `_DENIED`           | 403         |
| `_FORBIDDEN`        | 403         |
| `AUTH_*` (default)  | 401         |
| `INTERNAL_*`        | 500         |
| (everything else)   | 400         |


## 4. MCP tool results

MCP tools return dicts instead of raising exceptions.  Include both the
code and the resolved message:

```python
from dibaso_common.error_messages import resolve_message

return {
    'error_code': 'MCP_QUERY_EMPTY',
    'error': resolve_message('MCP_QUERY_EMPTY'),
}
```


## 5. Translation / i18n readiness

The `en.json` catalog is the English baseline for framework-owned
messages. Future locales will be added as `de.json`, `fr.json`, etc. in
the same directory. Extension contributors must provide the same locale
coverage expected by the runtime they participate in.

* Keep messages **neutral and professional** — no slang, humor, or blame.
* Use `{placeholder}` for dynamic parts.  Do **not** embed dynamic data
  directly in the message string.
* The `resolve_message(code, locale, **kwargs)` function handles template
  interpolation.


## 6. Structured error response

All `AppError` exceptions are caught by the global `app_error_handler`
and rendered as:

```json
{
  "error": {
    "code": "WF_RUN_NOT_FOUND",
    "message": "Workflow run not found.",
    "meta": {},
    "request_id": "...",
    "trace_id": "..."
  }
}
```

The `meta` dict is redacted before serialization.  Never put secrets or
PII in error messages.


## 7. Pull request checklist addition

Before merging, verify:

- [ ] No `raise HTTPException(...)` outside startup/mock code
- [ ] Every new error code exists in `en.json`
- [ ] Framework-owned codes exist in both `en.json` and `de.json`
- [ ] Extension-owned codes are registered by the owning extension, not
  added to the shared base catalog
- [ ] `meta` dict used for dynamic message parts (no f-string messages)
- [ ] Status code mapping is correct (check suffix conventions above)
