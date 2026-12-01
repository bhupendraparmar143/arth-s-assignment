"""Repository for ProjectMember queries and persistence primitives."""

import uuid
from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.orm import Session, joinedload

from app.modules.members.member_model import ProjectMember
from app.modules.tasks.task_model import Task


class MemberRepository:
    """Data-access operations for ProjectMember records."""

    @staticmethod
    def is_member(db: Session, project_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        stmt = select(ProjectMember.id).where(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user_id,
        )
        return db.scalar(stmt) is not None

    @staticmethod
    def get_membership(
        db: Session,
        project_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> Optional[ProjectMember]:
        stmt = (
            select(ProjectMember)
            .options(joinedload(ProjectMember.user))
            .where(
                ProjectMember.project_id == project_id,
                ProjectMember.user_id == user_id,
            )
        )
        return db.scalar(stmt)

    @staticmethod
    def list_members(db: Session, project_id: uuid.UUID) -> list[ProjectMember]:
        stmt = (
            select(ProjectMember)
            .options(joinedload(ProjectMember.user))
            .where(ProjectMember.project_id == project_id)
            .order_by(ProjectMember.joined_at.asc())
        )
        return list(db.scalars(stmt).all())

    @staticmethod
    def add_member(
        db: Session,
        project_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> ProjectMember:
        membership = ProjectMember(project_id=project_id, user_id=user_id)
        db.add(membership)
        db.flush()
        db.refresh(membership)
        return membership

    @staticmethod
    def remove_member(db: Session, membership: ProjectMember) -> None:
        db.delete(membership)
        db.flush()

    @staticmethod
    def unassign_member_tasks(
        db: Session,
        project_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> int:
        stmt = (
            update(Task)
            .where(Task.project_id == project_id, Task.assignee_id == user_id)
            .values(assignee_id=None)
        )
        result = db.execute(stmt)
        db.flush()
        return int(result.rowcount or 0)
