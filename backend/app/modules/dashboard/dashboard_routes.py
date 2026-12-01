"""HTTP route for scoped dashboard statistics."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.core.responses import success_response
from app.modules.dashboard.dashboard_service import DashboardService
from app.modules.users.user_model import User

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/stats")
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve project and task statistics scoped to the authenticated user's memberships."""
    stats = DashboardService.get_stats(db, current_user)
    return success_response(
        data=stats.model_dump(mode="json"),
        message="Dashboard statistics retrieved successfully",
    )
