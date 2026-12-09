"""The example env and the dev-secure overlay let ui-shell call core-api at http://core-api:8010 (plan 193 BUG-20)."""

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
)["services"]["core-api"]["environment"]


@pytest.mark.parametrize("overlay", [{}, DEV_SECURE], ids=["env-example", "dev-secure"])
def test_ui_shell_reaches_core_api_over_internal_http(monkeypatch, overlay) -> None:
    env = {**ENV_EXAMPLE, **overlay}
    for key in ("DIBASO_ENFORCE_HTTPS_REDIRECT", "DIBASO_ALLOWED_HOSTS"):
        monkeypatch.setenv(key, env[key])
    app = FastAPI()
    app.get("/health")(lambda: {"status": "ok"})
    configure_http_security(app)
    response = TestClient(app, base_url="http://core-api:8010").get(
        "/health", follow_redirects=False
    )
    assert response.status_code == 200
