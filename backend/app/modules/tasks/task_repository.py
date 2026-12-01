"""Repository for Task database queries, search, filtering, and persistence primitives."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import asc, case, desc, func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.modules.members.member_model import ProjectMember
from app.modules.tasks.task_model import Task, TaskPriority, TaskStatus
from app.modules.tasks.task_schemas import SortOrder, TaskSortField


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
    def search_accessible_tasks(
        db: Session,
        user_id: uuid.UUID,
        *,
        search: Optional[str] = None,
        status: Optional[TaskStatus] = None,
        priority: Optional[TaskPriority] = None,
        project_id: Optional[uuid.UUID] = None,
        assigned_to_me: bool = False,
        sort_by: TaskSortField = TaskSortField.CREATED_AT,
        sort_order: SortOrder = SortOrder.DESC,
        page: int = 1,
        limit: int = 10,
    ) -> tuple[list[Task], int]:
        """Search, filter, sort, and paginate tasks scoped strictly to user's projects."""
        conditions = [ProjectMember.user_id == user_id]

        if project_id is not None:
            conditions.append(Task.project_id == project_id)
        if status is not None:
            conditions.append(Task.status == status)
        if priority is not None:
            conditions.append(Task.priority == priority)
        if assigned_to_me:
            conditions.append(Task.assignee_id == user_id)
        if search and search.strip():
            pattern = f"%{search.strip()}%"
            conditions.append(
                or_(Task.title.ilike(pattern), Task.description.ilike(pattern))
            )

        count_stmt = (
            select(func.count(Task.id))
            .join(ProjectMember, ProjectMember.project_id == Task.project_id)
            .where(*conditions)
        )
        total = int(db.scalar(count_stmt) or 0)
        if total == 0:
            return [], 0

        priority_rank = case(
            (Task.priority == TaskPriority.LOW, 1),
            (Task.priority == TaskPriority.MEDIUM, 2),
            (Task.priority == TaskPriority.HIGH, 3),
            else_=0,
        )
        sort_map = {
            TaskSortField.CREATED_AT: Task.created_at,
            TaskSortField.UPDATED_AT: Task.updated_at,
            TaskSortField.DUE_DATE: Task.due_date,
            TaskSortField.PRIORITY: priority_rank,
        }
        sort_col = sort_map[sort_by]
        order_expr = asc(sort_col) if sort_order == SortOrder.ASC else desc(sort_col)
        if sort_by == TaskSortField.DUE_DATE:
            order_expr = order_expr.nulls_last()

        offset = (page - 1) * limit
        items_stmt = (
            select(Task)
            .join(ProjectMember, ProjectMember.project_id == Task.project_id)
            .options(
                joinedload(Task.project),
                joinedload(Task.creator),
                joinedload(Task.assignee),
            )
            .where(*conditions)
            .order_by(order_expr, Task.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        items = list(db.scalars(items_stmt).all())
        return items, total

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
