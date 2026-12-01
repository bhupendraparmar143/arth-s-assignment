"""Repository for ProjectMember queries and persistence primitives."""

import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.modules.members.member_model import ProjectMember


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
