from __future__ import annotations
from dibaso_common.observability import log_call

import time
from dataclasses import dataclass
from typing import Any, Mapping

import httpx

from ..errors import AppError

try:  # pragma: no cover - depends on optional runtime dependency
    from jose import jwt  # type: ignore[import-not-found]
except ModuleNotFoundError:  # pragma: no cover - exercised in lightweight test environments
    jwt = None


@dataclass(frozen=True, slots=True)
class KeycloakConfig:
    base_url: str
    realm: str
    client_id: str
    verify_audience: bool = True


class _OidcCache:
    def __init__(self) -> None:
        self._jwks: dict[str, Any] | None = None
        self._issuer: str | None = None
        self._expires_at: float = 0.0

    @log_call("get")
    async def get(self, cfg: KeycloakConfig) -> tuple[str, dict[str, Any]]:
        now = time.time()
        if self._jwks is not None and self._issuer is not None and now < self._expires_at:
            return self._issuer, self._jwks

        async with httpx.AsyncClient(timeout=5.0) as client:
            well_known = (
                f"{cfg.base_url.rstrip('/')}/realms/{cfg.realm}/.well-known/openid-configuration"
            )
            r = await client.get(well_known)
            r.raise_for_status()
            oidc = r.json()
            jwks_uri = oidc["jwks_uri"]
            issuer = oidc["issuer"]

            r2 = await client.get(jwks_uri)
            r2.raise_for_status()
            jwks = r2.json()

        self._issuer = issuer
        self._jwks = jwks
        self._expires_at = now + 600  # 10 minutes
        return issuer, jwks


_OIDC_CACHE = _OidcCache()


def _require_jose() -> None:
    if jwt is None:
        raise AppError(
            code="AUTH_DEPENDENCY_MISSING",
            message="python-jose is required when DIBASO_AUTH_MODE=keycloak.",
        )


def _select_jwk(token: str, jwks: Mapping[str, Any]) -> Mapping[str, Any]:
    _require_jose()
    headers = jwt.get_unverified_header(token)
    kid = headers.get("kid")
    if not kid:
        raise AppError(code="AUTH_INVALID_TOKEN", message="Missing kid header")

    keys = jwks.get("keys", [])
    if not isinstance(keys, list):
        raise AppError(code="AUTH_INVALID_TOKEN", message="Invalid JWKS format")

    key = next((k for k in keys if isinstance(k, dict) and k.get("kid") == kid), None)
    if not key:
        raise AppError(code="AUTH_INVALID_TOKEN", message="Unknown kid")
    return key


@log_call("decode_and_verify_jwt")
async def decode_and_verify_jwt(token: str, cfg: KeycloakConfig) -> Mapping[str, Any]:
    """Decode and verify a Keycloak-issued JWT (RS256)."""
    _require_jose()
    issuer, jwks = await _OIDC_CACHE.get(cfg)
    jwk = _select_jwk(token, jwks)

    options = {"verify_aud": cfg.verify_audience}

    try:
        return jwt.decode(
            token,
            jwk,
            algorithms=["RS256"],
            audience=cfg.client_id if cfg.verify_audience else None,
            issuer=issuer,
            options=options,
        )
    except Exception as e:
        raise AppError(code="AUTH_INVALID_TOKEN", message=str(e)) from e
