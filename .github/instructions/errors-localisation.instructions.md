---
applyTo: "apps/**/*.py,libs/**/*.py,libs/dibaso_common/src/dibaso_common/error_messages/**"
---
# Error handling & localisation (backend)

## Error handling
- **Never** use `raise HTTPException(...)` — always use `raise AppError("ERROR_CODE")` from `dibaso_common.errors`.
- Every error code **must** exist in `libs/dibaso_common/src/dibaso_common/error_messages/en.json` **and** `de.json`.
- Pass dynamic values via the `meta` dict, not via f-string messages.
- **Never** name an `AppError` meta key `code` — it collides with `resolve_message(code, **meta)`. Use `provider_code`, `error_code`, etc.
- For MCP tool error returns, include both `error_code` and `error` keys using `resolve_message()` (see `mcp-server.instructions.md`).
- See `docs/development/error-handling-rules.md` for the full specification including code naming conventions and HTTP status mapping.

## Localisation
- Use `dibaso_common.locale.formatters` for dates, numbers, and currency — never raw `.isoformat()` or `str(amount)` in user-facing output.
- The request locale is available via `ctx.locale` on `SecurityContext`.
- When adding error codes, add translations to **both** `en.json` and `de.json`.
- See `docs/development/localisation.md` for full documentation. Frontend rules: `frontend-i18n.instructions.md`.
