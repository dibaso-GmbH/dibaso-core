---
applyTo: "libs/dibaso_composition/**,examples/**,policy/**,tests/security/**"
---
# Agent-authored extension pipeline (`libs/dibaso_composition`)

This is the core product capability. Full spec: `docs/development/extension-authoring.md`.

```
DraftWorkspace (authoring) → OPA admission (ALLOW/WARN/DENY) → hermetic preview
(disposable schema+tenant, required-mode e2e) → signed capsule (cosign + CycloneDX SBOM
+ SLSA provenance) → verify_capsule → extension-approval workflow → STAGED canary → ACTIVE
```

- `POST /v1/extensions/activate` starts the `extension-approval` workflow run (`examples/workflows/extension_approval.yaml`). The gates are `system_step` handlers in `dibaso_composition.workflow_steps`.
- **A human can never override a deterministic DENY** (`tests/security/test_extension_approval_cannot_override_deny.py`).
- `admission.rego` and `evaluate_admission_python` must stay in parity. A contract test enforces this.
- Red-team suite: `tests/security/test_agent_authored_extension_abuse_cases.py`. If you add an admission rule, add an abuse case to it (when tests are written per `AGENT_TEST_MODE`; otherwise propose it).
- Every extension change must include: a metadata patch, a migration, a UI diff, a tool diff if applicable, tests, and a promotion plan. The rules are in `docs/agents/extension_playbook.md` and `docs/agents/agent_extension_contract.json`. Changes are additive only unless a human explicitly approves a destructive migration.
- Bundles: follow `docs/agents/checklists/compose_bundle.yaml`; architecture in `docs/architecture/core_composition_framework.md`.
