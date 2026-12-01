"""Service layer for computing scoped dashboard statistics."""

from sqlalchemy.orm import Session

from app.modules.dashboard.dashboard_repository import DashboardRepository
from app.modules.dashboard.dashboard_schemas import (
    DashboardStatsResponse,
    PriorityBreakdown,
)
from app.modules.projects.project_service import ProjectService
from app.modules.tasks.task_service import TaskService
from app.modules.users.user_model import User


class DashboardService:
    """Computes user-scoped dashboard metrics and recent project/task summaries."""

    @staticmethod
    def get_stats(db: Session, current_user: User) -> DashboardStatsResponse:
        total_projects, active_projects = DashboardRepository.get_project_counts(
            db, current_user.id
        )
        aggregates = DashboardRepository.get_task_aggregates(db, current_user.id)

        recent_projects = ProjectService.list_accessible_projects(db, current_user)[:5]
        recent_tasks = TaskService.search_tasks(db, current_user, page=1, limit=5).items

        pending_tasks = aggregates["todo_tasks"] + aggregates["in_progress_tasks"]

        return DashboardStatsResponse(
            total_projects=total_projects,
            active_projects=active_projects,
            total_tasks=aggregates["total_tasks"],
            todo_tasks=aggregates["todo_tasks"],
            in_progress_tasks=aggregates["in_progress_tasks"],
            completed_tasks=aggregates["completed_tasks"],
            pending_tasks=pending_tasks,
            assigned_to_me_tasks=aggregates["assigned_to_me_tasks"],
            priority_breakdown=PriorityBreakdown(
                low=aggregates["low"],
                medium=aggregates["medium"],
                high=aggregates["high"],
            ),
            recent_projects=recent_projects,
            recent_tasks=recent_tasks,
        )
