"""Service layer for project membership management and atomic task unassignment."""

import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.authorization import AuthorizationContext, PolicyAction, authorize
from app.core.exceptions import BusinessRuleError, ConflictError, ResourceNotFoundError
from app.modules.activity.activity_service import ActivityService
from app.modules.members.member_model import ProjectMember
from app.modules.members.member_repository import MemberRepository
from app.modules.members.member_schemas import AddMemberRequest, MemberResponse
from app.modules.projects.project_model import Project
from app.modules.projects.project_repository import ProjectRepository
from app.modules.users.user_model import User
from app.modules.users.user_repository import UserRepository
from app.modules.users.user_schemas import UserSummary


def _to_member_response(member: ProjectMember, project: Project) -> MemberResponse:
    return MemberResponse(
        id=member.id,
        project_id=member.project_id,
        user_id=member.user_id,
        user=UserSummary.model_validate(member.user),
        is_owner=member.user_id == project.owner_id,
        joined_at=member.joined_at,
    )


class MemberService:
    """Business logic and transaction management for project members."""

    @staticmethod
    def list_members(
        db: Session,
        current_user: User,
        project_id: uuid.UUID,
    ) -> list[MemberResponse]:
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

        members = MemberRepository.list_members(db, project.id)
        return [_to_member_response(member, project) for member in members]

    @staticmethod
    def add_member(
        db: Session,
        current_user: User,
        project_id: uuid.UUID,
        payload: AddMemberRequest,
    ) -> MemberResponse:
        project = ProjectRepository.get_by_id(db, project_id)
        if project is None:
            raise ResourceNotFoundError("Project not found")

        authorize(current_user, PolicyAction.PROJECT_MANAGE_MEMBERS, project)

        target_user: User | None = None
        if payload.user_id is not None:
            target_user = UserRepository.get_by_id(db, payload.user_id)
        elif payload.email is not None:
            target_user = UserRepository.get_by_email(db, payload.email)

        if target_user is None:
            raise ResourceNotFoundError("Target user not found")

        if payload.user_id is not None and payload.email is not None:
            if target_user.email != payload.email:
                raise BusinessRuleError("Provided user_id and email do not refer to the same user")

        if MemberRepository.is_member(db, project.id, target_user.id):
            raise ConflictError("User is already a member of this project")

        try:
            membership = MemberRepository.add_member(db, project.id, target_user.id)
            ActivityService.record_event(
                db,
                project_id=project.id,
                actor_id=current_user.id,
                event_type="member.added",
                summary=f"Added {target_user.name} ({target_user.email}) to project",
            )
            db.commit()
        except IntegrityError as exc:
            db.rollback()
            raise ConflictError("User is already a member of this project") from exc

        loaded = MemberRepository.get_membership(db, project.id, target_user.id) or membership
        return _to_member_response(loaded, project)

    @staticmethod
    def remove_member(
        db: Session,
        current_user: User,
        project_id: uuid.UUID,
        target_user_id: uuid.UUID,
    ) -> None:
        project = ProjectRepository.get_by_id(db, project_id)
        if project is None:
            raise ResourceNotFoundError("Project not found")

        authorize(current_user, PolicyAction.PROJECT_MANAGE_MEMBERS, project)

        if target_user_id == project.owner_id:
            raise BusinessRuleError("Project owner cannot be removed from the project")

        membership = MemberRepository.get_membership(db, project.id, target_user_id)
        if membership is None:
            raise ResourceNotFoundError("Project membership not found")

        removed_name = membership.user.name if membership.user else str(target_user_id)
        MemberRepository.unassign_member_tasks(db, project.id, target_user_id)
        MemberRepository.remove_member(db, membership)
        ActivityService.record_event(
            db,
            project_id=project.id,
            actor_id=current_user.id,
            event_type="member.removed",
            summary=f"Removed {removed_name} from project",
        )
        db.commit()
