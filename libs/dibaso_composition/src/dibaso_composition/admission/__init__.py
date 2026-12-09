"""Policy-as-code admission for extension capsules (plan 165 G1)."""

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
