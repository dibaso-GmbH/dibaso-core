# Platform overview & how to work in this repo

> **Audience:** AI agents and contributors | **Last reviewed:** 2026-11-25
>
> Rules live in [AGENTS.md](../../AGENTS.md); this file is on-demand reference.

## What this repo is
On-prem-first framework for business systems that change themselves safely under rules. **North-star invariant: LLMs propose; deterministic gates or a human decide.** It applies in two places:
1. The **product**: AI-authored extensions and agentic workflow steps can only take effect through deterministic platform gates.
2. **You** (the agent working in this repo): the repo has its own agent-guidance system (skills, checklists, lessons log, skill registry). Use it.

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
The composition root (`apps/*/main.py`) is the **only** place that may wire `dibaso_examples` into the runtime. `import-linter` enforces this.

## Agentic capabilities of the platform
Read the matching rule file before changing anything that involves an LLM, a tool call, or an agent-authored artifact:

| Capability | Rules (full detail) |
|---|---|
| 1. AI runtime (`libs/dibaso_ai_runtime`) | `.github/instructions/ai-runtime-agentic.instructions.md` |
| 2. Agentic workflow steps (`ai_step`, `agent_tool`, tool registry, `web.*`, `shell.run`) | `.github/instructions/ai-runtime-agentic.instructions.md`, `workflow-engine.instructions.md` |
| 3. MCP server (`apps/mcp_server`, 12 tools, approval gate) | `.github/instructions/mcp-server.instructions.md` |
| 4. Agent-authored extension pipeline (`libs/dibaso_composition`) | `.github/instructions/extensions.instructions.md` |
| 5. agent_api (port 8020) | `.github/instructions/ai-runtime-agentic.instructions.md` |

## How to work in this repo (agent-guidance system)

**Before a non-trivial task:**
1. For unfamiliar areas, check the top of `LESSONS_LEARNED.md` for warnings and address them explicitly.
2. To locate code, read `scripts/skill_extractor/extracted_skills/component_catalog.yaml` before scanning broadly. `resource_catalog.yaml` ranks the authoritative docs. `PROJECT_MAP.md` is an AST index of every Python module.
3. Read the target component's `README.md` **and** `AGENT_CHECKLIST.md`. All of them are indexed in `AGENT_CHECKLIST_INDEX.md`.
4. If the task matches a skill or checklist below, follow it.

**Skills** (`docs/agents/skills/`):

| When you touch… | Read |
|---|---|
| LLM tool calls, `agent_tool`, web/shell tools | `agentic_workflow_pattern.md` |
| `libs/dibaso_workflows` or workflow callers | `workflow_engine_pattern.md` |
| Registering an entity in the generic UI runtime | `entity_ui_runtime_pattern.md` |
| Any user-facing string in `ui_shell` / `packages/*` | `frontend_i18n_pattern.md` |
| Any UI bug or "it renders" claim | `ui_rendering_verification.md` |
| Rust / PyO3 hot paths | `rust_bindings_pattern.md` |
| Every session | `lessons_learned_discipline.md` |

**Task checklists** (`docs/agents/checklists/*.yaml`): `add_field`, `add_view_component`, `add_action_workflow`, `add_bank_account_extension`, `compose_bundle`, `collaboration_foundation`, `skill_registry_generation`. Example prompts for agent-driven extension work are in `docs/agents/examples/`.

**After the task:**
- Regenerate whichever generated artifacts you affected (gates table in `docs/agents/COMMANDS.md`), per `AGENT_TEST_MODE`.
- If you found a non-trivial AI error (wrong placement, a hallucinated schema, a broken invariant, contradicting an earlier iteration, pattern transfer from a different stack), **prepend** an entry to `LESSONS_LEARNED.md` using its schema: what was wrong, why it happened, impact if shipped, what will be done better next time, and the repo guardrail that now enforces it (or a `TODO #NNNN`). The file is append-only: never edit or delete past entries.
- Do not claim UI behaviour without DOM or screenshot evidence. If you have none, say: "I have not observed the rendered DOM. Verification is incomplete."

**Sources of truth when docs disagree:** code > `ROADMAP.md` (status) > component README > other docs. `docs/_archive/` and `_devel/archive/` are historical only. Do not use them unless asked.

**Planning:** new execution plans go in `_devel/NNN_slug.yaml`. Use a unique prefix that is not already used in the archive. Valid `status:` values are `PROPOSED|OPEN|IN_PROGRESS|DONE|SUPERSEDED`. `parent_plan:` / `supersedes:` must point to existing files. YAML only at the top of `_devel/`. Move finished plans to `_devel/archive/` (enforced by `scripts/check_devel_plans.py`).
