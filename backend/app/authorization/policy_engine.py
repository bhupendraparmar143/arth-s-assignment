"""Centralized Policy-Based Access Control (PBAC) policy engine."""

import enum
import logging
from dataclasses import dataclass
from typing import Any, Callable

from app.authorization.authorization_errors import (
    AuthorizationError,
    PolicyValidationError,
    UnknownPolicyActionError,
)
from app.authorization.project_policies import (
    AuthorizationContext,
    can_create_task,
    can_delete_project,
    can_manage_project_members,
    can_update_project,
    can_view_project,
)
from app.authorization.task_policies import (
    can_complete_task,
    can_delete_task,
    can_update_task,
    can_view_task,
    explain_task_completion_failure,
)
from app.modules.projects.project_model import Project
from app.modules.tasks.task_model import Task
from app.modules.users.user_model import User

logger = logging.getLogger("arth.authorization")


class PolicyAction(str, enum.Enum):
    """Canonical authorization actions enforced by the centralized PBAC engine."""

    PROJECT_VIEW = "project:view"
    PROJECT_UPDATE = "project:update"
    PROJECT_DELETE = "project:delete"
    PROJECT_MANAGE_MEMBERS = "project:manage_members"
    TASK_CREATE = "task:create"
    TASK_VIEW = "task:view"
    TASK_UPDATE = "task:update"
    TASK_DELETE = "task:delete"
    TASK_COMPLETE = "task:complete"


@dataclass(frozen=True)
class _PolicyRule:
    expected_type: type[Any]
    evaluator: Callable[[User, Any, AuthorizationContext], bool]
    deny_message: str


def _evaluate_task_completion(user: User, task: Task, context: AuthorizationContext) -> bool:
    return can_complete_task(user, task, context.candidate_state)


_POLICY_REGISTRY: dict[PolicyAction, _PolicyRule] = {
    PolicyAction.PROJECT_VIEW: _PolicyRule(
        expected_type=Project,
        evaluator=can_view_project,
        deny_message="You must be a member of this project to view it",
    ),
    PolicyAction.PROJECT_UPDATE: _PolicyRule(
        expected_type=Project,
        evaluator=can_update_project,
        deny_message="Only the project owner can update project details",
    ),
    PolicyAction.PROJECT_DELETE: _PolicyRule(
        expected_type=Project,
        evaluator=can_delete_project,
        deny_message="Only the project owner can delete this project",
    ),
    PolicyAction.PROJECT_MANAGE_MEMBERS: _PolicyRule(
        expected_type=Project,
        evaluator=can_manage_project_members,
        deny_message="Only the project owner can manage project members",
    ),
    PolicyAction.TASK_CREATE: _PolicyRule(
        expected_type=Project,
        evaluator=can_create_task,
        deny_message="Only project members can create tasks in this project",
    ),
    PolicyAction.TASK_VIEW: _PolicyRule(
        expected_type=Task,
        evaluator=can_view_task,
        deny_message="You must be a member of the project to view this task",
    ),
    PolicyAction.TASK_UPDATE: _PolicyRule(
        expected_type=Task,
        evaluator=can_update_task,
        deny_message="Only the task creator or current assignee can update this task",
    ),
    PolicyAction.TASK_DELETE: _PolicyRule(
        expected_type=Task,
        evaluator=can_delete_task,
        deny_message="Tasks can only be deleted by the project owner while in Todo status",
    ),
    PolicyAction.TASK_COMPLETE: _PolicyRule(
        expected_type=Task,
        evaluator=_evaluate_task_completion,
        deny_message="Task completion requirements are not met",
    ),
}


def _resolve_action(action: PolicyAction | str) -> PolicyAction:
    if isinstance(action, PolicyAction):
        return action
    try:
        return PolicyAction(action)
    except ValueError as exc:
        raise UnknownPolicyActionError(str(action)) from exc


def authorize(
    user: User,
    action: PolicyAction | str,
    resource: Any,
    context: AuthorizationContext | None = None,
) -> None:
    """Central PBAC entry point: raises AuthorizationError or PolicyValidationError on deny."""
    if user is None:
        raise AuthorizationError("Authenticated user is required for authorization")
    if resource is None:
        raise AuthorizationError("Target resource is required for authorization")

    policy_action = _resolve_action(action)
    rule = _POLICY_REGISTRY[policy_action]
    if not isinstance(resource, rule.expected_type):
        raise TypeError(
            f"Policy '{policy_action.value}' expects {rule.expected_type.__name__}, "
            f"got {type(resource).__name__}"
        )

    eval_context = context or AuthorizationContext()
    allowed = rule.evaluator(user, resource, eval_context)
    if allowed:
        return

    logger.warning(
        "PBAC deny: user=%s action=%s resource=%s(%s)",
        user.id,
        policy_action.value,
        type(resource).__name__,
        getattr(resource, "id", "unknown"),
    )

    if policy_action == PolicyAction.TASK_COMPLETE:
        raise PolicyValidationError(
            explain_task_completion_failure(eval_context.candidate_state)
        )

    raise AuthorizationError(rule.deny_message)


def is_authorized(
    user: User,
    action: PolicyAction | str,
    resource: Any,
    context: AuthorizationContext | None = None,
) -> bool:
    """Non-throwing convenience wrapper returning True when policy allows."""
    try:
        authorize(user, action, resource, context)
        return True
    except (AuthorizationError, PolicyValidationError):
        return False
