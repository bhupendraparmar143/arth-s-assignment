"""HTTP routes for project activity timeline."""

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.core.responses import success_response
from app.modules.activity.activity_service import ActivityService
from app.modules.users.user_model import User

router = APIRouter(prefix="/api/projects/{project_id}/activity", tags=["Activity"])


@router.get("")
def list_project_activity(
    project_id: uuid.UUID,
    limit: int = Query(default=30, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve recent audit events for a project (project members only)."""
    items = ActivityService.list_project_activity(db, current_user, project_id, limit=limit)
    return success_response(
        data=[item.model_dump(mode="json") for item in items],
        message="Project activity retrieved successfully",
    )
