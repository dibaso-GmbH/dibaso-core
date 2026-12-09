"""Runtime services never connect as the database owner, so row-level security applies."""

from pathlib import Path

import pytest
import yaml

_COMPOSE = yaml.safe_load(
    (Path(__file__).resolve().parents[2] / "compose" / "docker-compose.yml").read_text()
)


@pytest.mark.parametrize(
    ("service", "role"),
    [
        ("core-api", "dibaso_app"),
        ("agent-api", "dibaso_app"),
        ("mcp-server", "dibaso_app"),
        ("job-worker", "dibaso_worker"),
    ],
)
def test_runtime_service_database_role(service: str, role: str) -> None:
    assert _COMPOSE["services"][service]["environment"]["DATABASE_USER"].endswith(f":-{role}}}")
