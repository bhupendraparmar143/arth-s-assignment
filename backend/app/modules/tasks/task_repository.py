"""Repository for Task database queries and persistence primitives."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.modules.tasks.task_model import Task, TaskPriority, TaskStatus


class TaskRepository:
    """Data-access operations for Task records."""

    @staticmethod
    def create(
        db: Session,
        *,
        project_id: uuid.UUID,
        title: str,
        description: str,
        created_by: uuid.UUID,
        assignee_id: Optional[uuid.UUID],
        priority: TaskPriority,
        due_date: Optional[datetime],
    ) -> Task:
        task = Task(
            project_id=project_id,
            title=title,
            description=description,
            created_by=created_by,
            assignee_id=assignee_id,
            priority=priority,
            status=TaskStatus.TODO,
            due_date=due_date,
        )
        db.add(task)
        db.flush()
        db.refresh(task)
        return task

    @staticmethod
    def get_by_id(db: Session, task_id: uuid.UUID) -> Optional[Task]:
        stmt = (
            select(Task)
            .options(
                joinedload(Task.project),
                joinedload(Task.creator),
                joinedload(Task.assignee),
            )
            .where(Task.id == task_id)
        )
        return db.scalar(stmt)

    @staticmethod
    def list_by_project(db: Session, project_id: uuid.UUID) -> list[Task]:
        stmt = (
            select(Task)
            .options(
                joinedload(Task.project),
                joinedload(Task.creator),
                joinedload(Task.assignee),
            )
            .where(Task.project_id == project_id)
            .order_by(Task.created_at.desc())
        )
        return list(db.scalars(stmt).all())

    @staticmethod
    def update(
        db: Session,
        task: Task,
        *,
        title: str,
        description: str,
        assignee_id: Optional[uuid.UUID],
        priority: TaskPriority,
        status: TaskStatus,
        due_date: Optional[datetime],
    ) -> Task:
        task.title = title
        task.description = description
        task.assignee_id = assignee_id
        task.priority = priority
        task.status = status
        task.due_date = due_date
        db.flush()
        db.refresh(task)
        return task

    @staticmethod
    def delete(db: Session, task: Task) -> None:
        db.delete(task)
        db.flush()
