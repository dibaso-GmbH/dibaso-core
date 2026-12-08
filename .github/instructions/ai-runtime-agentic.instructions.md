---
applyTo: "libs/dibaso_ai_runtime/**,libs/dibaso_workflows/src/dibaso_workflows/executors/**,apps/agent_api/**,apps/job_worker/**,libs/dibaso_composition/src/dibaso_composition/agent_web_tools.py,libs/dibaso_composition/src/dibaso_composition/sandbox/**,libs/dibaso_composition/src/dibaso_composition/authoring/**,examples/workflows/**"
---
# AI runtime & agentic workflows

## AI runtime (`libs/dibaso_ai_runtime`)
- Every LLM call goes through `dibaso_ai_runtime.AIRuntimeService` (provider abstraction, retry, deadline, circuit breaker, fallback, streaming). Never raw `httpx`, `openai` or other SDKs in callers, especially `libs/dibaso_workflows/`, `apps/agent_api/`, `apps/mcp_server/`. `tests/lint/test_authoring_no_raw_provider.py` enforces this for authoring code.
- Tool-calling contract: `AIToolSpec`, `AIToolCall`, `AIChatRequest.tools/tool_choice`, `AIChatResponse.tool_calls/finish_reason`.
- Offline: `dibaso_testkit.vllm_openai_mock`, OpenAI-compatible, with modes incl. `tool_call` and `tool_loop_forever`.
- On-prem vLLM: `DIBASO_AI_PROVIDER_ALIAS=vllm_remote` + `DIBASO_AI_BASE_URL` / `DIBASO_AI_MODEL_ALIAS` / `DIBASO_AI_API_KEY`. Live integration tests need `DIBASO_AI_LIVE=1`, otherwise they skip.

## Workflow AI steps
- `NATIVE_SUPPORTED_TASK_KINDS` (`compiler.py`): `human_form`, `ai_step`, `system_step`, `robot_call`, `agent_tool`.
- `ai_step` makes a single LLM call. It **must** declare an `ai_budget` (`max_tokens`, `deadline_ms`, `max_repair_attempts`, `temperature`) and, when deterministic downstream code consumes the output, a JSON-Schema `output_schema`. Structured output is validated before it may mutate business state: provider failure → `WF_AI_PROVIDER_FAILED`, schema-repair exhaustion → `WF_AI_OUTPUT_INVALID`.
- `agent_tool` (`executors/agent_tool.py`) is a bounded tool-calling loop with an `ai_budget` and a `tool_budget` (`max_tool_calls`, `max_wall_ms`, `allowed_tools`). It fails closed with `WF_AGENT_TOOL_BUDGET_EXCEEDED`; the full tool trace is persisted for audit and replay.
- Tool registry (`executors/tool_registry.py`): `register_agent_tool(spec, handler)`; arguments and outputs are JSON-Schema validated. `capability="read_only"` tools may run inline; `capability="mutating"` tools **never** run inline, only after a `human_form` approval gate or in a `system_step`.
- Built-in tools, registered at worker startup in `apps/job_worker/src/job_worker/main.py`: `web.search` and `web.fetch` (`dibaso_composition.agent_web_tools`) use the per-tenant egress allowlist (`WF_AGENT_EGRESS_FORBIDDEN`). `shell.run` (`dibaso_composition.sandbox`) runs allowlisted argv only, in an ephemeral gVisor `runsc` container (no network, read-only root filesystem, `cap_drop=ALL`); it defaults to mutating with approval required and **never falls back to `runc`**.
- Examples: `examples/workflows/agentic_research.yaml`, `ai_extract_company_facts.yaml`. Skill: `docs/agents/skills/agentic_workflow_pattern.md`. Doc: `docs/development/agentic-workflows.md`.

## agent_api (port 8020)
Prompt → preview → HITL demos: the `dibaso_examples` extension previews and `master_data_chat.py` (mounted by `agent_api.main`), `ai_runtime_demo.py`. `/v1/ai/demo/*` is gated by `DIBASO_ENABLE_DEMO_ENDPOINTS`. Authoritative writes are delegated to `core_api`; durable orchestration lives in the native workflow engine, not in agent_api. No LangGraph or other external agent framework.
