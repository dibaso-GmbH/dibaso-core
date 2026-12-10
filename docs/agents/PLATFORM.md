# Platform overview & how to work here

> **Audience:** AI agents and contributors | **Last reviewed:** 2026-12-09
>
> Rules: [AGENTS.md](../../AGENTS.md). This file is on-demand reference.

On-prem-first framework for business systems that change themselves safely under rules. North star, measure and status: [README.md](../../README.md#north-star). **Working invariant: LLMs propose; deterministic gates or a human decide** — in the **product** (AI-authored extensions and agentic workflow steps take effect only through deterministic platform gates) and for **you**: use the repo's guidance system (skills, checklists, lessons log, skill registry).

## Layout
```
apps/      one Docker image each: core_api (deterministic truth, Alembic), agent_api,
           mcp_server, job_worker (workflow executors + agent tools), ui_shell (SvelteKit),
           enterprise_core_gateway, edge_gateway, mocks/
libs/      dibaso_common (errors, locale, security ctx, observability), dibaso_ai_runtime,
           dibaso_workflows, dibaso_composition (extensions, admission, preview, capsules,
           sandbox), dibaso_ui_runtime, dibaso_collaboration, dibaso_query_*,
           dibaso_examples (example domain plugins only), dibaso_testkit, dibaso_rust_bindings
crates/    dibaso_rust_core (PyO3 hot paths)
policy/    extension_admission/admission.rego (OPA)
examples/  extension packages + examples/workflows/*.yaml
_devel/    execution plans (YAML, numbered; finished ones move to _devel/archive/)
```
Only the composition root (`apps/*/main.py`) wires `dibaso_examples` into the runtime (`import-linter`).

## Agentic capabilities
Read the matching rule file before touching anything with an LLM, a tool call, or an agent-authored artifact.

| Capability | Rules |
|---|---|
| AI runtime; agentic workflow steps (`ai_step`, `agent_tool`, tool registry, `web.*`, `shell.run`); agent_api (8020) | `.github/instructions/ai-runtime-agentic.instructions.md` (+ `workflow-engine`) |
| MCP server (12 tools, approval gate) | `.github/instructions/mcp-server.instructions.md` |
| Agent-authored extension pipeline (`libs/dibaso_composition`) | `.github/instructions/extensions.instructions.md` |

## Working in this repo
**Before a non-trivial task**
1. Unfamiliar area: check the top of `LESSONS_LEARNED.md` and address its warnings.
2. Locate code via `scripts/skill_extractor/extracted_skills/component_catalog.yaml` before scanning broadly; `resource_catalog.yaml` ranks authoritative docs; `PROJECT_MAP.md` indexes every Python module.
3. Read the component's `README.md` **and** `AGENT_CHECKLIST.md` (index: `AGENT_CHECKLIST_INDEX.md`).
4. Follow a matching skill or checklist.

**Skills** (`docs/agents/skills/`)

| Touching | Read |
|---|---|
| LLM tool calls, `agent_tool`, web/shell tools | `agentic_workflow_pattern.md` |
| `libs/dibaso_workflows` or its callers; designing a process, gate, approval or a test of one | `workflow_engine_pattern.md` |
| An entity in the generic UI runtime | `entity_ui_runtime_pattern.md` |
| User-facing strings in `ui_shell` / `packages/*` | `frontend_i18n_pattern.md` |
| A UI bug or "it renders" claim | `ui_rendering_verification.md` |
| Rust / PyO3 hot paths | `rust_bindings_pattern.md` |
| Any code change | `senior_minimal_code.md` |
| Every session | `lessons_learned_discipline.md` |

**Checklists** (`docs/agents/checklists/*.yaml`): `add_field`, `add_view_component`, `add_action_workflow`, `add_bank_account_extension`, `compose_bundle`, `collaboration_foundation`, `skill_registry_generation`. Example prompts: `docs/agents/examples/`.

**After the task**
- Regenerate affected artifacts (gates in `docs/agents/COMMANDS.md`), per `AGENT_TEST_MODE`.
- Non-trivial AI error (wrong placement, hallucinated schema, broken invariant, contradicting an earlier iteration, pattern transfer from a different stack): **prepend** a `LESSONS_LEARNED.md` entry — what was wrong, why, impact if shipped, what to do better, the guardrail that now enforces it (or `TODO #NNNN`). Never edit or delete past entries.
- No UI claim without DOM or screenshot evidence; otherwise say "I have not observed the rendered DOM. Verification is incomplete."

**Truth order:** code > `ROADMAP.md` (status) > component README > other docs. `docs/_archive/` and `_devel/archive/` are history; use them only when asked.

**Planning:** `_devel/NNN_slug.yaml`, prefix unused in the archive too; `status:` one of `PROPOSED|OPEN|IN_PROGRESS|DONE|SUPERSEDED`; `parent_plan:` / `supersedes:` must point to existing files; YAML only at the top of `_devel/`; finished plans move to `_devel/archive/` (`scripts/check_devel_plans.py`).
