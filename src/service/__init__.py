"""Service module for Connect agent FastAPI wrapper."""

from .api import app
from .auth import AuthConfig, UserStore, get_auth_dependency

__all__ = ["app", "AuthConfig", "UserStore", "get_auth_dependency"]