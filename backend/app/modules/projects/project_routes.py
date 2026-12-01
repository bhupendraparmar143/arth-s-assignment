"""HTTP routes for project management operations."""

import uuid

from fastapi import APIRouter, Depends, Response, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.core.responses import success_response
from app.modules.projects.project_schemas import ProjectCreateRequest, ProjectUpdateRequest
from app.modules.projects.project_service import ProjectService
from app.modules.users.user_model import User

router = APIRouter(prefix="/api/projects", tags=["Projects"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> JSONResponse:
    """Create a project owned by the authenticated user."""
    project = ProjectService.create_project(db, current_user, payload)
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content=success_response(
            data=project.model_dump(mode="json"),
            message="Project created successfully",
        ),
    )


@router.get("")
def list_projects(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List projects accessible to the authenticated user."""
    projects = ProjectService.list_accessible_projects(db, current_user)
    return success_response(
        data=[project.model_dump(mode="json") for project in projects],
        message="Projects retrieved successfully",
    )


@router.get("/{project_id}")
def get_project(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve a single project if the authenticated user is a member."""
    project = ProjectService.get_project(db, current_user, project_id)
    return success_response(
        data=project.model_dump(mode="json"),
        message="Project retrieved successfully",
    )


@router.put("/{project_id}")
def update_project(
    project_id: uuid.UUID,
    payload: ProjectUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update a project (owner only)."""
    project = ProjectService.update_project(db, current_user, project_id, payload)
    return success_response(
        data=project.model_dump(mode="json"),
        message="Project updated successfully",
    )


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    """Delete a project (owner only) and cascade dependent records."""
    ProjectService.delete_project(db, current_user, project_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
