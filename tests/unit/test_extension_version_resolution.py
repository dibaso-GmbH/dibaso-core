"""Plan 160 E0 — version constraint resolution tests."""

from __future__ import annotations

import pytest

from dibaso_composition.version_range import VersionConstraint, satisfies


@pytest.mark.parametrize(
    "version,spec,expected",
    [
        ("1.2.0", "^1.0", True),
        ("2.0.0", "^1.0", False),
        ("1.9.9", "^1.0", True),
        ("1.2.0", ">=1.0,<2.0", True),
        ("2.0.0", ">=1.0,<2.0", False),
        ("1.2.3", "==1.2.3", True),
        ("1.2.4", "==1.2.3", False),
        ("0.2.5", "^0.2", True),
        ("0.3.0", "^0.2", False),
        ("1.2.9", "~1.2", True),
        ("1.3.0", "~1.2", False),
        ("9.9.9", "*", True),
        ("9.9.9", None, True),
    ],
)
def test_satisfies(version: str, spec: str | None, expected: bool) -> None:
    assert satisfies(version, spec) is expected


def test_version_constraint_invalid_version_is_false() -> None:
    assert VersionConstraint(">=1.0").matches("not-a-version") is False
