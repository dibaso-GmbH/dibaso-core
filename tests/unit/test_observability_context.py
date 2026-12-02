from __future__ import annotations

from dibaso_common.observability.context import (
    bind_request_context,
    clear_request_context,
    current_request_id,
    current_trace_id,
)


def test_request_context_roundtrip() -> None:
    bind_request_context(
        request_id="req-1", trace_id="trace-1", span_id="span-1", service_name="svc"
    )
    assert current_request_id() == "req-1"
    assert current_trace_id() == "trace-1"
    clear_request_context()
    assert current_request_id() is None
    assert current_trace_id() is None
