# Skill Registry

Machine-readable catalogs of framework capabilities generated from the repository.

## Catalogs

| Catalog | File | Description |
|---------|------|-------------|
| Tools | `extracted_skills/tools_*.json` | MCP/OpenAI/Anthropic tool schemas |
| Components | `extracted_skills/component_catalog.yaml` | Apps, libs, packages, crates, examples, infra map |
| Resources | `extracted_skills/resource_catalog.yaml` | Authoritative docs index |
| Prompts | `extracted_skills/prompt_catalog.yaml` | Agent workflow prompts |
| Source Map | `extracted_skills/source_map.yaml` | Provenance for every entry |
| Version | `extracted_skills/version.json` | Generation metadata |

## For agents

- Always consult `component_catalog` BEFORE scanning code
- Use `resource_catalog` to find authoritative docs by priority rank
- Use `prompt_catalog` to discover reusable workflows
- Archive material (`docs/_archive/`, `_devel/archive/`) is NEVER included unless explicitly requested

## Source-of-truth priority

See `scripts/skill_extractor/skill_extractor.yaml` → `source_priority` section.

Priority 1 (highest) = ROADMAP.md. Priority 10 (lowest) = `docs/_archive/`.

## Regeneration

```bash
make registry-generate   # regenerate all catalogs
make registry-verify     # check for drift
```

## CI enforcement

CI runs `verify_skill_registry.py` after unit tests and blocks on drift. To fix a drift failure:

```bash
make registry-generate
git add scripts/skill_extractor/extracted_skills/
git commit -m "chore: regenerate skill registry catalogs"
```

## Hand-curated skills

These skills live under `docs/agents/skills/` and are referenced by
`AGENTS.md` and the path-scoped `.github/instructions/*.instructions.md`. They are not part of the
extracted catalogs above.

| Skill | File | Purpose |
|-------|------|---------|
| Senior minimal code | [skills/senior_minimal_code.md](skills/senior_minimal_code.md) | Shortest correct code: header is the only comment, inline single-use code, remove dead code, fix bugs noticed. |
| Lessons-learned discipline | [skills/lessons_learned_discipline.md](skills/lessons_learned_discipline.md) | Mandatory append-only log of AI errors; defines entry schema. |
| Agentic workflow pattern | [skills/agentic_workflow_pattern.md](skills/agentic_workflow_pattern.md) | `agent_tool` steps, the tool registry, web/shell agent tools; read-only vs mutating capabilities, budgets, egress allowlist, gVisor shell sandbox. |
| Workflow engine pattern | [skills/workflow_engine_pattern.md](skills/workflow_engine_pattern.md) | Rules for `libs/dibaso_workflows`: status enums, status sets as bind parameters, deterministic zone, interpreter versioning, append-only history. |
| Generic entity UI runtime pattern | [skills/entity_ui_runtime_pattern.md](skills/entity_ui_runtime_pattern.md) | How to register a new entity in `dibaso_ui_runtime` (see [_devel/archive/010_execution_plan.yaml](../../_devel/archive/010_execution_plan.yaml) for the original plan). |
| Frontend i18n pattern | [skills/frontend_i18n_pattern.md](skills/frontend_i18n_pattern.md) | No hardcoded strings in `ui_shell` / `packages/*`; `owner.surface.element` keys; snapshot-scoped label bundles; first-paint locale. |
| UI rendering verification | [skills/ui_rendering_verification.md](skills/ui_rendering_verification.md) | DOM-first verification protocol for UI bugs; bans declaring "no rendering bug" from DB/API evidence; caps retries at one. |
| Rust bindings pattern | [skills/rust_bindings_pattern.md](skills/rust_bindings_pattern.md) | When to use `dibaso_rust`, the Python-facade-with-fallback pattern, the 2× speed-up bar, parity tests. |
