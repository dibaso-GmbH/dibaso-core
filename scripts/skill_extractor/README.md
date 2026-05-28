# Skill Extractor Swarm

**Audience:** humans and AI agents
**Last reviewed:** 2026-05-28

## Purpose

Governed repository-analysis pipeline that extracts machine-readable agent skills (tools) from the dibaso-core codebase.

Every extracted capability carries **implementation status**, **phase status**, **scope classification**, and **confidence** metadata — ensuring no hallucinated, stale, or unsafe tools are emitted.

## Architecture

```
  YAML Config                 Repo Source
  (scripts/skill_extractor/  apps/ libs/ crates/
   skill_extractor.yaml)      packages/ examples/ infra/
        │                           │
        ▼                           ▼
  ┌──────────┐              ┌──────────────┐
  │  config   │              │  preflight   │  Step 0: Repo cartographer
  │  loader   │              │  (cached by  │  Discovers components, parses
  └────┬─────┘              │  git HEAD)   │  ROADMAP.md phases, finds docs
       │                     └──────┬───────┘
       │                            │
       ▼                            ▼
  ┌─────────────────────────────────────┐
  │           scanner (AST)             │  Step 2-3: Extract capabilities
  │  Python: routes, MCP tools, models  │  per specialist role
  │  Rust:   #[pyfunction], #[pymethods]│
  └──────────────┬──────────────────────┘
                 │
                 ▼
  ┌─────────────────────────────────────┐
  │         policy engine               │  Step 3: Allow / reject / flag
  │  Blocklist, scaffold detection,     │
  │  future-phase keywords, SQL review  │
  └──────────────┬──────────────────────┘
                 │
                 ▼
  ┌─────────────────────────────────────┐
  │         emitter                     │  Step 5: Format + write
  │  OpenAI / Anthropic / MCP schemas   │
  │  Extraction report                  │
  └─────────────────────────────────────┘
```

## Multi-catalog output

The pipeline generates 5 catalog files beyond tool schemas:
- `component_catalog.yaml` — every app, lib, package, crate, example, infra
- `resource_catalog.yaml` — authoritative docs indexed by priority rank
- `prompt_catalog.yaml` — curated agent workflow prompts
- `source_map.yaml` — provenance linking every entry to source file
- `version.json` — generation metadata (timestamp, git HEAD, counts)

Use `--catalogs` flag to control which catalogs are generated.
Use `scripts/verify_skill_registry.py` to check freshness.

## Quick start

```bash
# Run all domain specialists, emit OpenAI schemas
python -m scripts.skill_extractor

# Verbose output (shows per-role stats, rejections, flags)
python -m scripts.skill_extractor --verbose
```

## CLI options

| Flag | Default | Description |
|---|---|---|
| `--config PATH` | `scripts/skill_extractor/skill_extractor.yaml` | Path to swarm YAML config |
| `--role ROLE_ID` | all domain roles | Run only a specific specialist role |
| `--format FORMAT` | `openai_tool_schema` | Output format: `openai_tool_schema`, `anthropic_tool_schema`, `mcp_tool_descriptor` |
| `--output-dir DIR` | `scripts/skill_extractor/extracted_skills/` | Directory for output files |
| `--include-planned` | off | Include planned/future capabilities (flagged for review) |
| `--force-preflight` | off | Force preflight refresh (ignore git HEAD cache) |
| `--json` | off | Emit schemas + report to stdout as JSON |
| `--verbose` | off | Show detailed progress, rejections, and flags |

## Examples

```bash
# Extract only MCP & agent workflow tools
python3 -m scripts.skill_extractor --role mcp_agent_workflow

# Emit Anthropic tool schemas
python3 -m scripts.skill_extractor --format anthropic_tool_schema

# Pipe MCP tool descriptors to another tool
python3 -m scripts.skill_extractor --format mcp_tool_descriptor --json 2>/dev/null | jq '.tools'

# Include planned capabilities for roadmap review
python3 -m scripts.skill_extractor --include-planned --verbose
```

## Complete flow: Claude Opus extraction

End-to-end walkthrough for extracting all tools in Anthropic/Claude format, reviewing the results, and filtering by domain or confidence.

### 1. Full extraction

```bash
python3 -m scripts.skill_extractor --format anthropic_tool_schema --verbose --force-preflight
```

Expected output:
```
Roles:     12
Files:     398
Extracted: 202 tools
Flagged:   12 tools (require human review)
Rejected:  3 findings
Format:    anthropic_tool_schema
```

Output files:
- `scripts/skill_extractor/extracted_skills/tools_anthropic_tool_schema.json` — all tool schemas
- `scripts/skill_extractor/extracted_skills/extraction_report.json` — full report

### 2. Review the extraction report

```bash
python3 -c "
import json
with open('scripts/skill_extractor/extracted_skills/extraction_report.json') as f:
    r = json.load(f)
print(f'Extracted: {r[\"summary\"][\"tools_extracted_count\"]}')
print(f'Rejected:  {r[\"summary\"][\"tools_rejected_count\"]}')
print(f'Flagged:   {r[\"summary\"][\"tools_flagged_count\"]}')
print(f'Scope:     {r[\"scope_summary\"]}')
print(f'Confidence:{r[\"confidence_summary\"]}')
for item in r['tools_flagged']:
    print(f'  ⚠ {item[\"name\"]} — {item[\"reason\"]}')
"
```

Expected breakdown:
- **Scope:** 158 public_framework, 44 public_example, 12 public_contract
- **Confidence:** 100 high, 114 medium
- **Flagged:** 6 scaffold routes from `edge_gateway` and `enterprise_core_gateway`
- **Rejected:** 3 mock utilities from `dibaso_testkit`

### 3. Per-domain extraction

Extract tools for a specific specialist domain:

```bash
# MCP tools + agent workflows (36 tools: 6 MCP tools, 12 routes, 12 models)
python3 -m scripts.skill_extractor --role mcp_agent_workflow --format anthropic_tool_schema --json 2>/dev/null | \
  python3 -c "import json,sys; d=json.load(sys.stdin); print(f'{len(d[\"tools\"])} tools'); [print(f'  {t[\"name\"]}') for t in d['tools']]"

# Data normalization — phonetics, matching, contacts (9 tools)
python3 -m scripts.skill_extractor --role data_normalization --format anthropic_tool_schema --verbose

# Security & RLS (12 tools)
python3 -m scripts.skill_extractor --role security_rls_auditor --format anthropic_tool_schema --verbose

# Extension composition — CCF activation lifecycle (7 tools)
python3 -m scripts.skill_extractor --role extension_composition --format anthropic_tool_schema --verbose

# AI runtime — circuit breakers, retries, streaming (11 tools)
python3 -m scripts.skill_extractor --role observability_ai_runtime --format anthropic_tool_schema --verbose

# Rust/Python interop — PyO3 bindings (1 tool)
python3 -m scripts.skill_extractor --role rust_py_interop --format anthropic_tool_schema --verbose
```

### 4. Filter by confidence

```bash
# High-confidence tools only (100 tools: 77 models, 16 MCP tools, 6 routes, 1 Rust binding)
python3 -m scripts.skill_extractor --format anthropic_tool_schema --json 2>/dev/null | \
  python3 -c "
import json, sys
tools = json.load(sys.stdin)['tools']
high = [t for t in tools if t['metadata']['confidence'] == 'high']
print(f'High confidence: {len(high)} / {len(tools)}')
for t in high:
    print(f'  {t[\"name\"]:55s} [{t[\"metadata\"][\"kind\"]}]')
"
```

### 5. Filter by kind

```bash
# Only MCP tools (for registering in an MCP server)
python3 -m scripts.skill_extractor --format anthropic_tool_schema --json 2>/dev/null | \
  jq '[.tools[] | select(.metadata.kind == "mcp_tool")]'

# Only Pydantic models (for understanding data contracts)
python3 -m scripts.skill_extractor --format anthropic_tool_schema --json 2>/dev/null | \
  jq '[.tools[] | select(.metadata.kind == "pydantic_model")]'

# Only FastAPI routes (for API surface discovery)
python3 -m scripts.skill_extractor --format anthropic_tool_schema --json 2>/dev/null | \
  jq '[.tools[] | select(.metadata.kind == "fastapi_route")]'
```

### 6. Export for Claude API integration

```bash
# Write high-confidence tools to a standalone file for Claude API use
python3 -m scripts.skill_extractor --format anthropic_tool_schema --json 2>/dev/null | \
  jq '[.tools[] | select(.metadata.confidence == "high") | del(.metadata)]' \
  > claude_tools.json
```

The resulting `claude_tools.json` can be passed directly as the `tools` array in the Anthropic Messages API.

### 7. Re-run after code changes

```bash
# After committing new code (cache auto-invalidates)
python3 -m scripts.skill_extractor --format anthropic_tool_schema

# After uncommitted edits (force cache refresh)
python3 -m scripts.skill_extractor --format anthropic_tool_schema --force-preflight
```

## Specialist roles

### Preflight (run first)

| Role | Purpose |
|---|---|
| `repo_cartographer` | Builds the active repo map, discovers components, parses ROADMAP.md phases |
| `external_service_boundary` | Detects proprietary boundaries, prevents false extraction from scaffolds |

### Domain (extractors)

| Role | Domain |
|---|---|
| `prompt_guardrails` | Prompt admission, injection defense, guardrail middleware |
| `doc_enforcer` | Documentation quality, README index, missing docstrings |
| `db_performance` | PostgreSQL schemas, SQLAlchemy, Alembic, query patterns |
| `devops_docker` | Docker, compose, CI/CD, infra configs, build scripts |
| `rust_py_interop` | PyO3 bindings, Rust hot paths, GIL management |
| `mcp_agent_workflow` | MCP tools, HITL flows, agent orchestration, match scoring |
| `security_rls_auditor` | RLS policies, JWT, SecurityContext, audit logging |
| `extension_composition` | CCF activation, manifests, metadata merging, conflict detection |
| `migration_strategy_ccf` | Alembic core vs CCF extension migrations, violation detection |
| `data_normalization` | Phonetics, fuzzy matching, GeoNames, contact normalization |
| `observability_ai_runtime` | Circuit breakers, retries, deadlines, telemetry, streaming |
| `ux_ui_performance` | SvelteKit shell, UI packages, AG Grid, metadata rendering |

## Output

### Tool schemas

Written to `scripts/skill_extractor/extracted_skills/tools_<format>.json`.

Each schema includes metadata:

```json
{
  "metadata": {
    "implementation_status": "implemented",
    "phase_status": "phase_implemented",
    "scope": "public_framework",
    "confidence": "high",
    "source_file": "apps/mcp_server/src/mcp_server/main.py",
    "line_number": "42",
    "kind": "mcp_tool"
  }
}
```

### Extraction report

Written to `scripts/skill_extractor/extracted_skills/extraction_report.json`. Contains:

- Summary counts (extracted, rejected, flagged)
- Phase / scope / confidence distribution
- Per-rejection reasons
- Per-flag reasons and verdicts
- Full list of scanned files
- Stale exclusions applied

## Extraction policy

**Extracted** (allowlist):
- FastAPI route handlers (`@app.get`, `@app.post`, etc.)
- MCP tool definitions (`@mcp.tool`)
- Public Pydantic models
- Exported Rust `#[pyfunction]` / `#[pymethods]` bindings
- CCF public API surface
- Extension contract functions

**Never extracted** (blocklist):
- Alembic migration internals (`alembic/versions/`)
- Archived plans (`_devel/archive/`, `docs/_archive/`)
- Test infrastructure (`conftest.py`, `testing.py`, `tests/`)
- Internal helpers, mock utilities, admin scripts
- Scaffold-only apps (flagged for human review instead)
- Future-phase keywords (`semantic_core`, `wasm_skills`, `langgraph`)

**Flagged for human review:**
- Functions from scaffold apps (`enterprise_core_gateway`, `edge_gateway`)
- Docstrings referencing SQL mutation (`INSERT`/`UPDATE`/`DELETE`)
- Future-phase capabilities when `--include-planned` is set

## Modules

| Module | Responsibility |
|---|---|
| `models.py` | Dataclass models — enums, RawFinding, ClassifiedFinding, ToolSchema, RepoMap, ExtractionReport |
| `config.py` | YAML config loader — parses roles, policies, phases, scopes from the swarm config |
| `preflight.py` | Repo cartographer — component discovery, ROADMAP.md phase parsing, source-of-truth doc inventory, git HEAD caching |
| `scanner.py` | AST extraction — Python (routes, tools, models, exports) + Rust (#[pyfunction], #[pymethods]) |
| `policy.py` | Safety policy — blocklist enforcement, classification, labeling |
| `emitter.py` | Schema formatting — OpenAI/Anthropic/MCP output, report serialization |
| `__main__.py` | CLI orchestrator — 6-step pipeline |

## Dependencies

**Stdlib only** + `PyYAML` (already available in the repo). No additional packages required.

## Updating the skill extractor

When the repo evolves, the extractor may need updates. Here is a checklist:

### When new apps or libs are added

- The preflight (`preflight.py`) discovers components automatically by walking `apps/`, `libs/`, `packages/`, `crates/`, `examples/`, `infra/`. No code changes needed — new components are picked up on the next run.

### When new decorator patterns appear

- If a new framework introduces decorators beyond FastAPI `@app.*` and `@mcp.tool` (e.g., a new `@workflow.step` or `@skill.register`), add the new decorator names to the relevant sets in `scanner.py` (`_ROUTE_DECORATORS`, `_MCP_DECORATORS`).

### When new specialist roles are needed

1. Add the role definition in the YAML config (`scripts/skill_extractor/skill_extractor.yaml`) under `specialist_roles`.
2. Set accurate `target_files` globs following the `apps/<name>/src/<name>/` and `libs/<name>/src/<name>/` conventions.
3. The pipeline will pick it up automatically — no Python code changes needed.

### When the ROADMAP.md format changes

- The phase parser in `preflight.py` (`_parse_phase_status`) matches `### Phase X ...` headings followed by `**Status:** emoji text`. If the heading or status format changes, update the regex.

### When scaffold apps become real implementations

- Remove the app name from `_SCAFFOLD_APPS` in `policy.py` so its findings are no longer flagged for human review.

### When the extraction policy evolves

- Blocklist paths: update `_BLOCKLIST_PATH_PATTERNS` in `policy.py`.
- Future-phase keywords: update `_FUTURE_KEYWORDS` in `policy.py`.
- Human-review patterns: update `_HUMAN_REVIEW_SQL` or add new patterns in `policy.py`.

### When new output formats are needed

- Add a new formatter function in `emitter.py` following the pattern of `format_openai`, `format_anthropic`, `format_mcp`.
- Register it in `_FORMATTERS`.
- Add it to the CLI `--format` choices in `__main__.py`.

### Cache invalidation

The preflight caches results in `.skill_extractor_cache.json` keyed by git HEAD. Use `--force-preflight` to bypass the cache when debugging or after manual file changes that didn't involve a commit.

## Related docs

- `scripts/verify_skill_registry.py` — freshness checker for extracted skills
- `ROADMAP.md` — phase status referenced during extraction
