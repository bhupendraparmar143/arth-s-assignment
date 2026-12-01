"""Phase 4 tests for centralized PBAC engine and all seven mandatory policies."""

from dataclasses import dataclass
import uuid

import pytest

from app.authorization import (
    AuthorizationContext,
    AuthorizationError,
    PolicyAction,
    PolicyValidationError,
    UnknownPolicyActionError,
    authorize,
    is_authorized,
)
from app.modules.projects.project_model import Project
from app.modules.tasks.task_model import Task, TaskPriority, TaskStatus
from app.modules.users.user_model import User


@dataclass
class CandidateTask:
    title: str
    description: str
    assignee_id: uuid.UUID | None
    priority: TaskPriority
    status: TaskStatus


def _make_user(name: str, email: str) -> User:
    return User(id=uuid.uuid4(), name=name, email=email, password_hash="hashed")


def _make_project(owner: User) -> Project:
    return Project(
        id=uuid.uuid4(),
        name="ARTH Core",
        description="Core project",
        owner_id=owner.id,
    )


def _make_task(
    project: Project,
    creator: User,
    assignee: User | None = None,
    status: TaskStatus = TaskStatus.TODO,
) -> Task:
    return Task(
        id=uuid.uuid4(),
        project_id=project.id,
        title="Implement PBAC",
        description="Centralized policy engine",
        created_by=creator.id,
        assignee_id=assignee.id if assignee else None,
        priority=TaskPriority.HIGH,
        status=status,
    )


def test_policy_1_project_visibility() -> None:
    owner = _make_user("Owner", "owner@example.com")
    member = _make_user("Member", "member@example.com")
    outsider = _make_user("Outsider", "outsider@example.com")
    project = _make_project(owner)

    authorize(member, PolicyAction.PROJECT_VIEW, project, AuthorizationContext(is_member=True))

    with pytest.raises(AuthorizationError):
        authorize(outsider, PolicyAction.PROJECT_VIEW, project, AuthorizationContext(is_member=False))


def test_policy_2_project_update() -> None:
    owner = _make_user("Owner", "owner@example.com")
    member = _make_user("Member", "member@example.com")
    project = _make_project(owner)

    authorize(owner, PolicyAction.PROJECT_UPDATE, project)

    with pytest.raises(AuthorizationError):
        authorize(member, PolicyAction.PROJECT_UPDATE, project, AuthorizationContext(is_member=True))


def test_policy_3_project_delete() -> None:
    owner = _make_user("Owner", "owner@example.com")
    member = _make_user("Member", "member@example.com")
    project = _make_project(owner)

    authorize(owner, PolicyAction.PROJECT_DELETE, project)

    with pytest.raises(AuthorizationError):
        authorize(member, PolicyAction.PROJECT_DELETE, project, AuthorizationContext(is_member=True))


def test_policy_4_task_creation() -> None:
    owner = _make_user("Owner", "owner@example.com")
    member = _make_user("Member", "member@example.com")
    outsider = _make_user("Outsider", "outsider@example.com")
    project = _make_project(owner)

    authorize(member, PolicyAction.TASK_CREATE, project, AuthorizationContext(is_member=True))

    with pytest.raises(AuthorizationError):
        authorize(outsider, PolicyAction.TASK_CREATE, project, AuthorizationContext(is_member=False))


def test_policy_5_task_update_creator_assignee_and_unrelated() -> None:
    owner = _make_user("Owner", "owner@example.com")
    creator = _make_user("Creator", "creator@example.com")
    assignee = _make_user("Assignee", "assignee@example.com")
    unrelated_member = _make_user("Unrelated", "unrelated@example.com")
    project = _make_project(owner)
    task = _make_task(project, creator=creator, assignee=assignee)

    authorize(creator, PolicyAction.TASK_UPDATE, task)
    authorize(assignee, PolicyAction.TASK_UPDATE, task)

    with pytest.raises(AuthorizationError):
        authorize(unrelated_member, PolicyAction.TASK_UPDATE, task)

    # Even project owner cannot update if neither creator nor assignee
    with pytest.raises(AuthorizationError):
        authorize(owner, PolicyAction.TASK_UPDATE, task)


def test_policy_6_task_delete_requires_todo_and_project_owner() -> None:
    owner = _make_user("Owner", "owner@example.com")
    creator = _make_user("Creator", "creator@example.com")
    project = _make_project(owner)

    todo_task = _make_task(project, creator=creator, status=TaskStatus.TODO)
    in_progress_task = _make_task(project, creator=creator, status=TaskStatus.IN_PROGRESS)
    completed_task = _make_task(project, creator=creator, status=TaskStatus.COMPLETED)

    ctx = AuthorizationContext(project_owner_id=project.owner_id)

    authorize(owner, PolicyAction.TASK_DELETE, todo_task, ctx)

    with pytest.raises(AuthorizationError):
        authorize(owner, PolicyAction.TASK_DELETE, in_progress_task, ctx)

    with pytest.raises(AuthorizationError):
        authorize(owner, PolicyAction.TASK_DELETE, completed_task, ctx)

    with pytest.raises(AuthorizationError):
        authorize(creator, PolicyAction.TASK_DELETE, todo_task, ctx)


def test_policy_7_task_completion_validation() -> None:
    owner = _make_user("Owner", "owner@example.com")
    assignee = _make_user("Assignee", "assignee@example.com")
    project = _make_project(owner)
    task = _make_task(project, creator=owner, assignee=assignee, status=TaskStatus.IN_PROGRESS)

    valid_candidate = CandidateTask(
        title="Implement PBAC",
        description="All policies verified",
        assignee_id=assignee.id,
        priority=TaskPriority.HIGH,
        status=TaskStatus.COMPLETED,
    )
    authorize(
        assignee,
        PolicyAction.TASK_COMPLETE,
        task,
        AuthorizationContext(candidate_state=valid_candidate),
    )

    no_assignee = CandidateTask(
        title="Implement PBAC",
        description="All policies verified",
        assignee_id=None,
        priority=TaskPriority.HIGH,
        status=TaskStatus.COMPLETED,
    )
    with pytest.raises(PolicyValidationError, match="assigned project member"):
        authorize(
            owner,
            PolicyAction.TASK_COMPLETE,
            task,
            AuthorizationContext(candidate_state=no_assignee),
        )

    blank_description = CandidateTask(
        title="Implement PBAC",
        description="   ",
        assignee_id=assignee.id,
        priority=TaskPriority.HIGH,
        status=TaskStatus.COMPLETED,
    )
    with pytest.raises(PolicyValidationError, match="non-empty description"):
        authorize(
            assignee,
            PolicyAction.TASK_COMPLETE,
            task,
            AuthorizationContext(candidate_state=blank_description),
        )

    blank_title = CandidateTask(
        title=" ",
        description="Valid description",
        assignee_id=assignee.id,
        priority=TaskPriority.HIGH,
        status=TaskStatus.COMPLETED,
    )
    with pytest.raises(PolicyValidationError, match="non-empty title"):
        authorize(
            assignee,
            PolicyAction.TASK_COMPLETE,
            task,
            AuthorizationContext(candidate_state=blank_title),
        )


def test_supporting_policies_and_engine_guards() -> None:
    owner = _make_user("Owner", "owner@example.com")
    member = _make_user("Member", "member@example.com")
    project = _make_project(owner)
    task = _make_task(project, creator=owner, assignee=member)

    authorize(owner, PolicyAction.PROJECT_MANAGE_MEMBERS, project)
    assert is_authorized(member, PolicyAction.PROJECT_MANAGE_MEMBERS, project) is False

    authorize(member, PolicyAction.TASK_VIEW, task, AuthorizationContext(is_member=True))
    assert is_authorized(member, PolicyAction.TASK_VIEW, task, AuthorizationContext(is_member=False)) is False

    with pytest.raises(UnknownPolicyActionError):
        authorize(owner, "invalid:action", project)


def test_yaml_policy_configuration_loads_all_mandatory_policies() -> None:
    from app.authorization.policy_engine import load_policy_registry

    registry = load_policy_registry()
    expected_actions = {
        "project:view",
        "project:update",
        "project:delete",
        "project:manage_members",
        "task:create",
        "task:view",
        "task:update",
        "task:delete",
        "task:complete",
    }
    assert expected_actions.issubset(set(registry.keys()))
    assert registry["task:update"].match == "any"
    assert registry["task:delete"].match == "all"
