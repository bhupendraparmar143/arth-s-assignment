"""Project-level PBAC policy evaluators (Policies 1, 2, 3, 4, and member management)."""

import uuid
from dataclasses import dataclass
from typing import Any, Optional

from app.modules.projects.project_model import Project
from app.modules.users.user_model import User


@dataclass(frozen=True)
class AuthorizationContext:
    """Authoritative database-backed context supplied by services to the policy engine."""

    is_member: bool = False
    project_owner_id: Optional[uuid.UUID] = None
    candidate_state: Optional[Any] = None


def can_view_project(user: User, project: Project, context: AuthorizationContext) -> bool:
    """Policy 1: A user can view a project only if they are a member of that project."""
    return bool(context.is_member)


def can_update_project(user: User, project: Project, _context: AuthorizationContext) -> bool:
    """Policy 2: Only the project owner can update project details."""
    return project.owner_id == user.id


def can_delete_project(user: User, project: Project, _context: AuthorizationContext) -> bool:
    """Policy 3: Only the project owner can delete a project."""
    return project.owner_id == user.id


def can_manage_project_members(
    user: User, project: Project, _context: AuthorizationContext
) -> bool:
    """Supporting policy: Only the project owner can add or remove project members."""
    return project.owner_id == user.id


def can_create_task(user: User, project: Project, context: AuthorizationContext) -> bool:
    """Policy 4: Only members of the relevant project can create tasks."""
    return bool(context.is_member)
