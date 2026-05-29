"""Policy-as-code admission for extension capsules (plan 165 G1).

The admission controller decides whether a capsule may be promoted. The
**REAL** policy is authored in Rego (``policy/extension_admission/*.rego``)
and evaluated by the ``opa`` binary when available. A deterministic Python
evaluator mirrors the exact same rule set so the gate is enforceable offline
and the two implementations are pinned together by a parity test.

Decisions are structured (``verdict`` ALLOW/DENY/WARN + reason codes), never
free-text, so the host can localise them through the platform AppError
catalog.
"""

from __future__ import annotations

from .contract import (
    AdmissionDecision,
    AdmissionReason,
    ExtensionAdmissionInput,
)
from .evaluator import (
    OPA_POLICY_DIR,
    evaluate_admission,
    evaluate_admission_python,
    opa_available,
)

__all__ = [
    "AdmissionDecision",
    "AdmissionReason",
    "ExtensionAdmissionInput",
    "OPA_POLICY_DIR",
    "evaluate_admission",
    "evaluate_admission_python",
    "opa_available",
]
