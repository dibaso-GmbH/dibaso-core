"""Composition/activation observability — spans, metrics, and structured logging.

Phase 2 observability for extension lifecycle events.  Does NOT duplicate
Phase 1 HTTP/AI-runtime observability — only adds activation-specific
instrumentation.
"""

from __future__ import annotations

import logging
import time
from contextlib import contextmanager
from typing import Any, Generator

try:
    from prometheus_client import Counter, Histogram
except Exception:  # pragma: no cover
    Counter = None  # type: ignore[assignment,misc]
    Histogram = None  # type: ignore[assignment,misc]

from dibaso_common.observability import start_named_span

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Prometheus metrics
# ---------------------------------------------------------------------------

ACTIVATION_ATTEMPTS_TOTAL = (
    Counter(
        "dibaso_activation_attempts_total",
        "Total extension activation attempts",
        ["bundle_id", "status"],
    )
    if Counter
    else None
)

ACTIVATION_DURATION_SECONDS = (
    Histogram(
        "dibaso_activation_duration_seconds",
        "Duration of extension activation execution",
        ["bundle_id"],
    )
    if Histogram
    else None
)

ACTIVATION_FAILURES_TOTAL = (
    Counter(
        "dibaso_activation_failures_total",
        "Total extension activation failures",
        ["bundle_id", "failure_stage"],
    )
    if Counter
    else None
)

SUITE_RUN_DURATION_SECONDS = (
    Histogram(
        "dibaso_suite_run_duration_seconds",
        "Duration of test suite runs during activation",
        ["bundle_id"],
    )
    if Histogram
    else None
)


# ---------------------------------------------------------------------------
# Span helpers
# ---------------------------------------------------------------------------

@contextmanager
def activation_span(
    activation_id: str,
    bundle_id: str,
    *,
    tenant_id: str | None = None,
) -> Generator[None, None, None]:
    """Wrap the full activation execution in an OTel span."""
    with start_named_span(
        "composition.activation.execute",
        attributes={
            "dibaso.activation_id": activation_id,
            "dibaso.bundle_id": bundle_id,
            "dibaso.tenant_id": tenant_id or "",
        },
    ):
        yield


@contextmanager
def migration_span(
    activation_id: str,
    bundle_id: str,
) -> Generator[None, None, None]:
    """Wrap migration execution in an OTel span."""
    with start_named_span(
        "composition.activation.migrations",
        attributes={
            "dibaso.activation_id": activation_id,
            "dibaso.bundle_id": bundle_id,
        },
    ):
        yield


@contextmanager
def suite_run_span(
    activation_id: str,
    bundle_id: str,
) -> Generator[None, None, None]:
    """Wrap suite run in an OTel span."""
    with start_named_span(
        "composition.activation.suite_run",
        attributes={
            "dibaso.activation_id": activation_id,
            "dibaso.bundle_id": bundle_id,
        },
    ):
        yield


@contextmanager
def snapshot_publish_span(
    activation_id: str,
    bundle_id: str,
    snapshot_id: str,
) -> Generator[None, None, None]:
    """Wrap snapshot publication in an OTel span."""
    with start_named_span(
        "composition.activation.snapshot_publish",
        attributes={
            "dibaso.activation_id": activation_id,
            "dibaso.bundle_id": bundle_id,
            "dibaso.snapshot_id": snapshot_id,
        },
    ):
        yield


@contextmanager
def plan_creation_span(
    bundle_id: str,
) -> Generator[None, None, None]:
    """Wrap activation plan creation in an OTel span."""
    with start_named_span(
        "composition.plan.create",
        attributes={
            "dibaso.bundle_id": bundle_id,
        },
    ):
        yield


# ---------------------------------------------------------------------------
# Metric recording helpers
# ---------------------------------------------------------------------------

def record_activation_attempt(bundle_id: str, status: str) -> None:
    if ACTIVATION_ATTEMPTS_TOTAL:
        ACTIVATION_ATTEMPTS_TOTAL.labels(bundle_id=bundle_id, status=status).inc()


def record_activation_failure(bundle_id: str, failure_stage: str) -> None:
    if ACTIVATION_FAILURES_TOTAL:
        ACTIVATION_FAILURES_TOTAL.labels(bundle_id=bundle_id, failure_stage=failure_stage).inc()


def record_activation_duration(bundle_id: str, duration: float) -> None:
    if ACTIVATION_DURATION_SECONDS:
        ACTIVATION_DURATION_SECONDS.labels(bundle_id=bundle_id).observe(duration)


def record_suite_run_duration(bundle_id: str, duration: float) -> None:
    if SUITE_RUN_DURATION_SECONDS:
        SUITE_RUN_DURATION_SECONDS.labels(bundle_id=bundle_id).observe(duration)


# ---------------------------------------------------------------------------
# Structured logging helper
# ---------------------------------------------------------------------------

def log_activation_transition(
    activation_id: str,
    bundle_id: str,
    status: str,
    *,
    tenant_id: str | None = None,
) -> None:
    """Emit a structured log entry for activation state transitions."""
    logger.info(
        "activation_state_transition",
        extra={
            "activation_id": activation_id,
            "bundle_id": bundle_id,
            "tenant_id": tenant_id or "",
            "status": status,
        },
    )
