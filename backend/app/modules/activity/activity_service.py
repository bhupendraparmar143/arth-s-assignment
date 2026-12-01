"""Service layer for recording and retrieving PBAC-scoped project activity events."""

import uuid
from typing import Optional

from sqlalchemy.orm import Session

from app.authorization import AuthorizationContext, PolicyAction, authorize
from app.core.exceptions import ResourceNotFoundError
from app.modules.activity.activity_repository import ActivityRepository
from app.modules.activity.activity_schemas import ActivityLogResponse
from app.modules.members.member_repository import MemberRepository
from app.modules.projects.project_repository import ProjectRepository
from app.modules.users.user_model import User


class ActivityService:
    """Audit logging and project activity timeline service."""

    @staticmethod
    def record_event(
        db: Session,
        *,
        project_id: uuid.UUID,
        actor_id: Optional[uuid.UUID],
        event_type: str,
        summary: str,
    ) -> None:
        """Append an audit event inside the caller's active transaction."""
        ActivityRepository.create(
            db,
            project_id=project_id,
            actor_id=actor_id,
            event_type=event_type,
            summary=summary,
        )

    @staticmethod
    def list_project_activity(
        db: Session,
        current_user: User,
        project_id: uuid.UUID,
        limit: int = 30,
    ) -> list[ActivityLogResponse]:
        project = ProjectRepository.get_by_id(db, project_id)
        if project is None:
            raise ResourceNotFoundError("Project not found")

        is_member = MemberRepository.is_member(db, project.id, current_user.id)
        authorize(
            current_user,
            PolicyAction.PROJECT_VIEW,
            project,
            AuthorizationContext(is_member=is_member),
        )

        logs = ActivityRepository.list_by_project(db, project.id, limit=limit)
        return [ActivityLogResponse.model_validate(item) for item in logs]
