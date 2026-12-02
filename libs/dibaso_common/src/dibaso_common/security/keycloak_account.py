from __future__ import annotations

from dataclasses import dataclass

from ..settings import get_setting


@dataclass(frozen=True, slots=True)
class KeycloakAccountLinks:
    account_console_url: str
    password_reset_url: str
    email_update_url: str


def keycloak_account_links() -> KeycloakAccountLinks:
    """Build user-facing Keycloak account URLs for the configured realm."""
    base = get_setting("KEYCLOAK_URL", "http://keycloak:8080").rstrip("/")
    realm = get_setting("KEYCLOAK_REALM", "dibaso")
    account = f"{base}/realms/{realm}/account"
    return KeycloakAccountLinks(
        account_console_url=account,
        password_reset_url=f"{account}/#/security/signingin",
        email_update_url=f"{account}/#/personal-info",
    )
