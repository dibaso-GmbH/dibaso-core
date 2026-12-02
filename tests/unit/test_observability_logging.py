import logging

from dibaso_common.observability.context import bind_request_context, clear_request_context
from dibaso_common.observability.logging import DibasoJsonFormatter


def test_json_formatter_contains_expected_fields():
    bind_request_context(
        request_id="req1",
        trace_id="trc1",
        span_id="spn1",
        service_name="svc",
        route="/x",
        method="GET",
    )
    try:
        record = logging.LogRecord(
            "test", logging.INFO, __file__, 1, "hello", args=(), exc_info=None
        )
        record.event = "unit_test"
        record.status_code = 200
        record.duration_ms = 12.3
        formatter = DibasoJsonFormatter(service_name="svc")
        out = formatter.format(record)
        assert '"request_id":"req1"' in out
        assert '"trace_id":"trc1"' in out
        assert '"event":"unit_test"' in out
        assert '"status_code":200' in out
    finally:
        clear_request_context()
