# CLAUDE.md — dibaso-core

On-prem-first framework for business systems that change themselves safely
under rules. **North-star invariant: LLMs propose; deterministic gates or a
human decide.** It applies in two places:

1. The **product**: AI-authored extensions and agentic workflow steps can only
   take effect through deterministic platform gates.
2. **You** (Claude, working in this repo): the repo has its own agent-guidance
   system (skills, checklists, lessons log, skill registry). Use it.

## Hard rules (imported)

The repo-wide coding rules live in the Copilot instructions file and apply to
Claude in full: AppError and i18n, the AI runtime, the workflow engine's
deterministic zone, UI verification, Rust bindings, and lessons-learned.

@.github/copilot-instructions.md

Where that file says "Copilot session", read it as "Claude session".

---

## Commands

Python 3.14, `uv` workspace (see `pyproject.toml` members), pnpm frontend, and a
Cargo workspace for the Rust hot paths.

```bash
uv sync --all-packages --no-install-package dibaso-rust-bindings   # setup (as CI does)
make doctor                                  # host prerequisite check
./scripts/dev_fast_up.sh                     # local stack (UI :4173, core :8010, agent :8020, MCP :8030, Keycloak :8080)

.venv/bin/python -m pytest -m "not integration" -q     # unit + contract + lint + security (no Docker)
.venv/bin/python -m pytest tests/contracts -q
.venv/bin/python -m pytest tests/security -q           # agent red-team / sandbox suite
.venv/bin/python -m pytest -m integration --timeout=120  # needs Docker (ephemeral Postgres)
.venv/bin/python -m pytest path/to/test_file.py::test_name -q  # single test

ruff check . && ruff format .                # lint / format
uv run lint-imports                          # framework libs must not import dibaso_examples
cargo test -p dibaso_rust_core
corepack pnpm -r test                        # frontend unit tests
```

Gates that CI runs and that you should run locally when you touch the relevant area:

| Touched | Run |
|---|---|
| Svelte / `packages/*` strings | `.venv/bin/python3 scripts/check_no_hardcoded_strings.py` |
| FastAPI routers | `.venv/bin/python3 scripts/check_router_prefixes.py` |
| `_devel/*.yaml` | `.venv/bin/python3 scripts/check_devel_plans.py` |
| Docs, components, prompts, tools | `.venv/bin/python scripts/verify_skill_registry.py` (fix with `.venv/bin/python -m scripts.skill_extractor --catalogs all`; `make registry-*` does the same but needs `uv` on PATH) |
| Markdown links | `.venv/bin/python3 scripts/check_markdown_links.py` (old `LESSONS_LEARNED.md` entries are append-only, so leave their links as they are) |
| Any README / AGENT_CHECKLIST | `python3 scripts/generate_readme_index.py . -o README_INDEX.md` and `... -o AGENT_CHECKLIST_INDEX.md --checklists` (pre-commit runs these with `--check`) |
| Python modules added/removed | `.venv/bin/python3 scripts/generate_project_map.py` |
| New import of a third-party or workspace package | Declare it in the **importing** package's `pyproject.toml`, run `uv lock`, then `.venv/bin/python -m pytest tests/lint/test_workspace_dependency_closure.py`. The host `.venv` has everything installed, so a missing declaration only shows up in the container images (see below). |
| Dockerfiles / compose / service deps | `./scripts/dev_fast_up.sh` (builds) and check that every service is up: `docker compose -f compose/docker-compose.yml -f compose/docker-compose.dev-fast.yml ps -a` |
| Query catalog / SQLAlchemy metadata | `make catalog-dry-run`, `make catalog-audit` |

Test gating to know about:
- `DIBASO_AI_LIVE=1` enables live tests against the on-prem vLLM endpoint. Without it they skip.
- `tests/security/test_agent_shell_live_docker.py` **fails, not skips**, if gVisor `runsc`
  is not registered as a Docker runtime. This is deliberate (fail-closed). See
  `docs/operations/gvisor_runsc_provisioning.md`.
- Live OPA, cosign (2.x only), and syft tests run when the binaries are installed
  (`scripts/install_supply_chain_tools.sh`). Otherwise they fall back to the Python mirrors.

Container images vs. host venv:
- Each service image installs only its own closure (`uv sync --frozen --package <service>`),
  while the host `.venv` has the whole workspace. Host tests can therefore pass while a
  container crashes on an undeclared import. `tests/lint/test_workspace_dependency_closure.py`
  checks this from `uv.lock`.
- Every Python service Dockerfile must `COPY crates` and `Cargo.toml`: `dibaso-common`
  hard-depends on the PyO3 `dibaso-rust-bindings`.
- If `uv` is not on the host PATH, relock with a built service image:
  `docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp -e UV_CACHE_DIR=/tmp/uvcache -v "$PWD":/work -w /work --entrypoint uv dibaso/core-api:local lock`
- "pull access denied for dibaso/…" means compose tried to pull a local-only image.
  Bring the stack up with `--build` (the scripts do).

---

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

The composition root (`apps/*/main.py`) is the **only** place that may wire
`dibaso_examples` into the runtime. `import-linter` enforces this.

---

## Agentic capabilities of the platform

Read this before changing anything that involves an LLM, a tool call, or an
agent-authored artifact.

### 1. AI runtime (`libs/dibaso_ai_runtime`)
- `AIRuntimeService` is the only path to an LLM. It handles provider abstraction,
  retry, deadline, circuit breaker, fallback, and streaming.
- Tool-calling contract: `AIToolSpec`, `AIToolCall`,
  `AIChatRequest.tools/tool_choice`, `AIChatResponse.tool_calls/finish_reason`.
- Offline testing: `dibaso_testkit.vllm_openai_mock` provides OpenAI-compatible
  modes, including `tool_call` and `tool_loop_forever`.
- `tests/lint/test_authoring_no_raw_provider.py` fails on raw provider SDK use in authoring code.

### 2. Agentic workflow steps (`libs/dibaso_workflows`)
- Supported `task_kind`s are listed in `NATIVE_SUPPORTED_TASK_KINDS`
  (`compiler.py`): `human_form`, `ai_step`, `system_step`, `robot_call`, `agent_tool`.
- `ai_step` makes a single LLM call. It needs an `ai_budget` and, when
  deterministic code consumes its output, an `output_schema`.
- `agent_tool` runs a bounded tool-calling loop (`executors/agent_tool.py`).
  It needs an `ai_budget` and a `tool_budget` (`max_tool_calls`,
  `max_wall_ms`, `allowed_tools`). It fails closed with
  `WF_AGENT_TOOL_BUDGET_EXCEEDED`. The full tool trace is persisted for audit and replay.
- Tool registry (`executors/tool_registry.py`): `register_agent_tool(spec, handler)`.
  Arguments and outputs are JSON-Schema validated.
  - `capability="read_only"` tools may run inline.
  - `capability="mutating"` tools **never** run inline. They must come after a
    `human_form` approval gate or run in a `system_step`.
- Built-in tools, registered at worker startup in `apps/job_worker/src/job_worker/main.py`:
  - `web.search` and `web.fetch` (`dibaso_composition.agent_web_tools`) use the
    per-tenant egress allowlist and fail with `WF_AGENT_EGRESS_FORBIDDEN`.
  - `shell.run` (`dibaso_composition.sandbox`) takes argv only from an allowlist.
    It runs in an ephemeral gVisor `runsc` container with no network, a
    read-only root filesystem, and `cap_drop=ALL`. It defaults to mutating with
    approval required, and **never falls back to `runc`**.
- Examples: `examples/workflows/agentic_research.yaml`, `ai_extract_company_facts.yaml`.
- Skill: `docs/agents/skills/agentic_workflow_pattern.md`. Doc: `docs/development/agentic-workflows.md`.

### 3. MCP server (`apps/mcp_server`, port 8030)
A thin MCP bridge over deterministic endpoints. Business truth does not live here.
It registers 12 tools in `src/mcp_server/main.py`:
- Master data: `customer_search`, `customer_preview_create`,
  `customer_commit_create`, `customer_resolve_duplicate`
- Workflows / HITL: `start_workflow`, `get_workflow_status`,
  `list_pending_approvals`, `approve_task`, `rewind_run`, `add_workflow_comment`
- Demo: `check_inventory_levels`, `generate_unpaid_invoice_report`

Full schemas: `docs/mcp/tool_catalog.md` and `apps/mcp_server/public_catalog.json`.
If you add or change a tool, update both. Internal-only fields must never leak
to partner-facing tools.

- Workflow tools are thin adapters over `dibaso_workflows.control` and the
  launcher, which are shared with the core_api REST routes. Never re-implement
  run, approval or rewind SQL in the MCP server.
- Tools return `_mcp_error(...)` dicts (`error_code` + localised `error`) and
  never raise. A guard test rejects raw `{'error': ...}` dicts.
- **`approve_task` is OFF by default** (`DIBASO_MCP_ALLOW_TASK_APPROVAL`, opt-in
  per deployment; HUMAN principals only). An MCP call is always an AI model, and
  with a person's token it would approve *as that person*. Never flip the
  default, move the check, widen the principal allow-list, or add a deciding
  tool (e.g. `reject_task`) without updating
  `docs/architecture/mcp_task_approval_gate.md` and asking the user first.

### 4. Agent-authored extension pipeline (`libs/dibaso_composition`)
This is the core product capability. Full spec: `docs/development/extension-authoring.md`.

```
DraftWorkspace (authoring) → OPA admission (ALLOW/WARN/DENY) → hermetic preview
(disposable schema+tenant, required-mode e2e) → signed capsule (cosign + CycloneDX SBOM
+ SLSA provenance) → verify_capsule → extension-approval workflow → STAGED canary → ACTIVE
```

- `POST /v1/extensions/activate` starts the `extension-approval` workflow run
  (`examples/workflows/extension_approval.yaml`). The gates are `system_step`
  handlers in `dibaso_composition.workflow_steps`.
- **A human can never override a deterministic DENY**
  (`tests/security/test_extension_approval_cannot_override_deny.py`).
- `admission.rego` and `evaluate_admission_python` must stay in parity. A
  contract test enforces this.
- Red-team suite: `tests/security/test_agent_authored_extension_abuse_cases.py`.
  If you add an admission rule, add an abuse case to it.
- Every extension change must include: a metadata patch, a migration, a UI
  diff, a tool diff if applicable, tests, and a promotion plan. The rules are
  in `docs/agents/extension_playbook.md` and `docs/agents/agent_extension_contract.json`.
  Changes are additive only unless a human explicitly approves a destructive migration.

### 5. agent_api (port 8020)
Prompt → preview → HITL demos: the `*_redesign.py` extension previews,
`master_data_chat.py`, and `ai_runtime_demo.py`. `/v1/ai/demo/*` is gated by
`DIBASO_ENABLE_DEMO_ENDPOINTS`. Authoritative writes are delegated to `core_api`.
Durable orchestration lives in the native workflow engine, not in agent_api.
No LangGraph or other external agent framework is used.

---

## How to work in this repo (agent-guidance system)

**Before a non-trivial task:**
1. Skim the newest entries in `LESSONS_LEARNED.md` for warnings in your area,
   and address them explicitly.
2. To locate code, read `scripts/skill_extractor/extracted_skills/component_catalog.yaml`
   before scanning broadly. `resource_catalog.yaml` ranks the authoritative docs.
   `PROJECT_MAP.md` is an AST index of every Python module.
3. Read the target component's `README.md` **and** `AGENT_CHECKLIST.md`. All of
   them are indexed in `AGENT_CHECKLIST_INDEX.md`.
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

**Task checklists** (`docs/agents/checklists/*.yaml`): `add_field`,
`add_view_component`, `add_action_workflow`, `add_bank_account_extension`,
`compose_bundle`, `collaboration_foundation`, `skill_registry_generation`.
Example prompts for agent-driven extension work are in `docs/agents/examples/`.

**After the task:**
- Regenerate whichever generated artifacts you affected (see the gates table above).
- If you found a non-trivial AI error (wrong placement, a hallucinated schema,
  a broken invariant, contradicting an earlier iteration), **prepend** an entry
  to `LESSONS_LEARNED.md` using its schema. The file is append-only: never
  edit or delete past entries.
- Do not claim UI behaviour without DOM or screenshot evidence. If you have
  none, say: "I have not observed the rendered DOM. Verification is incomplete."

**Sources of truth when docs disagree:** code > `ROADMAP.md` (status) >
component README > other docs. `docs/_archive/` and `_devel/archive/` are
historical only. Do not use them unless asked.

**Planning:** new execution plans go in `_devel/NNN_slug.yaml`. Use a unique
prefix that is not already used in the archive. Valid `status:` values are
`PROPOSED|OPEN|IN_PROGRESS|DONE|SUPERSEDED`. Move finished plans to `_devel/archive/`.
