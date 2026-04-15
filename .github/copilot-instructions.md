# Copilot Instructions — dibaso-core

These instructions apply automatically to all Copilot interactions in
this repository.

## Error handling

- **Never** use `raise HTTPException(...)` — always use
  `raise AppError("ERROR_CODE")` from `dibaso_common.errors`.
- Every error code **must** exist in
  `libs/dibaso_common/src/dibaso_common/error_messages/en.json`
  **and** `de.json`.
- Pass dynamic values via the `meta` dict, not via f-string messages.
- For MCP tool error returns, include both `error_code` and `error` keys
  using `resolve_message()`.
- See `docs/development/error-handling-rules.md` for the full
  specification including code naming conventions and HTTP status mapping.

## Localisation

- Use `dibaso_common.locale.formatters` for dates, numbers, and
  currency — never raw `.isoformat()` or `str(amount)` in user-facing
  output.
- The request locale is available via `ctx.locale` on `SecurityContext`.
- When adding error codes, add translations to **both** `en.json` and
  `de.json`.
- See `docs/development/localisation.md` for full documentation.

## Python environment

- All scripts must use `.venv/bin/python3`, never bare `python`.
- Test runner: `.venv/bin/python -m pytest` (not `.venv/bin/pytest`).

## Security

- Never use `eval()` or `exec()` — use `cel-python` for expression
  evaluation.
- All notifications flow through `collab.notification_event` → inbox →
  job_worker delivery.
- RLS and auth invariants must be preserved in every DB query.

## Code style

- Keep changes small and reviewable.
- Prefer deterministic behavior over clever behavior.
- Add/update tests where appropriate.
