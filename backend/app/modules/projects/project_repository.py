"""Repository for Project database queries and persistence primitives."""

import uuid
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.modules.members.member_model import ProjectMember
from app.modules.projects.project_model import Project
from app.modules.tasks.task_model import Task


class ProjectRepository:
    """Data-access operations for Project records."""

    @staticmethod
    def create(
        db: Session,
        name: str,
        description: str,
        owner_id: uuid.UUID,
    ) -> Project:
        project = Project(
            name=name,
            description=description,
            owner_id=owner_id,
        )
        db.add(project)
        db.flush()
        db.refresh(project)
        return project

    @staticmethod
    def get_by_id(db: Session, project_id: uuid.UUID) -> Optional[Project]:
        stmt = (
            select(Project)
            .options(joinedload(Project.owner))
            .where(Project.id == project_id)
        )
        return db.scalar(stmt)

    @staticmethod
    def get_counts(db: Session, project_id: uuid.UUID) -> tuple[int, int]:
        member_count = db.scalar(
            select(func.count(ProjectMember.id)).where(ProjectMember.project_id == project_id)
        ) or 0
        task_count = db.scalar(
            select(func.count(Task.id)).where(Task.project_id == project_id)
        ) or 0
        return int(member_count), int(task_count)

    @staticmethod
    def list_for_user(db: Session, user_id: uuid.UUID) -> list[tuple[Project, int, int]]:
        member_counts = (
            select(
                ProjectMember.project_id,
                func.count(ProjectMember.id).label("member_count"),
            )
            .group_by(ProjectMember.project_id)
            .subquery()
        )
        task_counts = (
            select(
                Task.project_id,
                func.count(Task.id).label("task_count"),
            )
            .group_by(Task.project_id)
            .subquery()
        )

        stmt = (
            select(
                Project,
                func.coalesce(member_counts.c.member_count, 0),
                func.coalesce(task_counts.c.task_count, 0),
            )
            .join(ProjectMember, ProjectMember.project_id == Project.id)
            .outerjoin(member_counts, member_counts.c.project_id == Project.id)
            .outerjoin(task_counts, task_counts.c.project_id == Project.id)
            .options(joinedload(Project.owner))
            .where(ProjectMember.user_id == user_id)
            .order_by(Project.created_at.desc())
        )
        rows = db.execute(stmt).all()
        return [(row[0], int(row[1]), int(row[2])) for row in rows]

    @staticmethod
    def update(
        db: Session,
        project: Project,
        name: str,
        description: str,
    ) -> Project:
        project.name = name
        project.description = description
        db.flush()
        db.refresh(project)
        return project

    @staticmethod
    def delete(db: Session, project: Project) -> None:
        db.delete(project)
        db.flush()
