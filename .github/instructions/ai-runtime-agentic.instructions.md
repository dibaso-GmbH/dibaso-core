---
applyTo: "libs/dibaso_ai_runtime/**,libs/dibaso_workflows/src/dibaso_workflows/executors/**,apps/agent_api/**,apps/job_worker/**,libs/dibaso_composition/src/dibaso_composition/agent_web_tools.py,libs/dibaso_composition/src/dibaso_composition/sandbox/**,libs/dibaso_composition/src/dibaso_composition/authoring/**,examples/workflows/**"
---
# AI runtime & agentic workflows

## AI runtime (`libs/dibaso_ai_runtime`)
- All LLM calls **must** go through `dibaso_ai_runtime.AIRuntimeService` — never raw `httpx`, `openai`, or other SDKs in caller code (especially in `libs/dibaso_workflows/`, `apps/agent_api/`, `apps/mcp_server/`). It handles provider abstraction, retry, deadline, circuit breaker, fallback, and streaming.
- Tool-calling contract: `AIToolSpec`, `AIToolCall`, `AIChatRequest.tools/tool_choice`, `AIChatResponse.tool_calls/finish_reason`.
- Offline testing: `dibaso_testkit.vllm_openai_mock` provides OpenAI-compatible modes, including `tool_call` and `tool_loop_forever`.
- `tests/lint/test_authoring_no_raw_provider.py` fails on raw provider SDK use in authoring code.
- The on-prem vLLM endpoint is configured via `DIBASO_AI_PROVIDER_ALIAS=vllm_remote` plus `DIBASO_AI_BASE_URL` / `DIBASO_AI_MODEL_ALIAS` / `DIBASO_AI_API_KEY`. Live integration tests are gated by `DIBASO_AI_LIVE=1` and skipped otherwise.

## Workflow AI steps
- Supported `task_kind`s are listed in `NATIVE_SUPPORTED_TASK_KINDS` (`compiler.py`): `human_form`, `ai_step`, `system_step`, `robot_call`, `agent_tool`.
- `ai_step` makes a single LLM call. Workflow AI tasks (`task_kind: ai_step`) **must** declare an `ai_budget` (`max_tokens`, `deadline_ms`, `max_repair_attempts`, `temperature`) and, when the output is consumed by deterministic downstream code, a JSON-Schema `output_schema`.
- Structured LLM outputs **must** be validated before they may mutate business state. Provider failures map to `WF_AI_PROVIDER_FAILED`; schema-repair exhaustion to `WF_AI_OUTPUT_INVALID`.
- `agent_tool` runs a bounded tool-calling loop (`executors/agent_tool.py`). It needs an `ai_budget` and a `tool_budget` (`max_tool_calls`, `max_wall_ms`, `allowed_tools`). It fails closed with `WF_AGENT_TOOL_BUDGET_EXCEEDED`. The full tool trace is persisted for audit and replay.
- Tool registry (`executors/tool_registry.py`): `register_agent_tool(spec, handler)`. Arguments and outputs are JSON-Schema validated.
  - `capability="read_only"` tools may run inline.
  - `capability="mutating"` tools **never** run inline. They must come after a `human_form` approval gate or run in a `system_step`.
- Built-in tools, registered at worker startup in `apps/job_worker/src/job_worker/main.py`:
  - `web.search` and `web.fetch` (`dibaso_composition.agent_web_tools`) use the per-tenant egress allowlist and fail with `WF_AGENT_EGRESS_FORBIDDEN`.
  - `shell.run` (`dibaso_composition.sandbox`) takes argv only from an allowlist. It runs in an ephemeral gVisor `runsc` container with no network, a read-only root filesystem, and `cap_drop=ALL`. It defaults to mutating with approval required, and **never falls back to `runc`**.
- Examples: `examples/workflows/agentic_research.yaml`, `ai_extract_company_facts.yaml`.
- Skill: `docs/agents/skills/agentic_workflow_pattern.md`. Doc: `docs/development/agentic-workflows.md`.

## agent_api (port 8020)
Prompt → preview → HITL demos: the `*_redesign.py` extension previews, `master_data_chat.py`, and `ai_runtime_demo.py`. `/v1/ai/demo/*` is gated by `DIBASO_ENABLE_DEMO_ENDPOINTS`. Authoritative writes are delegated to `core_api`. Durable orchestration lives in the native workflow engine, not in agent_api. No LangGraph or other external agent framework is used.
