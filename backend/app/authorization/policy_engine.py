"""Centralized Policy-Based Access Control (PBAC) engine driven by policies.yaml."""

import enum
import logging
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable

import yaml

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
    can_view_task,
    explain_task_completion_failure,
)
from app.modules.projects.project_model import Project
from app.modules.tasks.task_model import Task, TaskStatus
from app.modules.users.user_model import User

logger = logging.getLogger("arth.authorization")

DEFAULT_POLICY_FILE = Path(__file__).with_name("policies.yaml")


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


_RESOURCE_TYPES: dict[str, type[Any]] = {
    "Project": Project,
    "Task": Task,
}


def _is_task_creator(user: User, task: Task, _ctx: AuthorizationContext) -> bool:
    return task.created_by == user.id


def _is_task_assignee(user: User, task: Task, _ctx: AuthorizationContext) -> bool:
    return task.assignee_id == user.id


def _is_task_todo(_user: User, task: Task, _ctx: AuthorizationContext) -> bool:
    return task.status == TaskStatus.TODO


def _is_task_project_owner(user: User, task: Task, ctx: AuthorizationContext) -> bool:
    owner_id = (
        ctx.project_owner_id
        if ctx.project_owner_id is not None
        else getattr(getattr(task, "project", None), "owner_id", None)
    )
    return owner_id == user.id


def _has_valid_completion_state(user: User, task: Task, ctx: AuthorizationContext) -> bool:
    return can_complete_task(user, task, ctx.candidate_state)


_CONDITION_PREDICATES: dict[str, Callable[[User, Any, AuthorizationContext], bool]] = {
    "is_project_member": can_view_project,
    "is_project_owner": can_update_project,
    "can_delete_project": can_delete_project,
    "can_manage_project_members": can_manage_project_members,
    "can_create_task": can_create_task,
    "is_task_project_member": can_view_task,
    "is_task_creator": _is_task_creator,
    "is_task_assignee": _is_task_assignee,
    "is_task_todo": _is_task_todo,
    "is_task_project_owner": _is_task_project_owner,
    "has_valid_completion_state": _has_valid_completion_state,
}


@dataclass(frozen=True)
class PolicyDefinition:
    """Loaded declarative policy definition."""

    action: str
    expected_type: type[Any]
    match: str
    conditions: tuple[str, ...]
    deny_message: str


@lru_cache
def load_policy_registry(policy_file: Path = DEFAULT_POLICY_FILE) -> dict[str, PolicyDefinition]:
    """Load and validate PBAC policy definitions from YAML."""
    raw = yaml.safe_load(policy_file.read_text(encoding="utf-8")) or {}
    policies_raw = raw.get("policies")
    if not isinstance(policies_raw, dict):
        raise ValueError("Invalid PBAC policy configuration: missing 'policies' mapping")

    registry: dict[str, PolicyDefinition] = {}
    for action_name, spec in policies_raw.items():
        resource_name = spec.get("resource_type")
        if resource_name not in _RESOURCE_TYPES:
            raise ValueError(f"Unsupported resource_type '{resource_name}' in policy '{action_name}'")

        match_mode = spec.get("match", "all")
        if match_mode not in ("all", "any"):
            raise ValueError(f"Invalid match mode '{match_mode}' in policy '{action_name}'")

        conditions = tuple(spec.get("conditions", []))
        if not conditions:
            raise ValueError(f"Policy '{action_name}' must define at least one condition")
        for cond in conditions:
            if cond not in _CONDITION_PREDICATES:
                raise ValueError(f"Unknown condition '{cond}' in policy '{action_name}'")

        registry[action_name] = PolicyDefinition(
            action=action_name,
            expected_type=_RESOURCE_TYPES[resource_name],
            match=match_mode,
            conditions=conditions,
            deny_message=str(spec.get("deny_message") or "Access denied"),
        )

    return registry


def _evaluate_policy(
    policy: PolicyDefinition,
    user: User,
    resource: Any,
    context: AuthorizationContext,
) -> bool:
    results = (
        _CONDITION_PREDICATES[cond](user, resource, context)
        for cond in policy.conditions
    )
    return all(results) if policy.match == "all" else any(results)


def _resolve_action(action: PolicyAction | str) -> str:
    if isinstance(action, PolicyAction):
        return action.value
    registry = load_policy_registry()
    if action not in registry:
        raise UnknownPolicyActionError(str(action))
    return action


def authorize(
    user: User,
    action: PolicyAction | str,
    resource: Any,
    context: AuthorizationContext | None = None,
) -> None:
    """Central PBAC entry point: evaluates policies loaded from policies.yaml."""
    if user is None:
        raise AuthorizationError("Authenticated user is required for authorization")
    if resource is None:
        raise AuthorizationError("Target resource is required for authorization")

    action_key = _resolve_action(action)
    registry = load_policy_registry()
    policy = registry.get(action_key)
    if policy is None:
        raise UnknownPolicyActionError(action_key)

    if not isinstance(resource, policy.expected_type):
        raise TypeError(
            f"Policy '{action_key}' expects {policy.expected_type.__name__}, "
            f"got {type(resource).__name__}"
        )

    eval_context = context or AuthorizationContext()
    if _evaluate_policy(policy, user, resource, eval_context):
        return

    logger.warning(
        "PBAC deny: user=%s action=%s resource=%s(%s)",
        user.id,
        action_key,
        type(resource).__name__,
        getattr(resource, "id", "unknown"),
    )

    if action_key == PolicyAction.TASK_COMPLETE.value:
        raise PolicyValidationError(
            explain_task_completion_failure(eval_context.candidate_state)
        )

    raise AuthorizationError(policy.deny_message)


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
