import secrets
from dataclasses import dataclass

from fastapi import Header, HTTPException, status

from services.api.app.config import settings


@dataclass(frozen=True)
class Principal:
    subject: str
    tenant_id: str


def require_principal(x_api_key: str | None = Header(default=None, alias="X-API-Key")) -> Principal:
    """Local/demo auth boundary.

    Production should replace this dependency with an OIDC/Cognito/JWT verifier. Tenant identity
    is derived from the authenticated principal and is never accepted from request payloads.
    """
    if not settings.auth_required:
        return Principal(subject="local-dev", tenant_id=settings.demo_tenant_id)

    if not settings.demo_api_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication is required but not configured",
        )

    if not x_api_key or not secrets.compare_digest(x_api_key, settings.demo_api_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    return Principal(subject="demo-api-key", tenant_id=settings.demo_tenant_id)
