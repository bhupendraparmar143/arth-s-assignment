"""HTTP routes for project-scoped and direct task operations."""

import uuid

from fastapi import APIRouter, Depends, Response, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.core.responses import success_response
from app.modules.tasks.task_schemas import (
    TaskCreateRequest,
    TaskPatchRequest,
    TaskUpdateRequest,
)
from app.modules.tasks.task_service import TaskService
from app.modules.users.user_model import User

router = APIRouter(prefix="/api", tags=["Tasks"])


@router.post("/projects/{project_id}/tasks", status_code=status.HTTP_201_CREATED)
def create_task(
    project_id: uuid.UUID,
    payload: TaskCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> JSONResponse:
    """Create a task within a project (project members only)."""
    task = TaskService.create_task(db, current_user, project_id, payload)
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content=success_response(
            data=task.model_dump(mode="json"),
            message="Task created successfully",
        ),
    )


@router.get("/projects/{project_id}/tasks")
def list_project_tasks(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List tasks belonging to a specific project (project members only)."""
    tasks = TaskService.list_project_tasks(db, current_user, project_id)
    return success_response(
        data=[task.model_dump(mode="json") for task in tasks],
        message="Project tasks retrieved successfully",
    )


@router.get("/tasks/{task_id}")
def get_task(
    task_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve a single task (project members only)."""
    task = TaskService.get_task(db, current_user, task_id)
    return success_response(
        data=task.model_dump(mode="json"),
        message="Task retrieved successfully",
    )


@router.put("/tasks/{task_id}")
def update_task(
    task_id: uuid.UUID,
    payload: TaskUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Fully update a task (creator or current assignee only)."""
    task = TaskService.update_task(db, current_user, task_id, payload)
    return success_response(
        data=task.model_dump(mode="json"),
        message="Task updated successfully",
    )


@router.patch("/tasks/{task_id}")
def patch_task(
    task_id: uuid.UUID,
    payload: TaskPatchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Partially update a task (creator or current assignee only)."""
    task = TaskService.update_task(db, current_user, task_id, payload)
    return success_response(
        data=task.model_dump(mode="json"),
        message="Task updated successfully",
    )


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    """Delete a task (project owner only, and only while status is Todo)."""
    TaskService.delete_task(db, current_user, task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
