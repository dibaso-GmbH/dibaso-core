"""Backend-only Keycloak Admin REST adapter for ``apps/core_api/settings_api.py``.

Uses a cached client_credentials token, ``users/{id}`` for e-mail changes and
``users/{id}/execute-actions-email`` for password reset and e-mail verification. Settings:
``KEYCLOAK_URL``, ``KEYCLOAK_REALM``, ``KEYCLOAK_ADMIN_REALM`` (defaults to the user realm),
``KEYCLOAK_ADMIN_CLIENT_ID`` and ``KEYCLOAK_ADMIN_CLIENT_SECRET`` (required when the admin flow
runs) and ``KEYCLOAK_ACTION_LINK_TTL`` (seconds, default 3600).
"""

import time
from dataclasses import dataclass, field
from typing import Any, Protocol

import httpx

from ..errors import AppError
from ..settings import get_int, get_setting


def mask_email(email: str | None) -> str | None:
    """``jane.doe@example.com`` -> ``j***e@example.com``; input without ``@`` is returned unchanged."""
    if not email or "@" not in email:
        return email
    local, _, domain = email.partition("@")
    if len(local) <= 1:
        return f"*@{domain}"
    if len(local) == 2:
        return f"{local[0]}*@{domain}"
    return f"{local[0]}***{local[-1]}@{domain}"


@dataclass(frozen=True, slots=True)
class KeycloakAdminConfig:
    base_url: str
    user_realm: str
    admin_realm: str
    client_id: str
    client_secret: str
    action_link_ttl: int


def load_admin_config() -> KeycloakAdminConfig:
    user_realm = get_setting("KEYCLOAK_REALM", "dibaso")
    return KeycloakAdminConfig(
        base_url=get_setting("KEYCLOAK_URL", "http://keycloak:8080").rstrip("/"),
        user_realm=user_realm,
        admin_realm=get_setting("KEYCLOAK_ADMIN_REALM", user_realm),
        client_id=get_setting("KEYCLOAK_ADMIN_CLIENT_ID"),
        client_secret=get_setting("KEYCLOAK_ADMIN_CLIENT_SECRET"),
        action_link_ttl=get_int("KEYCLOAK_ACTION_LINK_TTL", 3600),
    )


class KeycloakAdminClientProtocol(Protocol):
    async def execute_actions_email(self, *, user_id: str, actions: list[str]) -> None: ...

    async def update_user_email(self, *, user_id: str, new_email: str) -> None: ...


def _raise_for_status(
    r: httpx.Response, phase: str, *, ok: tuple[int, ...] = (200,), user_id: str | None = None
) -> None:
    status = r.status_code
    if status in ok:
        return
    if status in (401, 403):
        raise AppError("SETTINGS_KEYCLOAK_FORBIDDEN")
    if status == 404 and user_id is not None:
        raise AppError("SETTINGS_SUBJECT_NOT_FOUND", meta={"user_id": user_id})
    if status >= 500:
        raise AppError("SETTINGS_KEYCLOAK_UNAVAILABLE", meta={"status": status})
    raise AppError("SETTINGS_ACCOUNT_ACTION_FAILED", meta={"status": status, "phase": phase})


class _AdminToken:
    def __init__(self) -> None:
        self._token: str | None = None
        self._expires_at = 0.0

    def invalidate(self) -> None:
        self._token = None
        self._expires_at = 0.0

    async def get(self, http: httpx.AsyncClient, cfg: KeycloakAdminConfig) -> str:
        """The cached token, refreshed 15 s (at least 10 s of lifetime) before it expires."""
        now = time.time()
        if self._token and now < self._expires_at:
            return self._token
        if not cfg.client_id or not cfg.client_secret:
            raise AppError("SETTINGS_KEYCLOAK_FORBIDDEN")
        try:
            r = await http.post(
                f"{cfg.base_url}/realms/{cfg.admin_realm}/protocol/openid-connect/token",
                data={
                    "grant_type": "client_credentials",
                    "client_id": cfg.client_id,
                    "client_secret": cfg.client_secret,
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
        except httpx.HTTPError as e:
            raise AppError("SETTINGS_KEYCLOAK_UNAVAILABLE", meta={"detail": str(e)}) from e
        _raise_for_status(r, "token")
        body = r.json()
        token = body.get("access_token")
        if not token:
            raise AppError("SETTINGS_KEYCLOAK_FORBIDDEN")
        self._token = token
        self._expires_at = now + max(10, int(body.get("expires_in", 60)) - 15)
        return token


@dataclass(slots=True)
class KeycloakAdminClient:
    config: KeycloakAdminConfig
    _token: _AdminToken = field(default_factory=_AdminToken)
    _client: httpx.AsyncClient | None = None

    async def _request(self, method: str, path: str, **kwargs: Any) -> httpx.Response:
        """Admin API call; a 401 drops the cached token so the next call fetches a new one."""
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=10.0)
        token = await self._token.get(self._client, self.config)
        try:
            r = await self._client.request(
                method,
                f"{self.config.base_url}/admin/realms/{self.config.user_realm}{path}",
                headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
                **kwargs,
            )
        except httpx.HTTPError as e:
            raise AppError("SETTINGS_KEYCLOAK_UNAVAILABLE", meta={"detail": str(e)}) from e
        if r.status_code == 401:
            self._token.invalidate()
        return r

    async def execute_actions_email(self, *, user_id: str, actions: list[str]) -> None:
        r = await self._request(
            "PUT",
            f"/users/{user_id}/execute-actions-email",
            params={"lifespan": self.config.action_link_ttl},
            json=actions,
        )
        _raise_for_status(r, "execute_actions", ok=(200, 204), user_id=user_id)

    async def update_user_email(self, *, user_id: str, new_email: str) -> None:
        r = await self._request(
            "PUT", f"/users/{user_id}", json={"email": new_email, "emailVerified": False}
        )
        _raise_for_status(r, "update_email", ok=(200, 204), user_id=user_id)

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None
