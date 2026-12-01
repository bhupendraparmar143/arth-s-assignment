"""Service layer for user registration, login, and JWT revocation on logout."""

from datetime import datetime, timezone
from typing import Any

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import AuthenticationError, ConflictError
from app.core.security import create_access_token, hash_password, verify_password
from app.modules.auth.auth_repository import AuthRepository
from app.modules.auth.auth_schemas import LoginRequest, RegisterRequest, TokenResponse
from app.modules.users.user_model import User
from app.modules.users.user_repository import UserRepository
from app.modules.users.user_schemas import UserResponse


class AuthService:
    """Authentication orchestration and transaction boundaries."""

    @staticmethod
    def register(db: Session, payload: RegisterRequest) -> UserResponse:
        existing = UserRepository.get_by_email(db, payload.email)
        if existing is not None:
            raise ConflictError("An account with this email already exists")

        password_hash = hash_password(payload.password)
        try:
            user = UserRepository.create(
                db=db,
                name=payload.name,
                email=payload.email,
                password_hash=password_hash,
            )
            db.commit()
        except IntegrityError as exc:
            db.rollback()
            raise ConflictError("An account with this email already exists") from exc

        return UserResponse.model_validate(user)

    @staticmethod
    def login(db: Session, payload: LoginRequest) -> TokenResponse:
        user = UserRepository.get_by_email(db, payload.email)
        if user is None or not verify_password(payload.password, user.password_hash):
            raise AuthenticationError("Invalid email or password")

        settings = get_settings()
        token, _jti, _expires_at = create_access_token(user_id=user.id)
        return TokenResponse(
            access_token=token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=UserResponse.model_validate(user),
        )

    @staticmethod
    def logout(db: Session, token_payload: dict[str, Any], current_user: User) -> None:
        jti = str(token_payload["jti"])
        if AuthRepository.is_token_revoked(db, jti):
            return

        exp_ts = int(token_payload["exp"])
        expires_at = datetime.fromtimestamp(exp_ts, tz=timezone.utc)
        try:
            AuthRepository.revoke_token(
                db=db,
                jti=jti,
                user_id=current_user.id,
                expires_at=expires_at,
            )
            db.commit()
        except IntegrityError:
            db.rollback()
