"""Service images run as uid/gid 10001 and declare a HEALTHCHECK that compose does not contradict (plan 191 F_containers)."""

from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[2]
DOCKERFILES = sorted([*REPO.glob("apps/*/Dockerfile"), *REPO.glob("apps/mocks/*/Dockerfile")])
COMPOSE = yaml.safe_load((REPO / "compose" / "docker-compose.yml").read_text(encoding="utf-8"))


@pytest.mark.parametrize("path", DOCKERFILES, ids=lambda p: str(p.parent.relative_to(REPO)))
def test_image_runs_as_10001_with_healthcheck(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    assert "\nUSER 10001:10001\n" in text
    assert "\nHEALTHCHECK " in text


@pytest.mark.parametrize(
    "name",
    [n for n, s in COMPOSE["services"].items() if "healthcheck" in s and "build" in s],
)
def test_compose_healthcheck_probes_the_image_healthcheck_url(name: str) -> None:
    service = COMPOSE["services"][name]
    url = service["healthcheck"]["test"][-1].split()[-1]
    assert url in (REPO / service["build"]["dockerfile"]).read_text(encoding="utf-8")
