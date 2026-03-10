"""
OAuth2 / JWT security utilities.
Validates Bearer tokens issued by Keycloak using JWKS endpoint.
"""

from __future__ import annotations

import httpx
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from pydantic import BaseModel

from app.core.config import settings

_bearer_scheme = HTTPBearer(auto_error=True)

# ── JWKS cache ────────────────────────────────────────────────────────────────
_jwks_cache: dict | None = None


async def _get_jwks() -> dict:
    global _jwks_cache
    if _jwks_cache is None:
        async with httpx.AsyncClient() as client:
            response = await client.get(settings.keycloak_jwks_uri)
            response.raise_for_status()
            _jwks_cache = response.json()
    return _jwks_cache


# ── Token payload model ───────────────────────────────────────────────────────
class TokenPayload(BaseModel):
    sub: str                          # Keycloak user UUID
    preferred_username: str = ""
    email: str = ""
    given_name: str = ""
    family_name: str = ""
    realm_access: dict = {}           # {"roles": [...]}
    resource_access: dict = {}

    @property
    def roles(self) -> list[str]:
        return self.realm_access.get("roles", [])

    @property
    def is_admin(self) -> bool:
        return "workplace_admin" in self.roles

    @property
    def is_manager(self) -> bool:
        return "workplace_manager" in self.roles or self.is_admin

    @property
    def is_fulfiller(self) -> bool:
        return "workplace_fulfiller" in self.roles or self.is_admin


# ── Token validation ──────────────────────────────────────────────────────────
async def validate_token(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer_scheme),
) -> TokenPayload:
    """Validate a Keycloak-issued JWT and return the decoded payload."""
    token = credentials.credentials
    jwks = await _get_jwks()

    try:
        payload = jwt.decode(
            token,
            jwks,
            algorithms=[settings.KEYCLOAK_ALGORITHM],
            audience=settings.KEYCLOAK_CLIENT_ID,
            options={"verify_exp": True},
        )
    except JWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid or expired token: {exc}",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    return TokenPayload(**payload)


# ── Role-based access guards ──────────────────────────────────────────────────
def require_admin(token: TokenPayload = Depends(validate_token)) -> TokenPayload:
    if not token.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin role required")
    return token


def require_manager(token: TokenPayload = Depends(validate_token)) -> TokenPayload:
    if not token.is_manager:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Manager role required")
    return token


def require_fulfiller(token: TokenPayload = Depends(validate_token)) -> TokenPayload:
    if not token.is_fulfiller:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Fulfiller role required")
    return token
