from __future__ import annotations

import os
from typing import Optional

from fastapi import Depends, HTTPException, Request
from fastapi.security import APIKeyHeader
from pydantic import BaseModel


class User(BaseModel):
    id: str
    name: str
    email: Optional[str] = None
    department: Optional[str] = None
    role: str = "user"


class AuthConfig:
    """Configuration for authentication."""

    def __init__(self):
        self.api_key_header = os.getenv("CONNECT_API_KEY_HEADER", "X-API-Key")
        self.api_key = os.getenv("CONNECT_API_KEY")
        self.sso_enabled = os.getenv("CONNECT_SSO_ENABLED", "false").lower() == "true"
        self.sso_header = os.getenv("CONNECT_SSO_HEADER", "X-User-ID")
        self.user_store_url = os.getenv("CONNECT_USER_STORE_URL")


class UserStore:
    """Simple user store. In production, this would connect to internal user service."""

    def __init__(self, config: AuthConfig):
        self.config = config
        # Mock user data - in production, this would query user service
        self.users = {
            "user-123": User(
                id="user-123",
                name="Alice Johnson",
                email="alice.johnson@company.com",
                department="Engineering",
                role="senior-engineer"
            ),
            "user-456": User(
                id="user-456",
                name="Bob Smith",
                email="bob.smith@company.com",
                department="Product",
                role="manager"
            ),
        }

    def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID."""
        return self.users.get(user_id)

    def get_user_by_api_key(self, api_key: str) -> Optional[User]:
        """Get user by API key. In production, validate against secure store."""
        # Mock validation - in production, this would be cryptographic
        if api_key == self.config.api_key:
            return self.users.get("user-123")  # Default user
        return None


# Global instances
auth_config = AuthConfig()
user_store = UserStore(auth_config)

# Security schemes
api_key_header = APIKeyHeader(name=auth_config.api_key_header, auto_error=False)


async def get_api_key(api_key: str = Depends(api_key_header)) -> str:
    """Extract API key from header."""
    if not api_key:
        raise HTTPException(status_code=401, detail="API key required")
    return api_key


async def authenticate_user(api_key: str = Depends(get_api_key)) -> User:
    """
    Authenticate user from API key.

    In production, this could be extended to support:
    - JWT tokens
    - OAuth2 flows
    - SAML assertions
    - Internal SSO headers
    """
    user = user_store.get_user_by_api_key(api_key)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid API key")

    return user


async def authenticate_user_sso(request: Request) -> User:
    """
    Authenticate user from SSO header.

    This is a pluggable alternative to API key auth.
    """
    if not auth_config.sso_enabled:
        raise HTTPException(status_code=401, detail="SSO not enabled")

    user_id = request.headers.get(auth_config.sso_header)
    if not user_id:
        raise HTTPException(status_code=401, detail="SSO user ID required")

    user = user_store.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid SSO user")

    return user


def get_auth_dependency():
    """
    Get the appropriate authentication dependency.

    Returns the SSO dependency if enabled, otherwise API key.
    """
    if auth_config.sso_enabled:
        return authenticate_user_sso
    else:
        return authenticate_user