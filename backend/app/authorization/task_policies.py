"""Task-level PBAC policy evaluators (Policies 5, 6, 7, and task visibility)."""

from typing import Any, Protocol

from app.authorization.project_policies import AuthorizationContext
from app.modules.tasks.task_model import Task, TaskPriority, TaskStatus
from app.modules.users.user_model import User


class TaskCandidateState(Protocol):
    """Protocol representing the proposed post-update state of a task."""

    title: str
    description: str
    assignee_id: Any
    priority: TaskPriority
    status: TaskStatus


def can_view_task(user: User, task: Task, context: AuthorizationContext) -> bool:
    """Supporting policy: Only members of the task's project can view the task."""
    return bool(context.is_member)


def can_update_task(user: User, task: Task, _context: AuthorizationContext) -> bool:
    """Policy 5: Evaluated against the existing task (creator OR current assignee)."""
    return task.created_by == user.id or task.assignee_id == user.id


def can_delete_task(user: User, task: Task, context: AuthorizationContext) -> bool:
    """Policy 6: Task status must be Todo AND requesting user must be project owner."""
    owner_id = (
        context.project_owner_id
        if context.project_owner_id is not None
        else getattr(getattr(task, "project", None), "owner_id", None)
    )
    return task.status == TaskStatus.TODO and owner_id == user.id


def can_complete_task(
    _user: User,
    _task: Task,
    candidate_state: TaskCandidateState,
) -> bool:
    """Policy 7: Task can be marked Completed only with assignee and required fields."""
    if candidate_state is None:
        return False
    return (
        candidate_state.status == TaskStatus.COMPLETED
        and candidate_state.assignee_id is not None
        and bool((candidate_state.title or "").strip())
        and bool((candidate_state.description or "").strip())
        and candidate_state.priority in tuple(TaskPriority)
    )


def explain_task_completion_failure(candidate_state: TaskCandidateState | None) -> str:
    """Produce a clear validation message describing unmet Policy 7 conditions."""
    if candidate_state is None:
        return "Candidate task state is required to complete a task"

    missing: list[str] = []
    if candidate_state.assignee_id is None:
        missing.append("an assigned project member")
    if not (candidate_state.title or "").strip():
        missing.append("a non-empty title")
    if not (candidate_state.description or "").strip():
        missing.append("a non-empty description")
    if candidate_state.priority not in tuple(TaskPriority):
        missing.append("a valid priority")

    if not missing:
        return "Task status must be Completed to evaluate completion policy"
    return "Task cannot be marked Completed without " + ", ".join(missing)
