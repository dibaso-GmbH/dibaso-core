---
applyTo: "apps/**/*.py,libs/**/*.py,libs/dibaso_common/src/dibaso_common/error_messages/**"
---
# Errors & localisation (backend)

- `raise AppError("ERROR_CODE")` from `dibaso_common.errors`, never `raise HTTPException(...)`.
- Every code exists in `libs/dibaso_common/src/dibaso_common/error_messages/en.json` **and** `de.json`.
- Dynamic values go in the `meta` dict, never in f-string messages. Never name a meta key `code` (collides with `resolve_message(code, **meta)`); use `provider_code`, `error_code`, …
- MCP tool errors return `error_code` + `error` via `resolve_message()` (see `mcp-server.instructions.md`).
- User-facing dates, numbers, currency via `dibaso_common.locale.formatters`, never raw `.isoformat()` or `str(amount)`. The request locale is `ctx.locale` on `SecurityContext`.
- Specs: `docs/development/error-handling-rules.md` (naming, HTTP status mapping), `docs/development/localisation.md`. Frontend: `frontend-i18n.instructions.md`.
