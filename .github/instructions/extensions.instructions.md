---
applyTo: "libs/dibaso_composition/**,examples/**,policy/**,tests/security/**"
---
# Agent-authored extension pipeline (`libs/dibaso_composition`)

The core product capability. Spec: `docs/development/extension-authoring.md`.

```
DraftWorkspace (authoring) → OPA admission (ALLOW/WARN/DENY) → hermetic preview
(disposable schema+tenant, required-mode e2e) → signed capsule (cosign + CycloneDX SBOM
+ SLSA provenance) → verify_capsule → extension-approval workflow → STAGED canary → ACTIVE
```

- `POST /v1/extensions/activate` starts the `extension-approval` workflow run (`examples/workflows/extension_approval.yaml`); its gates are `system_step` handlers in `dibaso_composition.workflow_steps`. A new gate, check or approval of the pipeline is a node of that workflow, never a separate runner or service (`docs/agents/skills/workflow_engine_pattern.md`).
- **A human can never override a deterministic DENY** (`tests/security/test_extension_approval_cannot_override_deny.py`).
- `admission.rego` and `evaluate_admission_python` stay in parity (enforced by a contract test).
- A new admission rule gets an abuse case in `tests/security/test_agent_authored_extension_abuse_cases.py` (written per `AGENT_TEST_MODE`, otherwise proposed).
- Every extension change includes a metadata patch, a migration, a UI diff, a tool diff if applicable, tests, and a promotion plan (`docs/agents/extension_playbook.md`, `docs/agents/agent_extension_contract.json`). Changes are additive unless a human explicitly approves a destructive migration.
- Bundles: `docs/agents/checklists/compose_bundle.yaml`; architecture: `docs/architecture/core_composition_framework.md`.
