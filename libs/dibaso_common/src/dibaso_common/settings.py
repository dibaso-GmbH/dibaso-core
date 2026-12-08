"""Settings lookup: environment variable first, then ``settings.toml`` (read once per process), then the default."""

import os
import tomllib
from typing import Any

_SETTINGS: dict[str, str] | None = None


def load_toml() -> dict[str, Any]:
    """The whole ``settings.toml`` at ``DIBASO_SETTINGS``; empty when missing or unreadable."""
    try:
        with open(os.getenv("DIBASO_SETTINGS", "settings.toml"), "rb") as f:
            return tomllib.load(f)
    except OSError, ValueError:
        return {}


def _flat_settings() -> dict[str, str]:
    """``FIELD`` -> value for every field of every table except ``[database]`` and ``[ai]``.

    Section names are ignored: ``[keycloak] keycloak_url`` becomes ``KEYCLOAK_URL``. The two skipped
    sections have their own loaders (``load_database_dsn`` and the AI runtime config).
    """
    global _SETTINGS
    if _SETTINGS is None:
        _SETTINGS = {}
        for key, value in load_toml().items():
            if not isinstance(value, dict):
                _SETTINGS[key.upper()] = str(value)
            elif key not in {"database", "ai"}:
                _SETTINGS.update(
                    {sub.upper(): str(v) for sub, v in value.items() if not isinstance(v, dict)}
                )
    return _SETTINGS


def get_setting(env_name: str, default: str = "") -> str:
    """Environment variable *env_name*, else the settings.toml field whose upper-cased name matches, else *default*."""
    env_value = os.environ.get(env_name)
    if env_value is not None:
        return env_value
    return _flat_settings().get(env_name, default)


def get_bool(env_name: str, default: bool = False) -> bool:
    return get_setting(env_name, str(default).lower()).strip().lower() in {"1", "true", "yes", "on"}


def get_int(env_name: str, default: int = 0) -> int:
    try:
        return int(get_setting(env_name, str(default)))
    except ValueError:
        return default


def get_float(env_name: str, default: float = 0.0) -> float:
    try:
        return float(get_setting(env_name, str(default)))
    except ValueError:
        return default
