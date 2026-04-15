# Workflow Examples

**Audience:** humans and AI agents
**Last reviewed:** 2026-03-26

## Purpose
Sample workflow definition YAML files demonstrating the dibaso workflow DSL.
Each file is valid against `WorkflowDefinitionDSL` and can be used as a
reference for building new workflows.

## How to validate

```bash
.venv/bin/python -c "
import yaml
from dibaso_workflows.contracts.dsl import WorkflowDefinitionDSL
with open('examples/workflows/<filename>.yaml') as f:
    data = yaml.safe_load(f)
WorkflowDefinitionDSL(**data)
print('Valid!')
"
```

## Examples

| File | Description | Nodes | Key Features |
|------|-------------|-------|-------------|
| `product_development_new_item.yaml` | Product development lifecycle | 8 | if-gateway, loop, timer, multi-actor |
| `customer_dedupe_then_extension_pivot.yaml` | Customer dedup + extension | 4 | switch-gateway, agent/human/system |

## Related docs
- `libs/dibaso_workflows/README.md`
- `docs/architecture/business_workflows.md`
