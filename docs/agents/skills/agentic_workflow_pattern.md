# Skill: Agentic workflow pattern

Use this skill when adding or modifying **agentic** behaviour in the native
workflow engine — `agent_tool` steps, the tool registry, agent tools (web,
shell), or anything where an LLM calls tools.

## Hard invariants (do not violate)

1. **Deterministic zone is untouched.** All agentic IO lives in
   `executors/` + the tool registry. Never import `httpx`/`random`/`socket`,
   call `datetime.now()`/`uuid.uuid4()`, or do IO from `runtime.py`,
   `compiler.py`, `replayer.py`, `contracts/engine.py`. Verify with
   `from dibaso_workflows._sandbox_check import scan_deterministic_zone;
   scan_deterministic_zone()` → must be `[]`.
2. **LLM proposes, a deterministic gate or human decides.** Any mutating /
   irreversible action goes AFTER a `human_form` approval gate or in a
   deterministic `system_step`. Mutating tools cannot run inline — fail closed.
3. **All LLM calls go through `AIRuntimeService`.** Never raw `httpx`/`openai`.
4. **Every agent step is budget-bounded and fails closed** on budget
   exhaustion (`WF_AGENT_TOOL_BUDGET_EXCEEDED`).
5. **Tools are capability-scoped + allowlisted.** Validate args against
   `input_schema` and outputs against `output_schema` before they re-enter
   model context or business state.
6. **Web egress reuses the extension MCP allowlist** (`WF_AGENT_EGRESS_FORBIDDEN`).
   **Shell is sandboxed argv-only, never raw host** (gVisor `runsc`,
   fail-closed if absent — no `runc` fallback).

## Adding a new agent tool

1. Define a `ToolSpec` (name, `input_schema`, `output_schema`, `capability`,
   `requires_human_approval`) and an `async def handler(*, arguments,
   tenant_id, ctx, pool) -> dict`.
2. `register_agent_tool(spec, handler)` at worker startup
   (`apps/job_worker/main.py`), next to the system_step + web tool registration.
3. Read-only + side-effect-free → `capability="read_only"`. Anything that
   writes/posts/touches external systems → `capability="mutating"` +
   `requires_human_approval=True`.
4. Add the tool name to the workflow's `tool_budget.allowed_tools` to expose it.

## Adding a new `task_kind`

`agent_tool` is supported. If you add another kind: add it to
`NATIVE_SUPPORTED_TASK_KINDS` (compiler.py) AND an executor in `executors/`
AND register it in `executors/__init__.py::_REGISTRY`.

## Error codes (already wired — en/de + `_EXPLICIT`)

| Code | HTTP | Meaning |
| --- | --- | --- |
| `WF_AGENT_TOOL_BUDGET_EXCEEDED` | 422 | tool-call / wall budget hit |
| `WF_AGENT_TOOL_NOT_ALLOWED` | 403 | tool not in allowlist / requires approval |
| `WF_AGENT_OUTPUT_INVALID` | 422 | final/tool output failed schema |
| `WF_AGENT_EGRESS_FORBIDDEN` | 403 | host not on tenant egress allowlist |
| `WF_AGENT_SHELL_COMMAND_NOT_ALLOWED` | 403 | command not on argv allowlist |
| `WF_AGENT_SHELL_SANDBOX_FAILED` | 500 | Docker/runsc unavailable (fail closed) |
| `WF_AGENT_SHELL_TIMEOUT` | 504 | command exceeded wall/CPU budget |

New codes: add to BOTH `error_messages/en.json` and `de.json`; non-default HTTP
in `errors._EXPLICIT`; never name a meta key `code`.

## Testing without infra

- Use the vLLM mock `tool_call` / `tool_loop_forever` modes
  (`dibaso_testkit.vllm_openai_mock`) to drive the loop offline.
- For the shell sandbox, inject `FakeSandboxRunner`
  (`dibaso_composition.sandbox`) — assert the locked-down `SandboxRunSpec`
  (`runtime='runsc'`, `network_disabled`, `read_only`, `cap_drop=('ALL',)`,
  `no-new-privileges`, non-root, CPU/mem/PID caps). The real Docker runner and
  gVisor are NOT exercised in unit/contract tests.

## Reference

- Doc: [docs/development/agentic-workflows.md](../../development/agentic-workflows.md)
- Plan: `_devel/archive/170_extension_approval_via_workflow_engine.yaml` (phases H0–H4)
- Example: `examples/workflows/agentic_research.yaml`
