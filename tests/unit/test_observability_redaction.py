import uuid
from collections import deque
from dataclasses import dataclass
from datetime import UTC, datetime, time
from decimal import Decimal
from enum import Enum
from pathlib import PurePath

from dibaso_common.errors import AppError, app_error_handler, app_error_status_code
from dibaso_common.observability.redaction import redact_mapping
from starlette.requests import Request


@dataclass
class Creds:
    password: str


class Key(str, Enum):
    PASSWORD = "password"


class Level(Enum):
    LOW = 1


NOT_JSON = {
    "id": uuid.UUID(int=1),
    "amount": Decimal("1.10"),
    "at": datetime(2026, 12, 24, tzinfo=UTC),
    "start": time(8, 30),
    "level": Level.LOW,
    "path": PurePath("a/b"),
    "queue": deque([{"password": "hunter2hunter"}]),
    "creds": Creds("hunter2hunter"),
    Key.PASSWORD: "hunter2hunter",
}


def test_redacts_sensitive_fields():
    payload = {
        "authorization": "Bearer secret-token",
        "iban": "DE89370400440532013000",
        "safe": "ok",
    }
    redacted = redact_mapping(payload, mode="mask", preview_chars=4)
    assert redacted["safe"] == "ok"
    assert redacted["authorization"] != payload["authorization"]
    assert "secret" not in redacted["authorization"]
    assert redacted["iban"] != payload["iban"]


def test_a_value_that_is_not_json_becomes_text_or_its_type_name():
    assert redact_mapping(NOT_JSON | {PurePath("password"): "hunter2hunter"}) == {
        "id": "00000000-0000-0000-0000-000000000001",
        "amount": "1.10",
        "at": "2026-12-24 00:00:00+00:00",
        "start": "08:30:00",
        "level": "Level.LOW",
        "path": "a/b",
        "queue": [{"password": "hunt…*********"}],
        "creds": "<Creds>",
        Key.PASSWORD: "hunt…*********",
        PurePath("password"): "hunt…*********",
    }


async def test_error_envelope_keeps_the_status_and_masks_values_that_are_not_json():
    error = AppError("EINVOICE_UNSAFE_XML", meta=NOT_JSON)
    response = await app_error_handler(Request({"type": "http", "headers": []}), error)
    assert response.status_code == app_error_status_code(error)
    assert b"hunter2hunter" not in response.body
