"""Repository for user-scoped dashboard project and task aggregations."""

import uuid

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.modules.members.member_model import ProjectMember
from app.modules.tasks.task_model import Task, TaskPriority, TaskStatus


class DashboardRepository:
    """Aggregation queries scoped strictly to projects where user_id is a member."""

    @staticmethod
    def get_project_counts(db: Session, user_id: uuid.UUID) -> tuple[int, int]:
        """Return (total_projects, active_projects) for projects user_id belongs to."""
        total_projects = int(
            db.scalar(
                select(func.count(ProjectMember.project_id)).where(
                    ProjectMember.user_id == user_id
                )
            )
            or 0
        )

        # Active projects have at least one non-Completed task
        active_projects = int(
            db.scalar(
                select(func.count(func.distinct(Task.project_id)))
                .join(ProjectMember, ProjectMember.project_id == Task.project_id)
                .where(
                    ProjectMember.user_id == user_id,
                    Task.status != TaskStatus.COMPLETED,
                )
            )
            or 0
        )
        return total_projects, active_projects

    @staticmethod
    def get_task_aggregates(db: Session, user_id: uuid.UUID) -> dict[str, int]:
        """Return task status, priority, and assigned-to-me counts across accessible projects."""
        stmt = (
            select(
                func.count(Task.id).label("total_tasks"),
                func.coalesce(
                    func.sum(case((Task.status == TaskStatus.TODO, 1), else_=0)),
                    0,
                ).label("todo_tasks"),
                func.coalesce(
                    func.sum(case((Task.status == TaskStatus.IN_PROGRESS, 1), else_=0)),
                    0,
                ).label("in_progress_tasks"),
                func.coalesce(
                    func.sum(case((Task.status == TaskStatus.COMPLETED, 1), else_=0)),
                    0,
                ).label("completed_tasks"),
                func.coalesce(
                    func.sum(case((Task.assignee_id == user_id, 1), else_=0)),
                    0,
                ).label("assigned_to_me_tasks"),
                func.coalesce(
                    func.sum(case((Task.priority == TaskPriority.LOW, 1), else_=0)),
                    0,
                ).label("low"),
                func.coalesce(
                    func.sum(case((Task.priority == TaskPriority.MEDIUM, 1), else_=0)),
                    0,
                ).label("medium"),
                func.coalesce(
                    func.sum(case((Task.priority == TaskPriority.HIGH, 1), else_=0)),
                    0,
                ).label("high"),
            )
            .join(ProjectMember, ProjectMember.project_id == Task.project_id)
            .where(ProjectMember.user_id == user_id)
        )
        row = db.execute(stmt).one()
        return {
            "total_tasks": int(row.total_tasks or 0),
            "todo_tasks": int(row.todo_tasks or 0),
            "in_progress_tasks": int(row.in_progress_tasks or 0),
            "completed_tasks": int(row.completed_tasks or 0),
            "assigned_to_me_tasks": int(row.assigned_to_me_tasks or 0),
            "low": int(row.low or 0),
            "medium": int(row.medium or 0),
            "high": int(row.high or 0),
        }
