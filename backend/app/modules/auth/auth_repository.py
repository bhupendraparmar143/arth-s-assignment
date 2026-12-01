"""Repository for JWT token revocation records."""

import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.auth.auth_model import RevokedToken


class AuthRepository:
    """Data-access operations for revoked JWT identifiers."""

    @staticmethod
    def is_token_revoked(db: Session, jti: str) -> bool:
        stmt = select(RevokedToken.id).where(RevokedToken.jti == jti)
        return db.scalar(stmt) is not None

    @staticmethod
    def revoke_token(
        db: Session,
        jti: str,
        user_id: uuid.UUID,
        expires_at: datetime,
    ) -> RevokedToken:
        record = RevokedToken(
            jti=jti,
            user_id=user_id,
            expires_at=expires_at,
        )
        db.add(record)
        db.flush()
        return record
