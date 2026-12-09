"""Startup check that refuses dev auth or disabled audience checks outside local/dev/test."""

from ..settings import get_setting


def is_local_environment() -> bool:
    return get_setting("DIBASO_ENV", "local").strip().lower() in {
        "local",
        "dev",
        "development",
        "test",
        "ci",
    }


def enforce_safe_auth_configuration() -> None:
    if get_setting("DIBASO_ALLOW_INSECURE_AUTH", "false").lower() == "true":
        return

    auth_mode = get_setting("DIBASO_AUTH_MODE", "keycloak").strip().lower()
    verify_audience = get_setting("KEYCLOAK_VERIFY_AUDIENCE", "true").strip().lower() == "true"

    if is_local_environment():
        return

    if auth_mode == "dev":
        raise RuntimeError("DIBASO_AUTH_MODE=dev is only permitted in local/dev/test environments.")
    if not verify_audience:
        raise RuntimeError(
            "KEYCLOAK_VERIFY_AUDIENCE=false is not allowed outside local/dev/test environments."
        )
