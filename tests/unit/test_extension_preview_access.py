"""Extension preview routes need an authenticated principal and reject unsupported prompts with an AppError."""

import agent_api.main as agent_main
import core_api.main as core_main
import pytest
from fastapi.testclient import TestClient

BASE = "/v1/examples/extensions"


@pytest.mark.parametrize("app", [core_main.app, agent_main.app], ids=["core_api", "agent_api"])
@pytest.mark.parametrize(
    "method, path",
    [
        ("get", "/customer-notes/spec"),
        ("get", "/customer-bundle/spec"),
        ("post", "/customer-linkedin/from-prompt"),
        ("post", "/customer-vendor-bank-accounts/from-prompt"),
    ],
)
def test_preview_requires_authentication(monkeypatch, app, method, path) -> None:
    monkeypatch.setenv("DIBASO_AUTH_MODE", "keycloak")
    response = TestClient(app).request(method, BASE + path, json={"message": "customer notes"})
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "AUTH_MISSING_HEADER"


@pytest.mark.parametrize(
    "path, body",
    [
        ("/customer-notes/from-prompt", {"message": "add a fax number to vendors"}),
        ("/customer-linkedin/from-prompt", {"message": "add a fax number to vendors"}),
        ("/customer-bundle/from-prompts", {"messages": ["fax", "vendors"]}),
    ],
)
def test_unsupported_prompt_is_an_app_error(dev_auth_headers, path, body) -> None:
    response = TestClient(agent_main.app).post(BASE + path, json=body)
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "EXAMPLE_PROMPT_UNSUPPORTED"
