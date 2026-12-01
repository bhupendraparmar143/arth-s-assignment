"""Phase 6 tests for Project Membership APIs, PBAC rules, and atomic task unassignment."""

import uuid

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.modules.tasks.task_model import Task, TaskPriority, TaskStatus


def _register_and_login(client: TestClient, name: str, email: str) -> tuple[str, dict[str, str]]:
    reg = client.post(
        "/api/auth/register",
        json={"name": name, "email": email, "password": "StrongPass1"},
    )
    user_id = reg.json()["data"]["id"]
    login = client.post(
        "/api/auth/login",
        json={"email": email, "password": "StrongPass1"},
    )
    return user_id, {"Authorization": f"Bearer {login.json()['data']['access_token']}"}


def test_membership_endpoints_require_auth(client: TestClient) -> None:
    pid = str(uuid.uuid4())
    uid = str(uuid.uuid4())
    assert client.get(f"/api/projects/{pid}/members").status_code == 401
    assert client.post(f"/api/projects/{pid}/members", json={"email": "a@b.com"}).status_code == 401
    assert client.delete(f"/api/projects/{pid}/members/{uid}").status_code == 401


def test_add_list_and_prevent_duplicate_members(client: TestClient) -> None:
    owner_id, owner_headers = _register_and_login(client, "Alice", "alice@example.com")
    bob_id, bob_headers = _register_and_login(client, "Bob", "bob@example.com")
    carol_id, carol_headers = _register_and_login(client, "Carol", "carol@example.com")

    proj = client.post(
        "/api/projects",
        json={"name": "Team Alpha", "description": "Collab"},
        headers=owner_headers,
    ).json()["data"]
    pid = proj["id"]

    # Add Bob by email and Carol by user_id
    add_bob = client.post(
        f"/api/projects/{pid}/members",
        json={"email": "BOB@example.com"},
        headers=owner_headers,
    )
    assert add_bob.status_code == 201
    assert add_bob.json()["data"]["user_id"] == bob_id
    assert add_bob.json()["data"]["is_owner"] is False

    add_carol = client.post(
        f"/api/projects/{pid}/members",
        json={"user_id": carol_id},
        headers=owner_headers,
    )
    assert add_carol.status_code == 201

    # Duplicate membership returns 409
    dup = client.post(
        f"/api/projects/{pid}/members",
        json={"email": "bob@example.com"},
        headers=owner_headers,
    )
    assert dup.status_code == 409

    # Non-existent user returns 404
    missing_user = client.post(
        f"/api/projects/{pid}/members",
        json={"email": "ghost@example.com"},
        headers=owner_headers,
    )
    assert missing_user.status_code == 404

    # Members can list members; non-owner member cannot add/remove members
    bob_list = client.get(f"/api/projects/{pid}/members", headers=bob_headers)
    assert bob_list.status_code == 200
    assert len(bob_list.json()["data"]) == 3

    dan_id, dan_headers = _register_and_login(client, "Dan", "dan@example.com")
    assert client.get(f"/api/projects/{pid}/members", headers=dan_headers).status_code == 403
    assert (
        client.post(
            f"/api/projects/{pid}/members",
            json={"user_id": dan_id},
            headers=bob_headers,
        ).status_code
        == 403
    )
    assert client.delete(f"/api/projects/{pid}/members/{carol_id}", headers=bob_headers).status_code == 403
    assert client.delete(f"/api/projects/{pid}/members/{owner_id}", headers=carol_headers).status_code == 403


def test_remove_member_blocks_owner_and_unassigns_tasks(
    client: TestClient, db_session: Session
) -> None:
    owner_id, owner_headers = _register_and_login(client, "Alice", "alice@example.com")
    bob_id, bob_headers = _register_and_login(client, "Bob", "bob@example.com")

    proj_a = client.post(
        "/api/projects",
        json={"name": "Project A", "description": "A"},
        headers=owner_headers,
    ).json()["data"]["id"]
    proj_b = client.post(
        "/api/projects",
        json={"name": "Project B", "description": "B"},
        headers=owner_headers,
    ).json()["data"]["id"]

    client.post(f"/api/projects/{proj_a}/members", json={"user_id": bob_id}, headers=owner_headers)
    client.post(f"/api/projects/{proj_b}/members", json={"user_id": bob_id}, headers=owner_headers)

    # Owner cannot remove themselves
    self_remove = client.delete(
        f"/api/projects/{proj_a}/members/{owner_id}",
        headers=owner_headers,
    )
    assert self_remove.status_code == 400

    # Create tasks assigned to Bob in both projects
    task_a = Task(
        project_id=uuid.UUID(proj_a),
        title="Task in A",
        description="Assigned to Bob",
        created_by=uuid.UUID(owner_id),
        assignee_id=uuid.UUID(bob_id),
        priority=TaskPriority.MEDIUM,
        status=TaskStatus.TODO,
    )
    task_b = Task(
        project_id=uuid.UUID(proj_b),
        title="Task in B",
        description="Also assigned to Bob",
        created_by=uuid.UUID(owner_id),
        assignee_id=uuid.UUID(bob_id),
        priority=TaskPriority.LOW,
        status=TaskStatus.TODO,
    )
    db_session.add_all([task_a, task_b])
    db_session.commit()

    # Remove Bob from Project A
    removed = client.delete(
        f"/api/projects/{proj_a}/members/{bob_id}",
        headers=owner_headers,
    )
    assert removed.status_code == 204

    # Bob loses visibility to Project A, retains Project B
    assert client.get(f"/api/projects/{proj_a}", headers=bob_headers).status_code == 403
    assert client.get(f"/api/projects/{proj_b}", headers=bob_headers).status_code == 200

    # Removing again returns 404
    assert client.delete(f"/api/projects/{proj_a}/members/{bob_id}", headers=owner_headers).status_code == 404

    db_session.refresh(task_a)
    db_session.refresh(task_b)
    assert task_a.assignee_id is None
    assert task_b.assignee_id == uuid.UUID(bob_id)
