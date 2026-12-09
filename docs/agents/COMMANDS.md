# Commands & CI gates

> **Audience:** AI agents and contributors | **Last reviewed:** 2026-12-08
>
> Running any of these is execution and follows `AGENT_TEST_MODE` in [AGENTS.md](../../AGENTS.md); in mode `off` agents only suggest the command, except the pre-push gates below.

## Before every push
Local runs are cheaper than CI round trips and run in every test mode, on the changed files:

```bash
.venv/bin/ruff check <files> && .venv/bin/ruff format --check <files>
.venv/bin/ruff check --select S <files>                # security rules the scan reports
.venv/bin/python -m pytest <affected unit test files> -q
opengrep scan --config .semgrep/rules <files>          # when opengrep is installed
.venv/bin/python scripts/generate_readme_index.py . -o README_INDEX.md --check
.venv/bin/python scripts/generate_readme_index.py . -o AGENT_CHECKLIST_INDEX.md --checklists --check
.venv/bin/python scripts/verify_skill_registry.py      # fix: python -m scripts.skill_extractor --catalogs all
.venv/bin/python scripts/generate_query_catalog.py --dry-run
.venv/bin/python scripts/check_lockfiles.py
grep -il -f <(grep -Ev '^(#|$)' scripts/doc_denylist.txt) <changed .md/.yaml files>   # must print nothing
```

Python 3.14 `uv` workspace (members in `pyproject.toml`), pnpm frontend, Cargo workspace for the Rust hot paths.

```bash
uv sync --all-packages                       # setup incl. Rust bindings (as CI does)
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
CI runs the required checks on every PR; the `main` ruleset blocks merging until they pass. After a task, regenerate the artifacts you affected.

| Touched | Gate |
|---|---|
| Svelte / `packages/*` strings | `.venv/bin/python3 scripts/check_no_hardcoded_strings.py` |
| FastAPI routers | `.venv/bin/python3 scripts/check_router_prefixes.py` |
| FastAPI routes, UI calls or links, `contracts/` | `.venv/bin/python -m scripts.contract_graph check` (not in CI yet; rules and baseline: `scripts/contract_graph/README.md`) |
| `_devel/*.yaml` | `.venv/bin/python3 scripts/check_devel_plans.py` |
| Docs, components, prompts, tools | `.venv/bin/python scripts/verify_skill_registry.py`; fix: `.venv/bin/python -m scripts.skill_extractor --catalogs all` (`make registry-*` needs `uv` on PATH) |
| Markdown links | `.venv/bin/python3 scripts/check_markdown_links.py` (old `LESSONS_LEARNED.md` entries are append-only; leave their links) |
| Any README / AGENT_CHECKLIST | `python3 scripts/generate_readme_index.py . -o README_INDEX.md` and `... -o AGENT_CHECKLIST_INDEX.md --checklists` (pre-commit runs them with `--check`) |
| Python modules added/removed | `.venv/bin/python3 scripts/generate_project_map.py` |
| New third-party or workspace import | declare it in the **importing** package's `pyproject.toml`, `uv lock`, then `.venv/bin/python -m pytest tests/lint/test_workspace_dependency_closure.py` (the host `.venv` hides missing declarations; see `.github/instructions/packaging-containers.instructions.md`) |
| Dockerfiles / compose / service deps | `./scripts/dev_fast_up.sh` (builds), then check every service is up: `docker compose -f compose/docker-compose.yml -f compose/docker-compose.dev-fast.yml ps -a` |
| Query catalog / SQLAlchemy metadata | `make catalog-dry-run`, `make catalog-audit` |

## Test gating
- `DIBASO_AI_LIVE=1` enables live tests against the on-prem vLLM endpoint; otherwise they skip.
- `tests/security/test_agent_shell_live_docker.py` **fails, not skips**, when gVisor `runsc` is not a registered Docker runtime (deliberate fail-closed; `docs/operations/gvisor_runsc_provisioning.md`). GitHub runners have no runsc, so CI deselects it: it is a required local/staging gate.
- Live OPA, cosign (2.x only) and syft tests run when the binaries are installed (`scripts/install_supply_chain_tools.sh`); otherwise they fall back to the Python mirrors.

Container images vs. host venv: `.github/instructions/packaging-containers.instructions.md`.
