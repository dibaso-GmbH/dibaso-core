"""Garage starts only with the `storage` compose profile and no other service waits for it (plan 193 D10-A)."""

from pathlib import Path

import yaml

COMPOSE = Path(__file__).resolve().parents[2] / "compose" / "docker-compose.yml"
SERVICES = yaml.safe_load(COMPOSE.read_text(encoding="utf-8"))["services"]
GARAGE = {"garage", "garage-bootstrap"}


def test_garage_is_opt_in() -> None:
    assert [SERVICES[name].get("profiles") for name in GARAGE] == [["storage"]] * 2
    waiting = [
        n for n, s in SERVICES.items() if n not in GARAGE and GARAGE & set(s.get("depends_on", {}))
    ]
    assert waiting == []
