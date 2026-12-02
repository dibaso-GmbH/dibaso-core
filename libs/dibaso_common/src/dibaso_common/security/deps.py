from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any
from uuid import UUID

from fastapi import Depends, Header, Request
from fastapi.security.utils import get_authorization_scheme_param

from dibaso_common.observability import log_call

from ..errors import AppError
from ..locale import DEFAULT_LOCALE_CODE, get_locale_config, parse_accept_language
from ..observability import update_request_context
from ..settings import get_setting
from .keycloak import KeycloakConfig, decode_and_verify_jwt
from .security_context import SecurityContext

_DEV_DEFAULT_TENANT_ID = "00000000-0000-0000-0000-000000000001"
_DEV_DEFAULT_PRINCIPAL_ID = "00000000-0000-0000-0000-000000000010"
_ALLOWED_ACTIVATION_ROLES = ("platform_admin", "tenant_admin", "extension_admin")


def _parse_uuid(value: str | None) -> UUID | None:
    if not value:
        return None
    try:
        return UUID(value)
    except Exception:
        return None


def _split_tokens(value: str | None) -> list[str]:
    if not value:
        return []
    parts = value.replace(";", ",").split(",")
    out = [part.strip() for part in parts if part.strip()]
    if len(out) == 1 and " " in out[0]:
        out = [part.strip() for part in out[0].split() if part.strip()]
    return out


def _parse_uuid_list(raw: Any) -> tuple[UUID, ...]:
    if raw is None:
        return ()
    if isinstance(raw, str):
        values: Iterable[Any] = _split_tokens(raw)
    elif isinstance(raw, (list, tuple, set, frozenset)):
        values = raw
    else:
        return ()
    out: list[UUID] = []
    for value in values:
        parsed = _parse_uuid(str(value))
        if parsed is not None:
            out.append(parsed)
    return tuple(out)


def _scopes_from_claims(claims: Mapping[str, Any]) -> frozenset[str]:
    scopes: set[str] = set()
    scope = claims.get("scope")
    if isinstance(scope, str):
        scopes.update(token for token in scope.split() if token)
    scp = claims.get("scp")
    if isinstance(scp, list):
        scopes.update(str(token) for token in scp if str(token))
    return frozenset(scopes)


def _roles_from_claims(claims: Mapping[str, Any], client_id: str | None = None) -> frozenset[str]:
    roles: set[str] = set()
    realm_access = claims.get("realm_access") or {}
    if isinstance(realm_access, Mapping):
        realm_roles = realm_access.get("roles") or []
        if isinstance(realm_roles, list):
            roles.update(str(role) for role in realm_roles if str(role))
    resource_access = claims.get("resource_access") or {}
    if isinstance(resource_access, Mapping):
        for resource_name, resource in resource_access.items():
            if not isinstance(resource, Mapping):
                continue
            resource_roles = resource.get("roles") or []
            if not isinstance(resource_roles, list):
                continue
            for role in resource_roles:
                role_name = str(role)
                if not role_name:
                    continue
                roles.add(f"{resource_name}:{role_name}")
                if client_id and resource_name == client_id:
                    roles.add(role_name)
    return frozenset(roles)


def _dev_value(header_value: Any, env_name: str, default: str | None = None) -> str | None:
    if isinstance(header_value, str):
        return header_value
    env_value = get_setting(env_name)
    if env_value:
        return env_value
    return default


def _resolve_locale(request: Request) -> str:
    """Determine the best locale from request headers.

    Priority: ``X-Locale`` header → ``Accept-Language`` → default.
    """
    explicit = request.headers.get("x-locale")
    if explicit:
        cfg = get_locale_config(explicit)
        return cfg.code
    accept = request.headers.get("accept-language")
    if accept:
        for tag in parse_accept_language(accept):
            cfg = get_locale_config(tag)
            if cfg.code != DEFAULT_LOCALE_CODE or tag.split("-")[0].lower() == cfg.language:
                return cfg.code
    return DEFAULT_LOCALE_CODE


@log_call("get_security_context")
async def get_security_context(
    request: Request,
    authorization: str | None = Header(default=None),
    x_dibaso_tenant_id: str | None = Header(default=None),
    x_dibaso_principal_id: str | None = Header(default=None),
    x_dibaso_principal_type: str | None = Header(default=None),
    x_dibaso_roles: str | None = Header(default=None),
    x_dibaso_scopes: str | None = Header(default=None),
    x_dibaso_tenant_group_id: str | None = Header(default=None),
    x_dibaso_tenant_ids: str | None = Header(default=None),
) -> SecurityContext:
    mode = get_setting("DIBASO_AUTH_MODE", "keycloak").strip().lower()
    locale = _resolve_locale(request)

    if mode == "dev":
        tenant_id = _parse_uuid(
            _dev_value(x_dibaso_tenant_id, "DIBASO_DEV_TENANT_ID", _DEV_DEFAULT_TENANT_ID)
        )
        principal_id = _parse_uuid(
            _dev_value(x_dibaso_principal_id, "DIBASO_DEV_PRINCIPAL_ID", _DEV_DEFAULT_PRINCIPAL_ID)
        )
        principal_type = (
            (_dev_value(x_dibaso_principal_type, "DIBASO_DEV_PRINCIPAL_TYPE", "HUMAN") or "HUMAN")
            .strip()
            .upper()
        )
        tenant_group_id = _parse_uuid(
            _dev_value(x_dibaso_tenant_group_id, "DIBASO_DEV_TENANT_GROUP_ID")
        )
        tenant_ids = _parse_uuid_list(
            _dev_value(
                x_dibaso_tenant_ids, "DIBASO_DEV_TENANT_IDS", str(tenant_id) if tenant_id else ""
            )
        )
        roles = frozenset(
            _split_tokens(_dev_value(x_dibaso_roles, "DIBASO_DEV_ROLES", "tenant_user"))
        )
        scopes = frozenset(
            _split_tokens(_dev_value(x_dibaso_scopes, "DIBASO_DEV_SCOPES", "openid profile email"))
        )
        ctx = SecurityContext(
            subject="dev",
            tenant_id=tenant_id,
            principal_id=principal_id,
            principal_type=principal_type,
            roles=roles,
            claims={},
            tenant_group_id=tenant_group_id,
            tenant_ids=tenant_ids or ((tenant_id,) if tenant_id else ()),
            scopes=scopes,
            locale=locale,
        )
        update_request_context(
            principal_type=ctx.principal_type,
            tenant_id=ctx.tenant_id,
            principal_id=ctx.principal_id,
            tenant_group_id=ctx.tenant_group_id,
        )
        return ctx

    if not authorization:
        raise AppError("AUTH_MISSING_HEADER")

    scheme, token = get_authorization_scheme_param(authorization)
    if scheme.lower() != "bearer" or not token:
        raise AppError("AUTH_INVALID_HEADER")

    cfg = KeycloakConfig(
        base_url=get_setting("KEYCLOAK_URL", "http://keycloak:8080"),
        realm=get_setting("KEYCLOAK_REALM", "dibaso"),
        client_id=get_setting("KEYCLOAK_CLIENT_ID", "dibaso-local"),
        verify_audience=get_setting("KEYCLOAK_VERIFY_AUDIENCE", "true").lower() == "true",
    )

    claims = await decode_and_verify_jwt(token, cfg)
    tenant_id = _parse_uuid(str(claims.get("tenant_id") or ""))
    principal_id = _parse_uuid(str(claims.get("principal_id") or ""))
    principal_type = str(claims.get("principal_type") or "HUMAN").upper()
    tenant_group_id = _parse_uuid(str(claims.get("tenant_group_id") or ""))
    tenant_ids = _parse_uuid_list(claims.get("tenant_ids"))

    ctx = SecurityContext(
        subject=str(claims.get("sub") or ""),
        tenant_id=tenant_id,
        principal_id=principal_id,
        principal_type=principal_type,
        roles=_roles_from_claims(claims, client_id=cfg.client_id),
        claims=claims,
        tenant_group_id=tenant_group_id,
        tenant_ids=tenant_ids or ((tenant_id,) if tenant_id else ()),
        scopes=_scopes_from_claims(claims),
        locale=locale,
    )
    update_request_context(
        principal_type=ctx.principal_type,
        tenant_id=ctx.tenant_id,
        principal_id=ctx.principal_id,
        tenant_group_id=ctx.tenant_group_id,
    )
    return ctx


def require_any_role(*required_roles: str):
    required = tuple(role for role in required_roles if role)

    async def _dependency(ctx: SecurityContext = Depends(get_security_context)) -> SecurityContext:
        if required and not ctx.has_any_role(*required):
            raise AppError("AUTH_FORBIDDEN", meta={"required_any": list(required)})
        return ctx

    return _dependency


def require_extension_activation_role() -> Any:
    return require_any_role(*_ALLOWED_ACTIVATION_ROLES)
