"""Repository for User database queries and persistence primitives."""

import uuid
from typing import Optional

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.modules.users.user_model import User


class UserRepository:
    """Data-access operations for User records."""

    @staticmethod
    def get_by_id(db: Session, user_id: uuid.UUID) -> Optional[User]:
        return db.get(User, user_id)

    @staticmethod
    def get_by_email(db: Session, email: str) -> Optional[User]:
        normalized = email.strip().lower()
        stmt = select(User).where(User.email == normalized)
        return db.scalar(stmt)

    @staticmethod
    def create(db: Session, name: str, email: str, password_hash: str) -> User:
        user = User(
            name=name.strip(),
            email=email.strip().lower(),
            password_hash=password_hash,
        )
        db.add(user)
        db.flush()
        db.refresh(user)
        return user

    @staticmethod
    def update_name(db: Session, user: User, name: str) -> User:
        user.name = name.strip()
        db.flush()
        db.refresh(user)
        return user

    @staticmethod
    def search_users(db: Session, query: Optional[str] = None, limit: int = 20) -> list[User]:
        stmt = select(User).order_by(User.name.asc())
        if query:
            pattern = f"%{query.strip()}%"
            stmt = stmt.where(or_(User.name.ilike(pattern), User.email.ilike(pattern)))
        stmt = stmt.limit(limit)
        return list(db.scalars(stmt).all())
