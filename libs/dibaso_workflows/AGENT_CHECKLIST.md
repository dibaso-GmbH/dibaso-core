# AGENT_CHECKLIST — dibaso_workflows

**Audience:** AI coding agents
**Last reviewed:** 2026-04-15

## Purpose

Guard rails and mandatory checks for changes to `dibaso_workflows` — the shared workflow library providing contracts, compiler, runtime, scheduler, executors, and collaboration notification integration.

## Before making changes
- [ ] Read `libs/dibaso_workflows/README.md`
- [ ] Read `_devel/archive/dibaso_business_workflow_collaboration_plan.yaml` (archived plan)
- [ ] Understand the status machine (WorkflowRunStatus 9 states, TaskStatus 11 states)
- [ ] Understand the notification rule: all notifications flow through `collab.notification_event` → `notification_inbox` → job_worker delivery. **No direct push/email.**
- [ ] Understand the immutability rule: `biz_workflow_definition.definition_yaml` and `definition_hash` are INSERT-ONLY
- [ ] Understand the append-only rule: never DELETE from `biz_run_event` or `biz_task_attempt`
- [ ] Understand the CEL rule: use `cel-python` for gateway conditions; **never** use `eval()` or `exec()`

## After making changes
- [ ] Run `pytest tests/unit -k workflow -v`
- [ ] Verify imports: `.venv/bin/python -c "import dibaso_workflows"`
- [ ] Check no direct push/email logic in workflow code
- [ ] Regenerate indexes if README or AGENT_CHECKLIST changed

## Cross-cutting rules (apply to all Python components)
- **Error handling:** Use `AppError("ERROR_CODE")` — never `HTTPException`. Codes must exist in both `en.json` and `de.json`. See `docs/development/error-handling-rules.md`.
  - **Meta key collision rule:** never use `code` as a meta key — it collides with `resolve_message(code, **meta)`. Prefer names like `provider_code`, `error_code`.
- **Localisation:** Use `dibaso_common.locale.formatters` for user-facing dates, numbers, currency — never raw `.isoformat()` or `str()`. See `docs/development/localisation.md`.
- **AI runtime:** All LLM calls in workflow executors MUST go through `dibaso_ai_runtime.AIRuntimeService`. Never import `httpx` or the OpenAI SDK directly inside `libs/dibaso_workflows/`. AI tasks MUST honor `AITaskBudget`; structured outputs MUST be validated before they can mutate business state.
- **CI:** All PRs must pass required checks. See `docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md` for the check mapping.

## Related docs
- `libs/dibaso_workflows/README.md`
- `_devel/archive/dibaso_business_workflow_collaboration_plan.yaml`
- `_devel/archive/dibaso_business_workflow_execution.yaml`
- `docs/architecture/business_workflows.md`
- `docs/development/error-handling-rules.md`
- `docs/development/localisation.md`
- `AGENT_CHECKLIST_INDEX.md`
