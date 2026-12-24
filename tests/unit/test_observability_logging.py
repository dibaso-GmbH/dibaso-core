import logging
import uuid
from dataclasses import dataclass
from enum import Enum

import pytest
from dibaso_common.observability.context import bind_request_context, clear_request_context
from dibaso_common.observability.logging import DibasoJsonFormatter, format_json_log_record

FIELDS = dict(
    timestamp="t",
    level="INFO",
    logger_name="l",
    event="e",
    message="m",
    service="s",
    version="v",
    environment="env",
)
HEAD = '{"timestamp":"t","level":"INFO","logger":"l","event":"e","message":"m","service":"s","version":"v","environment":"env","request_id":null,"trace_id":null,"route":null,"method":null,"principal_type":null'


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


@pytest.mark.parametrize(
    ("extra", "tail"),
    [
        ({"duration_ms": 12}, ',"status_code":null,"duration_ms":12.0}'),
        ({"duration_ms": 1e-07}, ',"status_code":null,"duration_ms":1e-7}'),
        ({"duration_ms": -1.5e-05}, ',"status_code":null,"duration_ms":-0.000015}'),
        ({"duration_ms": 1e16}, ',"status_code":null,"duration_ms":1e+16}'),
        ({"duration_ms": float("nan")}, ',"status_code":null,"duration_ms":null}'),
        ({"status_code": True}, ',"status_code":1,"duration_ms":null}'),
        (
            {"payload": '{"b": 1e-07, "a": 1180591620717411303424}'},
            ',"status_code":null,"duration_ms":null,"payload":{"b":1e-07,"a":1180591620717411303424}}',
        ),
        ({"payload": "{bad"}, ',"status_code":null,"duration_ms":null}'),
        ({"payload": '{"x": NaN}'}, ',"status_code":null,"duration_ms":null}'),
        ({"exc_info": "line\n"}, ',"status_code":null,"duration_ms":null,"exc_info":"line\\n"}'),
    ],
)
def test_python_formatter_writes_the_text_of_the_rust_formatter(extra, tail):
    assert format_json_log_record(**FIELDS, **extra) == HEAD + tail


@pytest.mark.parametrize("status_code", [-1, 70000])
def test_python_formatter_refuses_a_status_code_outside_u16(status_code):
    with pytest.raises(OverflowError):
        format_json_log_record(**FIELDS, status_code=status_code)


@dataclass
class Creds:
    password: str


class Key(str, Enum):
    PASSWORD = "password"


def test_formatter_writes_a_payload_value_that_is_not_json_and_masks_its_secrets():
    record = logging.LogRecord("test", logging.INFO, __file__, 1, "hello", args=(), exc_info=None)
    record.payload = {"id": uuid.UUID(int=1), "creds": Creds("hunter2hunter")}
    record.payload[Key.PASSWORD] = "hunter2hunter"
    out = DibasoJsonFormatter(service_name="svc").format(record)
    assert '"id":"00000000-0000-0000-0000-000000000001"' in out
    assert '"creds":"<Creds>"' in out
    assert "hunter2hunter" not in out
