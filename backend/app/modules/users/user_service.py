"""Service layer for user profile and user lookup operations."""

from typing import Optional

from sqlalchemy.orm import Session

from app.modules.users.user_model import User
from app.modules.users.user_repository import UserRepository
from app.modules.users.user_schemas import UserResponse, UserSummary, UserUpdateRequest


class UserService:
    """Business logic for user profile management and member lookup."""

    @staticmethod
    def get_profile(current_user: User) -> UserResponse:
        return UserResponse.model_validate(current_user)

    @staticmethod
    def update_profile(db: Session, current_user: User, payload: UserUpdateRequest) -> UserResponse:
        updated_user = UserRepository.update_name(db, current_user, payload.name)
        db.commit()
        db.refresh(updated_user)
        return UserResponse.model_validate(updated_user)

    @staticmethod
    def search_users(db: Session, search: Optional[str] = None, limit: int = 20) -> list[UserSummary]:
        users = UserRepository.search_users(db, query=search, limit=limit)
        return [UserSummary.model_validate(user) for user in users]
