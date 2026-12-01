"""HTTP routes for project membership management."""

import uuid

from fastapi import APIRouter, Depends, Response, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.core.responses import success_response
from app.modules.members.member_schemas import AddMemberRequest
from app.modules.members.member_service import MemberService
from app.modules.users.user_model import User

router = APIRouter(prefix="/api/projects/{project_id}/members", tags=["Project Members"])


@router.get("")
def list_project_members(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List members of a project (accessible to project members)."""
    members = MemberService.list_members(db, current_user, project_id)
    return success_response(
        data=[member.model_dump(mode="json") for member in members],
        message="Project members retrieved successfully",
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def add_project_member(
    project_id: uuid.UUID,
    payload: AddMemberRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> JSONResponse:
    """Add an existing registered user to a project (owner only)."""
    member = MemberService.add_member(db, current_user, project_id, payload)
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content=success_response(
            data=member.model_dump(mode="json"),
            message="Project member added successfully",
        ),
    )


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_project_member(
    project_id: uuid.UUID,
    user_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    """Remove a project member (owner only) and unassign their tasks in the project."""
    MemberService.remove_member(db, current_user, project_id, user_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
