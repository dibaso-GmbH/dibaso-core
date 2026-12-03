"""Backend-only Keycloak Admin adapter.

Implements the minimum subset of the Keycloak Admin REST API needed by
`apps/core_api/settings_api.py`:

* OAuth2 client_credentials grant (cached with safety margin).
* `users?email=` lookup → returns Keycloak user_id (`sub`).
* `users/{id}/execute-actions-email` for password reset and email update flows.

The adapter is intentionally narrow and protocol-typed so unit tests can
substitute an in-memory fake without touching the network.

Env vars (all optional except in `keycloak` auth mode):

* ``KEYCLOAK_URL``                 — defaults to ``http://keycloak:8080``
* ``KEYCLOAK_REALM``               — user realm; default ``dibaso``
* ``KEYCLOAK_ADMIN_REALM``         — admin token realm; defaults to KEYCLOAK_REALM
* ``KEYCLOAK_ADMIN_CLIENT_ID``     — required at runtime when admin flow is used
* ``KEYCLOAK_ADMIN_CLIENT_SECRET`` — required at runtime when admin flow is used
* ``KEYCLOAK_ACTION_LINK_TTL``     — action-link validity in seconds, default 3600
"""

from __future__ import annotations

import time
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Protocol

import httpx

from ..errors import AppError
from ..settings import get_setting

__all__ = [
    "KeycloakAdminConfig",
    "KeycloakAdminClient",
    "KeycloakAdminClientProtocol",
    "load_admin_config",
    "mask_email",
]


# ── Email masking ─────────────────────────────────────────────────────────────


def mask_email(email: str | None) -> str | None:
    """Mask an email for audit payloads.

    ``jane.doe@example.com`` -> ``j***e@example.com``. Returns ``None`` for
    falsy input. Local parts of length 1 are masked entirely.
    """
    if not email or "@" not in email:
        return email
    local, _, domain = email.partition("@")
    if len(local) <= 1:
        return f"*@{domain}"
    if len(local) == 2:
        return f"{local[0]}*@{domain}"
    return f"{local[0]}***{local[-1]}@{domain}"


# ── Config ────────────────────────────────────────────────────────────────────


@dataclass(frozen=True, slots=True)
class KeycloakAdminConfig:
    base_url: str
    user_realm: str
    admin_realm: str
    client_id: str
    client_secret: str
    action_link_ttl: int


def load_admin_config() -> KeycloakAdminConfig:
    base = str(get_setting("KEYCLOAK_URL", "http://keycloak:8080")).rstrip("/")
    user_realm = str(get_setting("KEYCLOAK_REALM", "dibaso"))
    admin_realm = str(get_setting("KEYCLOAK_ADMIN_REALM", user_realm))
    cid = get_setting("KEYCLOAK_ADMIN_CLIENT_ID", "")
    secret = get_setting("KEYCLOAK_ADMIN_CLIENT_SECRET", "")
    ttl_raw = get_setting("KEYCLOAK_ACTION_LINK_TTL", 3600)
    try:
        ttl = int(ttl_raw)
    except TypeError, ValueError:
        ttl = 3600
    return KeycloakAdminConfig(
        base_url=base,
        user_realm=user_realm,
        admin_realm=admin_realm,
        client_id=str(cid),
        client_secret=str(secret),
        action_link_ttl=ttl,
    )


# ── Protocol (tests substitute this) ──────────────────────────────────────────


class KeycloakAdminClientProtocol(Protocol):
    async def find_user_id_by_email(self, email: str) -> str | None: ...

    async def execute_actions_email(
        self,
        *,
        user_id: str,
        actions: list[str],
        lifespan_seconds: int | None = None,
        redirect_uri: str | None = None,
    ) -> None: ...

    async def update_user_email(self, *, user_id: str, new_email: str) -> None: ...


# ── HTTP implementation ───────────────────────────────────────────────────────


class _AdminToken:
    """Cached client_credentials access token with safety margin."""

    def __init__(self) -> None:
        self._token: str | None = None
        self._expires_at: float = 0.0

    def invalidate(self) -> None:
        self._token = None
        self._expires_at = 0.0

    async def get(self, http: httpx.AsyncClient, cfg: KeycloakAdminConfig) -> str:
        now = time.time()
        if self._token and now < self._expires_at:
            return self._token
        if not cfg.client_id or not cfg.client_secret:
            raise AppError("SETTINGS_KEYCLOAK_FORBIDDEN")
        url = f"{cfg.base_url}/realms/{cfg.admin_realm}/protocol/openid-connect/token"
        try:
            r = await http.post(
                url,
                data={
                    "grant_type": "client_credentials",
                    "client_id": cfg.client_id,
                    "client_secret": cfg.client_secret,
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
        except httpx.HTTPError as e:
            raise AppError("SETTINGS_KEYCLOAK_UNAVAILABLE", meta={"detail": str(e)}) from e
        if r.status_code in (401, 403):
            raise AppError("SETTINGS_KEYCLOAK_FORBIDDEN")
        if r.status_code >= 500:
            raise AppError("SETTINGS_KEYCLOAK_UNAVAILABLE", meta={"status": r.status_code})
        if r.status_code != 200:
            raise AppError(
                "SETTINGS_ACCOUNT_ACTION_FAILED",
                meta={"status": r.status_code, "phase": "token"},
            )
        body = r.json()
        token = body.get("access_token")
        expires_in = int(body.get("expires_in", 60))
        if not token:
            raise AppError("SETTINGS_KEYCLOAK_FORBIDDEN")
        self._token = token
        # 15s safety margin
        self._expires_at = now + max(10, expires_in - 15)
        return token


@dataclass(slots=True)
class KeycloakAdminClient:
    """Concrete httpx-backed Keycloak admin client.

    The instance is process-singleton in :mod:`apps.core_api.settings_api`.
    """

    config: KeycloakAdminConfig
    _token: _AdminToken = None  # type: ignore[assignment]
    _client: httpx.AsyncClient | None = None

    def __post_init__(self) -> None:
        if self._token is None:
            self._token = _AdminToken()

    @property
    def admin_base(self) -> str:
        return f"{self.config.base_url}/admin/realms/{self.config.user_realm}"

    def _http(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=10.0)
        return self._client

    async def _auth_headers(self) -> dict[str, str]:
        token = await self._token.get(self._http(), self.config)
        return {"Authorization": f"Bearer {token}"}

    async def _request(self, method: str, path: str, **kwargs: Any) -> httpx.Response:
        headers = await self._auth_headers()
        headers.update(kwargs.pop("headers", {}))
        try:
            r = await self._http().request(
                method, f"{self.admin_base}{path}", headers=headers, **kwargs
            )
        except httpx.HTTPError as e:
            raise AppError("SETTINGS_KEYCLOAK_UNAVAILABLE", meta={"detail": str(e)}) from e
        # If admin token expired mid-flight, invalidate cache and let caller retry once.
        if r.status_code == 401:
            self._token.invalidate()
        return r

    async def find_user_id_by_email(self, email: str) -> str | None:
        r = await self._request("GET", "/users", params={"email": email, "exact": "true"})
        if r.status_code in (401, 403):
            raise AppError("SETTINGS_KEYCLOAK_FORBIDDEN")
        if r.status_code >= 500:
            raise AppError("SETTINGS_KEYCLOAK_UNAVAILABLE", meta={"status": r.status_code})
        if r.status_code != 200:
            raise AppError(
                "SETTINGS_ACCOUNT_ACTION_FAILED",
                meta={"status": r.status_code, "phase": "lookup"},
            )
        users = r.json()
        if not isinstance(users, list) or not users:
            return None
        first = users[0]
        return first.get("id") if isinstance(first, Mapping) else None

    async def execute_actions_email(
        self,
        *,
        user_id: str,
        actions: list[str],
        lifespan_seconds: int | None = None,
        redirect_uri: str | None = None,
    ) -> None:
        ttl = lifespan_seconds or self.config.action_link_ttl
        params: dict[str, str | int] = {"lifespan": ttl}
        if redirect_uri:
            params["redirect_uri"] = redirect_uri
        r = await self._request(
            "PUT",
            f"/users/{user_id}/execute-actions-email",
            params=params,
            json=actions,
            headers={"Content-Type": "application/json"},
        )
        if r.status_code in (401, 403):
            raise AppError("SETTINGS_KEYCLOAK_FORBIDDEN")
        if r.status_code == 404:
            raise AppError("SETTINGS_SUBJECT_NOT_FOUND", meta={"user_id": user_id})
        if r.status_code >= 500:
            raise AppError("SETTINGS_KEYCLOAK_UNAVAILABLE", meta={"status": r.status_code})
        if r.status_code not in (200, 204):
            raise AppError(
                "SETTINGS_ACCOUNT_ACTION_FAILED",
                meta={"status": r.status_code, "phase": "execute_actions"},
            )

    async def update_user_email(self, *, user_id: str, new_email: str) -> None:
        r = await self._request(
            "PUT",
            f"/users/{user_id}",
            json={"email": new_email, "emailVerified": False},
            headers={"Content-Type": "application/json"},
        )
        if r.status_code in (401, 403):
            raise AppError("SETTINGS_KEYCLOAK_FORBIDDEN")
        if r.status_code == 404:
            raise AppError("SETTINGS_SUBJECT_NOT_FOUND", meta={"user_id": user_id})
        if r.status_code >= 500:
            raise AppError("SETTINGS_KEYCLOAK_UNAVAILABLE", meta={"status": r.status_code})
        if r.status_code not in (200, 204):
            raise AppError(
                "SETTINGS_ACCOUNT_ACTION_FAILED",
                meta={"status": r.status_code, "phase": "update_email"},
            )

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None
