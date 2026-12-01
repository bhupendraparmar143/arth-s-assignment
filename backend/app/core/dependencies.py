"""Shared FastAPI dependencies (database session and JWT authentication)."""

import uuid
from typing import Any

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.exceptions import AuthenticationError
from app.core.security import decode_access_token
from app.database.session import get_db
from app.modules.auth.auth_repository import AuthRepository
from app.modules.users.user_model import User
from app.modules.users.user_repository import UserRepository

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_token_payload(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> dict[str, Any]:
    """Extract and validate the Bearer JWT from the Authorization header."""
    if credentials is None or credentials.scheme.lower() != "bearer" or not credentials.credentials:
        raise AuthenticationError("Authentication credentials were not provided")

    return decode_access_token(credentials.credentials)


def get_current_user(
    db: Session = Depends(get_db),
    token_payload: dict[str, Any] = Depends(get_current_token_payload),
) -> User:
    """Validate token revocation status and load the authenticated User."""
    jti = token_payload.get("jti")
    sub = token_payload.get("sub")
    if not jti or not sub:
        raise AuthenticationError("Invalid authentication token claims")

    if AuthRepository.is_token_revoked(db, str(jti)):
        raise AuthenticationError("Authentication token has been revoked")

    try:
        user_id = uuid.UUID(str(sub))
    except ValueError as exc:
        raise AuthenticationError("Invalid user identifier in token") from exc

    user = UserRepository.get_by_id(db, user_id)
    if user is None:
        raise AuthenticationError("Authenticated user no longer exists")

    return user


__all__ = ["get_db", "get_current_token_payload", "get_current_user"]
