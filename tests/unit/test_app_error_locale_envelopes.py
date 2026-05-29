"""Plan 160 E3 — locale-aware AppError envelope tests."""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from dibaso_common.error_messages import (
    clear_registered_messages,
    register_messages,
)
from dibaso_common.errors import AppError, register_exception_handlers


@pytest.fixture()
def client() -> TestClient:
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/framework-error")
    async def _framework_error() -> None:
        raise AppError("VALIDATION_INVALID")

    @app.get("/extension-error")
    async def _extension_error() -> None:
        raise AppError("CUSTOMER_LINKEDIN_INVALID_URL")

    @app.get("/boom")
    async def _boom() -> None:
        raise RuntimeError("unexpected")

    return TestClient(app, raise_server_exceptions=False)


def test_framework_error_localises_to_de(client: TestClient) -> None:
    resp = client.get("/framework-error", headers={"X-Locale": "de-DE"})
    body = resp.json()["error"]
    assert body["code"] == "VALIDATION_INVALID"
    assert body["locale"] == "de-DE"
    assert body["message"] == "Ein oder mehrere Felder sind ungültig."


def test_framework_error_localises_to_en(client: TestClient) -> None:
    resp = client.get("/framework-error", headers={"X-Locale": "en-US"})
    body = resp.json()["error"]
    assert body["message"] == "One or more fields are invalid."


def test_extension_error_localises_to_de(client: TestClient) -> None:
    clear_registered_messages()
    register_messages(
        owner="customer-linkedin-profile",
        locale="de",
        messages={"CUSTOMER_LINKEDIN_INVALID_URL": "Ungültige LinkedIn-URL."},
    )
    register_messages(
        owner="customer-linkedin-profile",
        locale="en",
        messages={"CUSTOMER_LINKEDIN_INVALID_URL": "Invalid LinkedIn URL."},
    )
    try:
        resp = client.get("/extension-error", headers={"X-Locale": "de-DE"})
        body = resp.json()["error"]
        assert body["code"] == "CUSTOMER_LINKEDIN_INVALID_URL"
        assert body["message"] == "Ungültige LinkedIn-URL."
    finally:
        clear_registered_messages()


def test_unhandled_exception_uses_internal_unexpected_code(client: TestClient) -> None:
    resp = client.get("/boom", headers={"X-Locale": "de-DE"})
    assert resp.status_code == 500
    body = resp.json()["error"]
    assert body["code"] == "INTERNAL_UNEXPECTED"
    assert body["message"] == "Ein unerwarteter interner Fehler ist aufgetreten."


def test_accept_language_negotiation(client: TestClient) -> None:
    resp = client.get("/framework-error", headers={"Accept-Language": "de-DE,de;q=0.9,en;q=0.5"})
    body = resp.json()["error"]
    assert body["message"] == "Ein oder mehrere Felder sind ungültig."
