"""HTTP routes for registration, login, logout, and current user inspection."""

from typing import Any

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_token_payload, get_current_user, get_db
from app.core.responses import success_response
from app.modules.auth.auth_schemas import LoginRequest, RegisterRequest
from app.modules.auth.auth_service import AuthService
from app.modules.users.user_model import User
from app.modules.users.user_schemas import UserResponse

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> JSONResponse:
    """Register a new user account."""
    user = AuthService.register(db, payload)
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content=success_response(
            data=user.model_dump(mode="json"),
            message="User registered successfully",
        ),
    )


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate a user and return a signed JWT access token."""
    token_data = AuthService.login(db, payload)
    return success_response(
        data=token_data.model_dump(mode="json"),
        message="Login successful",
    )


@router.post("/logout")
def logout(
    db: Session = Depends(get_db),
    token_payload: dict[str, Any] = Depends(get_current_token_payload),
    current_user: User = Depends(get_current_user),
):
    """Revoke the active JWT token identifier (jti) for server-side logout."""
    AuthService.logout(db, token_payload, current_user)
    return success_response(data=None, message="Logged out successfully")


@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    """Return the currently authenticated user."""
    user_data = UserResponse.model_validate(current_user)
    return success_response(
        data=user_data.model_dump(mode="json"),
        message="Authenticated user retrieved",
    )
