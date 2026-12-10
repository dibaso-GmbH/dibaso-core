"""The example env and the dev-secure overlay let ui-shell call core-api at http://core-api:8010 (plan 193 BUG-20) and each image HEALTHCHECK reach its service on localhost (plan 191 F_containers)."""

from pathlib import Path

import pytest
import yaml
from dibaso_common.http_security import configure_http_security
from fastapi import FastAPI
from fastapi.testclient import TestClient

REPO = Path(__file__).resolve().parents[2]
ENV_EXAMPLE = dict(
    line.split("=", 1)
    for line in (REPO / ".env.example").read_text(encoding="utf-8").splitlines()
    if line and not line.startswith("#")
)
DEV_SECURE = yaml.safe_load(
    (REPO / "compose" / "docker-compose.dev-secure.yml").read_text(encoding="utf-8")
)["services"]


def _health_status(monkeypatch, overlay: dict, base_url: str) -> int:
    env = {**ENV_EXAMPLE, **overlay}
    for key in ("DIBASO_ENFORCE_HTTPS_REDIRECT", "DIBASO_ALLOWED_HOSTS"):
        monkeypatch.setenv(key, env[key])
    app = FastAPI()
    app.get("/health")(lambda: {"status": "ok"})
    configure_http_security(app)
    return TestClient(app, base_url=base_url).get("/health", follow_redirects=False).status_code


@pytest.mark.parametrize(
    "overlay", [{}, DEV_SECURE["core-api"]["environment"]], ids=["env-example", "dev-secure"]
)
def test_ui_shell_reaches_core_api_over_internal_http(monkeypatch, overlay) -> None:
    assert _health_status(monkeypatch, overlay, "http://core-api:8010") == 200


@pytest.mark.parametrize(
    "service",
    ["core-api", "agent-api", "mcp-server", "enterprise-core-gateway", "enterprise-core-mock"],
)
def test_image_healthcheck_reaches_service_on_localhost(monkeypatch, service) -> None:
    assert _health_status(monkeypatch, DEV_SECURE[service]["environment"], "http://localhost") < 400
