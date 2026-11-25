# Commands & CI gates

> **Audience:** AI agents and contributors | **Last reviewed:** 2026-11-25
>
> Running any of these is execution and follows `AGENT_TEST_MODE` in [AGENTS.md](../../AGENTS.md) (Hard Rule 2). In mode `off`, agents only *suggest* the relevant command in one sentence.

Python 3.14, `uv` workspace (see `pyproject.toml` members), pnpm frontend, and a Cargo workspace for the Rust hot paths.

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

## Gates per change area

CI runs these (once GitHub Actions is enabled — see `_devel/181_contract_graph_ci_gates.yaml`). Locally, run or suggest them per `AGENT_TEST_MODE` when you touch the area:

| Touched | Gate |
|---|---|
| Svelte / `packages/*` strings | `.venv/bin/python3 scripts/check_no_hardcoded_strings.py` |
| FastAPI routers | `.venv/bin/python3 scripts/check_router_prefixes.py` |
| `_devel/*.yaml` | `.venv/bin/python3 scripts/check_devel_plans.py` |
| Docs, components, prompts, tools | `.venv/bin/python scripts/verify_skill_registry.py` (fix with `.venv/bin/python -m scripts.skill_extractor --catalogs all`; `make registry-*` does the same but needs `uv` on PATH) |
| Markdown links | `.venv/bin/python3 scripts/check_markdown_links.py` (old `LESSONS_LEARNED.md` entries are append-only, so leave their links as they are) |
| Any README / AGENT_CHECKLIST | `python3 scripts/generate_readme_index.py . -o README_INDEX.md` and `... -o AGENT_CHECKLIST_INDEX.md --checklists` (pre-commit runs these with `--check`) |
| Python modules added/removed | `.venv/bin/python3 scripts/generate_project_map.py` |
| New import of a third-party or workspace package | Declare it in the **importing** package's `pyproject.toml`, run `uv lock`, then `.venv/bin/python -m pytest tests/lint/test_workspace_dependency_closure.py`. The host `.venv` has everything installed, so a missing declaration only shows up in the container images (see `.github/instructions/packaging-containers.instructions.md`). |
| Dockerfiles / compose / service deps | `./scripts/dev_fast_up.sh` (builds) and check that every service is up: `docker compose -f compose/docker-compose.yml -f compose/docker-compose.dev-fast.yml ps -a` |
| Query catalog / SQLAlchemy metadata | `make catalog-dry-run`, `make catalog-audit` |

After a task, regenerate whichever generated artifacts you affected (rows above).

## Test gating to know about
- `DIBASO_AI_LIVE=1` enables live tests against the on-prem vLLM endpoint. Without it they skip.
- `tests/security/test_agent_shell_live_docker.py` **fails, not skips**, if gVisor `runsc` is not registered as a Docker runtime. This is deliberate (fail-closed). See `docs/operations/gvisor_runsc_provisioning.md`.
- Live OPA, cosign (2.x only), and syft tests run when the binaries are installed (`scripts/install_supply_chain_tools.sh`). Otherwise they fall back to the Python mirrors.

## Container images vs. host venv
See `.github/instructions/packaging-containers.instructions.md` (closure checks, `COPY crates`, relocking without host `uv`, `--build`, compose `!reset`).
