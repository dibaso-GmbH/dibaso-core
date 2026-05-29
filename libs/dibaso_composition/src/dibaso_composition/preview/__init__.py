"""Hermetic extension preview runner (plan 165 G2).

A *hermetic preview* provisions a disposable Postgres schema + disposable
tenant (``preview_<run_id>``), seeds synthetic data, activates a candidate
extension capsule, runs the extension-owned e2e index in **required-mode**
plus platform conformance suites, emits ``preview_evidence.json``, and then
drops the schema/tenant. No production data is ever used.

The evidence produced here is exactly what the G3 capsule verifier requires to
be present before a production activation is permitted.
"""

from __future__ import annotations

from .contract import PreviewEvidence, PreviewOutcome, ScenarioResult
from .required_mode import evaluate_required_mode
from .runner import HermeticPreviewRunner

__all__ = [
    "PreviewEvidence",
    "PreviewOutcome",
    "ScenarioResult",
    "evaluate_required_mode",
    "HermeticPreviewRunner",
]
