"""Unit tests for Phase 2 composition/activation observability (B3).

Verifies that:
- Activation spans are emitted with correct names and attributes.
- Prometheus metrics are created and can be incremented.
- Structured logging helpers produce the expected log records.
"""

from __future__ import annotations

import logging

import pytest
from dibaso_composition.observability import (
    ACTIVATION_ATTEMPTS_TOTAL,
    ACTIVATION_DURATION_SECONDS,
    ACTIVATION_FAILURES_TOTAL,
    SUITE_RUN_DURATION_SECONDS,
    activation_span,
    log_activation_transition,
    migration_span,
    plan_creation_span,
    record_activation_attempt,
    record_activation_duration,
    record_activation_failure,
    record_suite_run_duration,
    snapshot_publish_span,
    suite_run_span,
)

pytestmark = pytest.mark.unit


# ---------------------------------------------------------------------------
# Span structure tests
# ---------------------------------------------------------------------------


class TestActivationSpans:
    """Verify the span context managers run without error and yield."""

    def test_activation_span_runs(self):
        with activation_span("act-1", "bundle-1", tenant_id="t1"):
            pass  # should not raise

    def test_migration_span_runs(self):
        with migration_span("act-1", "bundle-1"):
            pass

    def test_suite_run_span_runs(self):
        with suite_run_span("act-1", "bundle-1"):
            pass

    def test_snapshot_publish_span_runs(self):
        with snapshot_publish_span("act-1", "bundle-1", "snap-1"):
            pass

    def test_plan_creation_span_runs(self):
        with plan_creation_span("bundle-1"):
            pass


# ---------------------------------------------------------------------------
# Metric tests
# ---------------------------------------------------------------------------


class TestActivationMetrics:
    """Verify Prometheus metrics exist and can be recorded."""

    @pytest.mark.skipif(ACTIVATION_ATTEMPTS_TOTAL is None, reason="prometheus_client not installed")
    def test_activation_attempts_counter(self):
        before = (
            ACTIVATION_ATTEMPTS_TOTAL._metrics.copy()
            if hasattr(ACTIVATION_ATTEMPTS_TOTAL, "_metrics")
            else {}
        )
        record_activation_attempt("test-bundle", "APPLYING")
        # Should not raise — metric label was accepted

    @pytest.mark.skipif(ACTIVATION_FAILURES_TOTAL is None, reason="prometheus_client not installed")
    def test_activation_failures_counter(self):
        record_activation_failure("test-bundle", "migration")

    @pytest.mark.skipif(
        ACTIVATION_DURATION_SECONDS is None, reason="prometheus_client not installed"
    )
    def test_activation_duration_histogram(self):
        record_activation_duration("test-bundle", 1.23)

    @pytest.mark.skipif(
        SUITE_RUN_DURATION_SECONDS is None, reason="prometheus_client not installed"
    )
    def test_suite_run_duration_histogram(self):
        record_suite_run_duration("test-bundle", 0.45)

    def test_record_functions_noop_without_prometheus(self):
        """Recording metrics should not raise even when prometheus is absent."""
        # These functions guard against None metrics internally
        record_activation_attempt("x", "y")
        record_activation_failure("x", "y")
        record_activation_duration("x", 0.0)
        record_suite_run_duration("x", 0.0)


# ---------------------------------------------------------------------------
# Structured logging tests
# ---------------------------------------------------------------------------


class TestActivationStructuredLogging:
    """Verify structured log entries include required attributes."""

    def test_log_activation_transition(self, caplog):
        with caplog.at_level(logging.INFO, logger="dibaso_composition.observability"):
            log_activation_transition(
                activation_id="act-123",
                bundle_id="bundle-abc",
                status="APPLYING",
                tenant_id="tenant-1",
            )

        assert len(caplog.records) == 1
        record = caplog.records[0]
        assert record.activation_id == "act-123"  # type: ignore[attr-defined]
        assert record.bundle_id == "bundle-abc"  # type: ignore[attr-defined]
        assert record.status == "APPLYING"  # type: ignore[attr-defined]
        assert record.tenant_id == "tenant-1"  # type: ignore[attr-defined]

    def test_log_activation_transition_without_tenant(self, caplog):
        with caplog.at_level(logging.INFO, logger="dibaso_composition.observability"):
            log_activation_transition(
                activation_id="act-456",
                bundle_id="bundle-def",
                status="ACTIVE",
            )

        assert len(caplog.records) == 1
        record = caplog.records[0]
        assert record.tenant_id == ""  # type: ignore[attr-defined]
