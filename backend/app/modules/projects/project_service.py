"""Service layer for project CRUD, owner membership, and PBAC enforcement."""

import uuid

from sqlalchemy.orm import Session

from app.authorization import AuthorizationContext, PolicyAction, authorize
from app.core.exceptions import ResourceNotFoundError
from app.modules.activity.activity_service import ActivityService
from app.modules.members.member_repository import MemberRepository
from app.modules.projects.project_model import Project
from app.modules.projects.project_repository import ProjectRepository
from app.modules.projects.project_schemas import (
    ProjectCreateRequest,
    ProjectResponse,
    ProjectUpdateRequest,
)
from app.modules.users.user_model import User
from app.modules.users.user_schemas import UserSummary


def _to_project_response(
    project: Project,
    current_user: User,
    member_count: int,
    task_count: int,
) -> ProjectResponse:
    return ProjectResponse(
        id=project.id,
        name=project.name,
        description=project.description,
        owner_id=project.owner_id,
        owner=UserSummary.model_validate(project.owner),
        member_count=member_count,
        task_count=task_count,
        is_owner=project.owner_id == current_user.id,
        created_at=project.created_at,
        updated_at=project.updated_at,
    )


class ProjectService:
    """Business logic and transaction management for projects."""

    @staticmethod
    def create_project(
        db: Session,
        current_user: User,
        payload: ProjectCreateRequest,
    ) -> ProjectResponse:
        project = ProjectRepository.create(
            db=db,
            name=payload.name,
            description=payload.description,
            owner_id=current_user.id,
        )
        # Project owner is automatically added as a project member atomically
        MemberRepository.add_member(db=db, project_id=project.id, user_id=current_user.id)
        ActivityService.record_event(
            db,
            project_id=project.id,
            actor_id=current_user.id,
            event_type="project.created",
            summary=f"Created project '{project.name}'",
        )
        db.commit()
        loaded = ProjectRepository.get_by_id(db, project.id) or project
        return _to_project_response(loaded, current_user, member_count=1, task_count=0)

    @staticmethod
    def list_accessible_projects(db: Session, current_user: User) -> list[ProjectResponse]:
        rows = ProjectRepository.list_for_user(db, current_user.id)
        return [
            _to_project_response(project, current_user, member_count, task_count)
            for project, member_count, task_count in rows
        ]

    @staticmethod
    def get_project(
        db: Session,
        current_user: User,
        project_id: uuid.UUID,
    ) -> ProjectResponse:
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

        member_count, task_count = ProjectRepository.get_counts(db, project.id)
        return _to_project_response(project, current_user, member_count, task_count)

    @staticmethod
    def update_project(
        db: Session,
        current_user: User,
        project_id: uuid.UUID,
        payload: ProjectUpdateRequest,
    ) -> ProjectResponse:
        project = ProjectRepository.get_by_id(db, project_id)
        if project is None:
            raise ResourceNotFoundError("Project not found")

        authorize(current_user, PolicyAction.PROJECT_UPDATE, project)

        updated = ProjectRepository.update(
            db=db,
            project=project,
            name=payload.name,
            description=payload.description,
        )
        ActivityService.record_event(
            db,
            project_id=updated.id,
            actor_id=current_user.id,
            event_type="project.updated",
            summary=f"Updated project '{updated.name}'",
        )
        db.commit()
        member_count, task_count = ProjectRepository.get_counts(db, updated.id)
        return _to_project_response(updated, current_user, member_count, task_count)

    @staticmethod
    def delete_project(
        db: Session,
        current_user: User,
        project_id: uuid.UUID,
    ) -> None:
        project = ProjectRepository.get_by_id(db, project_id)
        if project is None:
            raise ResourceNotFoundError("Project not found")

        authorize(current_user, PolicyAction.PROJECT_DELETE, project)

        ProjectRepository.delete(db, project)
        db.commit()
