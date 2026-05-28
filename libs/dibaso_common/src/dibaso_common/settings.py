"""Centralized settings loader for dibaso services.

Reads ``settings.toml`` once per process and caches the result.
Every value can be overridden by an equally-named environment variable.

Usage::

    from dibaso_common.settings import get_setting

    log_level = get_setting("DIBASO_LOG_LEVEL", "INFO")
    keycloak_url = get_setting("KEYCLOAK_URL", "http://keycloak:8080")
"""

from __future__ import annotations

import os
import tomllib
from pathlib import Path
from typing import Any


def _load_toml() -> dict[str, Any]:
    path_str = os.getenv("DIBASO_SETTINGS", "settings.toml")
    path = Path(path_str)
    if not path.exists():
        return {}
    try:
        with open(path, "rb") as f:
            return tomllib.load(f)
    except Exception:
        return {}


# Cached once per process.
_SETTINGS: dict[str, Any] | None = None


def _flat_settings() -> dict[str, str]:
    """Return a flat dict mapping env-var-style keys to string values.

    Walks all ``[section]`` tables in settings.toml and uppercases each
    field name to produce the matching env-var key.  Section names are
    purely organisational — only the field name determines the key.

    The ``[database]`` and ``[ai]`` sections are skipped because they
    have their own dedicated loaders with different key conventions
    (``load_database_dsn()`` and the AI runtime config respectively).

    Example::

        [keycloak]
        keycloak_url = "http://keycloak:8080"

        → {"KEYCLOAK_URL": "http://keycloak:8080"}
    """
    global _SETTINGS
    if _SETTINGS is not None:
        return _SETTINGS

    data = _load_toml()
    flat: dict[str, str] = {}
    # Sections with their own dedicated loaders — skip.
    skip_sections = {"database", "ai"}
    for key, value in data.items():
        if isinstance(value, dict):
            if key in skip_sections:
                continue
            for subkey, subval in value.items():
                if isinstance(subval, dict):
                    continue
                flat[subkey.upper()] = str(subval)
        else:
            flat[key.upper()] = str(value)
    _SETTINGS = flat
    return flat


def get_setting(env_name: str, default: str = "") -> str:
    """Return the value of *env_name* from the environment or settings.toml.

    Resolution order (highest wins):
      1. Environment variable *env_name*
      2. Matching key in settings.toml (section_field → SECTION_FIELD)
      3. *default*
    """
    env_value = os.environ.get(env_name)
    if env_value is not None:
        return env_value
    return _flat_settings().get(env_name, default)


def get_bool(env_name: str, default: bool = False) -> bool:
    """Return a boolean setting."""
    val = get_setting(env_name, str(default).lower())
    return val.strip().lower() in {"1", "true", "yes", "on"}


def get_int(env_name: str, default: int = 0) -> int:
    """Return an integer setting."""
    val = get_setting(env_name, str(default))
    try:
        return int(val)
    except (ValueError, TypeError):
        return default


def get_float(env_name: str, default: float = 0.0) -> float:
    """Return a float setting."""
    val = get_setting(env_name, str(default))
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


def reload_settings() -> None:
    """Force-reload settings from disk (useful for tests)."""
    global _SETTINGS
    _SETTINGS = None
