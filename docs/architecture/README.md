# docs/architecture

**Audience:** humans and AI agents  
**Last reviewed:** 2026-05-28

## Purpose
This directory contains the architecture source-of-truth documents for the public framework.

## Key documents

| File | Description |
|------|-------------|
| `business_workflows.md` | Business workflow execution architecture. |
| `ccf_extension_migrations.md` | CCF extension migration separation model. |
| `collaboration_foundation.md` | Collaboration foundation architecture. |
| `collaboration_foundation_validation.md` | Collaboration foundation validation report. |
| `core_composition_framework.md` | Core composition framework specification. |
| `ddl_parity_report.md` | DDL parity report (generated). |
| `enterprise_core_integration.md` | Enterprise Core integration guide. |
| `extension_activation_runtime.md` | Extension activation runtime. |
| `extension_composition_performance.md` | Extension composition performance analysis. |
| `extension_delivery_pipeline.md` | Extension delivery pipeline (preview → promotion). |
| `extensions_model.md` | Extension model (Business Central-inspired). |
| `external_services.md` | External services architecture. |
| `github_devops_policy.md` | CI/CD and repository governance policy. |
| `mcp_tool_schemas.md` | Pointer to the MCP tool catalog (`docs/mcp/tool_catalog.md`). |
| `mcp_task_approval_gate.md` | Decision record: MCP `approve_task` is off by default (`DIBASO_MCP_ALLOW_TASK_APPROVAL`). |
| `modular_migrations.md` | Modular migration architecture. |
| `observability_ai_runtime.md` | Observability and AI runtime architecture. |
| `phase0_hardening.md` | Phase 0 hardening specification. |
| `phase0_signoff_blockers.md` | Phase 0 sign-off blockers (historical). |
| `query_catalog.md` | Query catalog architecture. |
| `query_generation_policy.md` | Query generation policy. |
| `sql_inventory.md` | SQL inventory. |
| `ui_flow_spec.md` | UI flow specification. |
| `ui_shell_spec.md` | UI shell specification. |

## How to use this directory
Read the architecture documents relevant to the component you want to change before editing code or examples. If behavior changes in a way that alters architecture assumptions, update the corresponding architecture doc as part of the same change.

## Related docs
- `README.md`
- `ROADMAP.md`
- `AGENT_CHECKLIST_INDEX.md`


## Current milestone
See `ROADMAP.md` for the current active phase and scope.
