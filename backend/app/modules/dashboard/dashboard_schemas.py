"""Pydantic schemas for user-scoped dashboard statistics."""

from pydantic import BaseModel

from app.modules.projects.project_schemas import ProjectResponse
from app.modules.tasks.task_schemas import TaskResponse


class PriorityBreakdown(BaseModel):
    """Task counts grouped by priority across accessible projects."""

    low: int
    medium: int
    high: int


class DashboardStatsResponse(BaseModel):
    """Dashboard summary metrics strictly scoped to projects the user belongs to."""

    total_projects: int
    active_projects: int
    total_tasks: int
    todo_tasks: int
    in_progress_tasks: int
    completed_tasks: int
    pending_tasks: int
    assigned_to_me_tasks: int
    priority_breakdown: PriorityBreakdown
    recent_projects: list[ProjectResponse]
    recent_tasks: list[TaskResponse]
