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
