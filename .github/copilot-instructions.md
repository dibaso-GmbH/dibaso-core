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

## AI runtime

- All LLM calls **must** go through
  `dibaso_ai_runtime.AIRuntimeService` — never raw `httpx`, `openai`,
  or other SDKs in caller code (especially in `libs/dibaso_workflows/`,
  `apps/agent_api/`, `apps/mcp_server/`).
- Workflow AI tasks (`task_kind: ai_step`) **must** declare an
  `ai_budget` (`max_tokens`, `deadline_ms`, `max_repair_attempts`,
  `temperature`) and, when the output is consumed by deterministic
  downstream code, a JSON-Schema `output_schema`.
- Structured LLM outputs **must** be validated before they may mutate
  business state. Provider failures map to `WF_AI_PROVIDER_FAILED`;
  schema-repair exhaustion to `WF_AI_OUTPUT_INVALID`.
- **Never** name an `AppError` meta key `code` — it collides with
  `resolve_message(code, **meta)`. Use `provider_code`, `error_code`,
  etc.
- The on-prem vLLM endpoint is configured via
  `DIBASO_AI_PROVIDER_ALIAS=vllm_remote` plus `DIBASO_AI_BASE_URL` /
  `DIBASO_AI_MODEL_ALIAS` / `DIBASO_AI_API_KEY`. Live integration tests
  are gated by `DIBASO_AI_LIVE=1` and skipped otherwise.

## Lessons learned

- This repo maintains an append-only `LESSONS_LEARNED.md` at the root.
- Whenever a non-trivial AI error is identified during a session
  (wrong architectural placement, hallucinated schema, contradiction
  across iterations, wrong invariant, pattern transfer from a
  different stack, etc.), you **must** add an entry to
  `LESSONS_LEARNED.md` before the session ends.
- Entries follow the schema in
  [docs/agents/skills/lessons_learned_discipline.md](../docs/agents/skills/lessons_learned_discipline.md):
  what was wrong, why it happened, impact if shipped, what will be
  done better next time, and a link to the repo guardrail that now
  enforces the rule (or a `TODO #NNNN` note if not yet implemented).
- At the start of any non-trivial planning task, scan recent entries
  for warnings relevant to your area, and address them explicitly.
- The file is append-only — never delete or rewrite past entries.

## Generic entity UI runtime

- The framework-level entity UI runtime (registry, router, prefs,
  default card view, captcha, alias mapping) lives in
  `libs/dibaso_ui_runtime`. **Never** add generic UI runtime code to
  `libs/dibaso_examples` — that package is reserved for example
  domain plugins (e.g. customer).
- Per-user view preferences use sparse-override storage. Reset uses
  `DELETE /v1/ui/preferences/{entity}/{view_key}`. Empty payload is
  **not** a reset sentinel.
- PK rename and business-key rename mutate only relational child rows
  discovered from `pg_constraint`. Append-only history
  (`audit.event_log`, `collab.notification_event`) is **never**
  rewritten — use `ui.entity_identifier_alias` for old-id resolution.
- Authorization is per-operation via `EntityPolicy.authorize_*`
  methods, not a single role string.
- Optimistic concurrency uses `_etag = SHA-256(canonical JSON of full
  record)` everywhere. No timestamp etags.
- See [_devel/021_execution_plan.yaml](../_devel/021_execution_plan.yaml)
  for the execution baseline and
  [docs/agents/skills/entity_ui_runtime_pattern.md](../docs/agents/skills/entity_ui_runtime_pattern.md)
  once it lands.

## UI rendering verification

- A UI bug is a **pixel / DOM** bug. Counting rows in Postgres or in
  the API JSON response, or getting HTTP 200 on the route, does
  **not** prove the page rendered. Do not declare "no rendering
  bug", "looks fine", or "renders correctly" without observing the
  rendered DOM or a screenshot.
- When the user reports a UI issue (empty grid, missing column,
  wrong layout, blank page): hit the live page at
  `http://127.0.0.1:4173/<route>`, capture a DOM-level assertion
  (e.g. `.ag-center-cols-container .ag-row` count, `.dibaso-grid`
  `clientHeight > 0`) or a screenshot **before** looking at the
  data layer.
- If you cannot run a DOM-level check in the current environment,
  say *"I have not observed the rendered DOM. Verification is
  incomplete."* and stop. Do not substitute upstream evidence.
- Cap retries at one. If the first verification did not satisfy the
  user, the second iteration MUST change the probe (DOM query →
  screenshot → ask the user). Re-running the same DB/API probe and
  re-declaring fixed is forbidden — this exact failure has happened
  and is logged in [LESSONS_LEARNED.md](../LESSONS_LEARNED.md).
- Full protocol, banned phrases and evidence-capture conventions:
  [docs/agents/skills/ui_rendering_verification.md](../docs/agents/skills/ui_rendering_verification.md).

## Code style

- Keep changes small and reviewable.
- Prefer deterministic behavior over clever behavior.
- Add/update tests where appropriate.
