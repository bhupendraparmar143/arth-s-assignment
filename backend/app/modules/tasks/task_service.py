"""Service layer for task CRUD, assignment validation, and PBAC enforcement."""

import math
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.authorization import AuthorizationContext, PolicyAction, authorize
from app.core.exceptions import BusinessRuleError, ResourceNotFoundError
from app.modules.activity.activity_service import ActivityService
from app.modules.members.member_repository import MemberRepository
from app.modules.projects.project_repository import ProjectRepository
from app.modules.tasks.task_model import Task, TaskPriority, TaskStatus
from app.modules.tasks.task_repository import TaskRepository
from app.modules.tasks.task_schemas import (
    PaginatedTasksResponse,
    SortOrder,
    TaskCreateRequest,
    TaskPatchRequest,
    TaskResponse,
    TaskSortField,
    TaskUpdateRequest,
)
from app.modules.users.user_model import User
from app.modules.users.user_repository import UserRepository
from app.modules.users.user_schemas import UserSummary


@dataclass(frozen=True)
class _CandidateTaskState:
    title: str
    description: str
    assignee_id: Optional[uuid.UUID]
    priority: TaskPriority
    status: TaskStatus
    due_date: Optional[datetime]


def _to_task_response(task: Task, current_user: User) -> TaskResponse:
    project_owner_id = task.project.owner_id if task.project is not None else None
    return TaskResponse(
        id=task.id,
        project_id=task.project_id,
        project_name=task.project.name if task.project is not None else "",
        title=task.title,
        description=task.description,
        created_by=task.created_by,
        creator=UserSummary.model_validate(task.creator),
        assignee_id=task.assignee_id,
        assignee=UserSummary.model_validate(task.assignee) if task.assignee is not None else None,
        priority=task.priority,
        status=task.status,
        due_date=task.due_date,
        can_edit=(task.created_by == current_user.id or task.assignee_id == current_user.id),
        can_delete=(task.status == TaskStatus.TODO and project_owner_id == current_user.id),
        created_at=task.created_at,
        updated_at=task.updated_at,
    )


def _validate_assignee_membership(
    db: Session,
    project_id: uuid.UUID,
    assignee_id: Optional[uuid.UUID],
) -> None:
    if assignee_id is None:
        return
    assignee = UserRepository.get_by_id(db, assignee_id)
    if assignee is None:
        raise ResourceNotFoundError("Assignee user not found")
    if not MemberRepository.is_member(db, project_id, assignee_id):
        raise BusinessRuleError("Task assignee must be a member of the project")


def _build_candidate_state(
    task: Task,
    payload: TaskUpdateRequest | TaskPatchRequest,
) -> _CandidateTaskState:
    if isinstance(payload, TaskUpdateRequest):
        return _CandidateTaskState(
            title=payload.title,
            description=payload.description,
            assignee_id=payload.assignee_id,
            priority=payload.priority,
            status=payload.status,
            due_date=payload.due_date,
        )

    fields = payload.model_fields_set
    return _CandidateTaskState(
        title=payload.title if "title" in fields and payload.title is not None else task.title,
        description=(
            payload.description
            if "description" in fields and payload.description is not None
            else task.description
        ),
        assignee_id=payload.assignee_id if "assignee_id" in fields else task.assignee_id,
        priority=(
            payload.priority if "priority" in fields and payload.priority is not None else task.priority
        ),
        status=payload.status if "status" in fields and payload.status is not None else task.status,
        due_date=payload.due_date if "due_date" in fields else task.due_date,
    )


class TaskService:
    """Business logic and atomic transaction management for tasks."""

    @staticmethod
    def create_task(
        db: Session,
        current_user: User,
        project_id: uuid.UUID,
        payload: TaskCreateRequest,
    ) -> TaskResponse:
        project = ProjectRepository.get_by_id(db, project_id)
        if project is None:
            raise ResourceNotFoundError("Project not found")

        is_member = MemberRepository.is_member(db, project.id, current_user.id)
        authorize(
            current_user,
            PolicyAction.TASK_CREATE,
            project,
            AuthorizationContext(is_member=is_member),
        )

        _validate_assignee_membership(db, project.id, payload.assignee_id)

        task = TaskRepository.create(
            db=db,
            project_id=project.id,
            title=payload.title,
            description=payload.description,
            created_by=current_user.id,
            assignee_id=payload.assignee_id,
            priority=payload.priority,
            due_date=payload.due_date,
        )
        ActivityService.record_event(
            db,
            project_id=project.id,
            actor_id=current_user.id,
            event_type="task.created",
            summary=f"Created task '{task.title}'",
        )
        db.commit()
        loaded = TaskRepository.get_by_id(db, task.id) or task
        return _to_task_response(loaded, current_user)

    @staticmethod
    def list_project_tasks(
        db: Session,
        current_user: User,
        project_id: uuid.UUID,
    ) -> list[TaskResponse]:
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

        tasks = TaskRepository.list_by_project(db, project.id)
        return [_to_task_response(task, current_user) for task in tasks]

    @staticmethod
    def search_tasks(
        db: Session,
        current_user: User,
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
    ) -> PaginatedTasksResponse:
        tasks, total = TaskRepository.search_accessible_tasks(
            db,
            current_user.id,
            search=search,
            status=status,
            priority=priority,
            project_id=project_id,
            assigned_to_me=assigned_to_me,
            sort_by=sort_by,
            sort_order=sort_order,
            page=page,
            limit=limit,
        )
        total_pages = math.ceil(total / limit) if total > 0 else 0
        return PaginatedTasksResponse(
            items=[_to_task_response(task, current_user) for task in tasks],
            page=page,
            limit=limit,
            total=total,
            total_pages=total_pages,
        )

    @staticmethod
    def get_task(
        db: Session,
        current_user: User,
        task_id: uuid.UUID,
    ) -> TaskResponse:
        task = TaskRepository.get_by_id(db, task_id)
        if task is None:
            raise ResourceNotFoundError("Task not found")

        is_member = MemberRepository.is_member(db, task.project_id, current_user.id)
        authorize(
            current_user,
            PolicyAction.TASK_VIEW,
            task,
            AuthorizationContext(is_member=is_member),
        )
        return _to_task_response(task, current_user)

    @staticmethod
    def update_task(
        db: Session,
        current_user: User,
        task_id: uuid.UUID,
        payload: TaskUpdateRequest | TaskPatchRequest,
    ) -> TaskResponse:
        task = TaskRepository.get_by_id(db, task_id)
        if task is None:
            raise ResourceNotFoundError("Task not found")

        # Policy 5 must be evaluated against the existing persisted task before mutations
        authorize(current_user, PolicyAction.TASK_UPDATE, task)

        candidate = _build_candidate_state(task, payload)
        _validate_assignee_membership(db, task.project_id, candidate.assignee_id)

        # Policy 7 is evaluated only when transitioning the task to Completed
        if task.status != TaskStatus.COMPLETED and candidate.status == TaskStatus.COMPLETED:
            authorize(
                current_user,
                PolicyAction.TASK_COMPLETE,
                task,
                AuthorizationContext(candidate_state=candidate),
            )

        previous_status = task.status
        updated = TaskRepository.update(
            db,
            task,
            title=candidate.title,
            description=candidate.description,
            assignee_id=candidate.assignee_id,
            priority=candidate.priority,
            status=candidate.status,
            due_date=candidate.due_date,
        )
        event_type = (
            "task.completed"
            if previous_status != TaskStatus.COMPLETED and updated.status == TaskStatus.COMPLETED
            else "task.updated"
        )
        ActivityService.record_event(
            db,
            project_id=updated.project_id,
            actor_id=current_user.id,
            event_type=event_type,
            summary=f"Updated task '{updated.title}' (status: {updated.status.value})",
        )
        db.commit()
        loaded = TaskRepository.get_by_id(db, updated.id) or updated
        return _to_task_response(loaded, current_user)

    @staticmethod
    def delete_task(
        db: Session,
        current_user: User,
        task_id: uuid.UUID,
    ) -> None:
        task = TaskRepository.get_by_id(db, task_id)
        if task is None:
            raise ResourceNotFoundError("Task not found")

        authorize(
            current_user,
            PolicyAction.TASK_DELETE,
            task,
            AuthorizationContext(project_owner_id=task.project.owner_id),
        )
        project_id = task.project_id
        task_title = task.title
        TaskRepository.delete(db, task)
        ActivityService.record_event(
            db,
            project_id=project_id,
            actor_id=current_user.id,
            event_type="task.deleted",
            summary=f"Deleted task '{task_title}'",
        )
        db.commit()
