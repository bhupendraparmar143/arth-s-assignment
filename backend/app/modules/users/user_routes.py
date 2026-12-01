"""HTTP routes for authenticated user profile and user lookup."""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.core.responses import success_response
from app.modules.users.user_model import User
from app.modules.users.user_schemas import UserUpdateRequest
from app.modules.users.user_service import UserService

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get("/me")
def get_my_profile(current_user: User = Depends(get_current_user)):
    """Return the authenticated user's profile."""
    profile = UserService.get_profile(current_user)
    return success_response(data=profile.model_dump(mode="json"), message="User profile retrieved")


@router.patch("/me")
def update_my_profile(
    payload: UserUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update the authenticated user's display name."""
    updated = UserService.update_profile(db, current_user, payload)
    return success_response(data=updated.model_dump(mode="json"), message="User profile updated")


@router.get("")
def list_or_search_users(
    search: Optional[str] = Query(default=None, max_length=100),
    limit: int = Query(default=20, ge=1, le=50),
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """Search registered users (safe fields only) for project member assignment/invites."""
    users = UserService.search_users(db, search=search, limit=limit)
    return success_response(
        data=[user.model_dump(mode="json") for user in users],
        message="Users retrieved",
    )
