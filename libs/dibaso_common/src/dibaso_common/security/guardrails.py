from __future__ import annotations

from ..settings import get_setting


def enforce_safe_auth_configuration() -> None:
    """Refuse obviously unsafe auth settings outside local/test environments."""
    if get_setting("DIBASO_ALLOW_INSECURE_AUTH", "false").lower() == "true":
        return

    env = get_setting("DIBASO_ENV", "local").strip().lower()
    auth_mode = get_setting("DIBASO_AUTH_MODE", "keycloak").strip().lower()
    verify_audience = get_setting("KEYCLOAK_VERIFY_AUDIENCE", "true").strip().lower() == "true"

    if env in {"local", "dev", "development", "test", "ci"}:
        return

    if auth_mode == "dev":
        raise RuntimeError("DIBASO_AUTH_MODE=dev is only permitted in local/dev/test environments.")
    if not verify_audience:
        raise RuntimeError(
            "KEYCLOAK_VERIFY_AUDIENCE=false is not allowed outside local/dev/test environments."
        )
