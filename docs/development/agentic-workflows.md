# Agentic workflows

> Status: shipped (plan 170, phases H0–H4).

The native workflow engine (`libs/dibaso_workflows`) supports **agentic** task
steps: an LLM that can call tools in a bounded loop, propose actions, and feed
results back into its own reasoning — without ever escaping the platform's
safety, audit, and determinism invariants.

The governing rule is **"the LLM proposes; a deterministic gate or a human
decides."** No agent step may perform a mutating or irreversible action inline.

## Building blocks

| Layer | Where | What |
| --- | --- | --- |
| AI tool contract | `libs/dibaso_ai_runtime` | `AIToolSpec`, `AIToolCall`, `AIChatRequest.tools/tool_choice`, `AIChatResponse.tool_calls/finish_reason`, `role='tool'` messages. |
| `agent_tool` executor | `libs/dibaso_workflows/executors/agent_tool.py` | Bounded tool-calling loop. Reads `ai_budget` + `tool_budget`. |
| Tool registry | `libs/dibaso_workflows/executors/tool_registry.py` | `register_agent_tool` / `get_agent_tool` / `invoke_agent_tool`. Validates args + outputs against JSON Schema. |
| Read-only web tools | `libs/dibaso_composition/agent_web_tools.py` | `web.search`, `web.fetch` — egress-allowlisted. |
| Sandboxed shell | `libs/dibaso_composition/sandbox/` | `shell.run` — argv-allowlisted, gVisor-gated Docker. |

All LLM calls go through `dibaso_ai_runtime.AIRuntimeService` — never raw `httpx`
or an SDK in caller code. All agentic IO lives in the executor/registry layer;
the deterministic zone (`runtime.py`, `compiler.py`, `replayer.py`,
`contracts/engine.py`) is untouched.

## The `agent_tool` task kind

An `agent_tool` node declares two budgets:

```yaml
- node_type: task
  node_key: research
  task_kind: agent_tool
  actor_kind: AGENT
  ai_budget:        # LLM side
    max_tokens: 512
    deadline_ms: 90000
  tool_budget:      # tool-calling loop
    max_tool_calls: 6
    max_wall_ms: 60000
    allowed_tools: [web.search, web.fetch]
  output_schema:    # validated before re-entering business state
    name: ResearchSummary
    json_schema: { ... }
```

The executor loop:

1. calls the model with only the **allowlisted** tool specs (small surface →
   better model accuracy);
2. if the model returns `tool_calls`, each call is resolved from the registry,
   checked against `allowed_tools`, its arguments validated, executed, and its
   result validated and fed back as a `role='tool'` message;
3. repeats until the model returns content or a budget bound is hit.

The loop **fails closed** on `max_tool_calls` / `max_wall_ms`
(`WF_AGENT_TOOL_BUDGET_EXCEEDED`). The full tool trace (tool name + input hash +
output hash + decision) is persisted in `output_json` for audit and replay.

## Capability scopes

Every tool declares a `capability`:

- `read_only` — may run inline (e.g. `web.search`, `web.fetch`).
- `mutating` — **cannot run inline**. If the model requests one, the executor
  fails closed (`WF_AGENT_TOOL_NOT_ALLOWED`, reason `requires_human_approval`).
  Mutating actions belong AFTER a `human_form` approval gate or in a
  deterministic `system_step`.

## Egress allowlist

`web.search` / `web.fetch` reuse the **same** per-tenant egress allowlist that
gates extension MCP egress. A host not on the allowlist fails with
`WF_AGENT_EGRESS_FORBIDDEN` (the agentic mirror of `EXT_MCP_EGRESS_FORBIDDEN`).

## The shell sandbox (`shell.run`)

Untrusted AI-generated commands **never** run as raw host shell access and
**never** run in-process in the job_worker. `shell.run`:

- accepts only commands on a **fixed argv allowlist**
  (`WF_AGENT_SHELL_COMMAND_NOT_ALLOWED` otherwise);
- executes **argv only** — never a shell string, no `shell=True`, no string
  interpolation, so `; rm -rf` / `$(...)` are inert;
- runs inside an **ephemeral gVisor-gated Docker container** (see the H3
  architecture in `_devel/archive/170_extension_approval_via_workflow_engine.yaml` and
  the runsc provisioning note in `docs/operations`).

The container is locked down: `runtime='runsc'`, `network_disabled=True`,
read-only root FS, a single writable tmp mount, `cap_drop=['ALL']`,
`no-new-privileges`, non-root user, and CPU/mem/PID caps. If the `runsc`
runtime is not registered, `shell.run` **fails closed**
(`WF_AGENT_SHELL_SANDBOX_FAILED`) — it never falls back to the host `runc`
runtime. Commands that exceed the wall budget raise `WF_AGENT_SHELL_TIMEOUT` and
the container is torn down in a `finally` block. `shell.run` defaults to
`capability='mutating'` + `requires_human_approval=True`.

## Determinism & replay

`agent_tool` and `shell.run` are non-deterministic. They run in the executor
("activity") boundary: one task = one executor call, and the captured result is
persisted so retries/replays read the recorded output rather than re-running.
Downstream gateway CEL reads only the **validated final output**, never raw LLM
text.

## See also

- Skill: [docs/agents/skills/agentic_workflow_pattern.md](../agents/skills/agentic_workflow_pattern.md)
- Engine skill: [docs/agents/skills/workflow_engine_pattern.md](../agents/skills/workflow_engine_pattern.md)
- Example: `examples/workflows/agentic_research.yaml`
