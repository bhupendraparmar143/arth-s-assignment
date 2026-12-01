"""Phase 5 tests for Project CRUD APIs and centralized PBAC enforcement."""

import uuid

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.modules.members.member_model import ProjectMember
from app.modules.members.member_repository import MemberRepository
from app.modules.users.user_repository import UserRepository


def _create_user_and_headers(client: TestClient, name: str, email: str) -> dict[str, str]:
    client.post(
        "/api/auth/register",
        json={"name": name, "email": email, "password": "StrongPass1"},
    )
    resp = client.post(
        "/api/auth/login",
        json={"email": email, "password": "StrongPass1"},
    )
    return {"Authorization": f"Bearer {resp.json()['data']['access_token']}"}


def test_unauthenticated_project_requests_return_401(client: TestClient) -> None:
    fake_id = str(uuid.uuid4())
    assert client.post("/api/projects", json={"name": "Test", "description": "Desc"}).status_code == 401
    assert client.get("/api/projects").status_code == 401
    assert client.get(f"/api/projects/{fake_id}").status_code == 401
    assert client.put(f"/api/projects/{fake_id}", json={"name": "New", "description": ""}).status_code == 401
    assert client.delete(f"/api/projects/{fake_id}").status_code == 401


def test_create_project_adds_owner_as_member(client: TestClient, db_session: Session) -> None:
    owner_headers = _create_user_and_headers(client, "Alice Owner", "alice@example.com")

    resp = client.post(
        "/api/projects",
        json={"name": "ARTH Platform", "description": "Jira-inspired tracker"},
        headers=owner_headers,
    )
    assert resp.status_code == 201
    project = resp.json()["data"]
    assert project["name"] == "ARTH Platform"
    assert project["member_count"] == 1
    assert project["task_count"] == 0
    assert project["is_owner"] is True

    owner = UserRepository.get_by_email(db_session, "alice@example.com")
    assert owner is not None
    assert MemberRepository.is_member(db_session, uuid.UUID(project["id"]), owner.id) is True


def test_list_and_get_projects_enforce_visibility_policy(
    client: TestClient, db_session: Session
) -> None:
    alice_headers = _create_user_and_headers(client, "Alice", "alice@example.com")
    bob_headers = _create_user_and_headers(client, "Bob", "bob@example.com")

    created = client.post(
        "/api/projects",
        json={"name": "Private Alpha", "description": "Alice only"},
        headers=alice_headers,
    )
    project_id = created.json()["data"]["id"]

    # Bob is not a member yet -> excluded from list and denied 403 on detail
    bob_list = client.get("/api/projects", headers=bob_headers).json()["data"]
    assert bob_list == []

    bob_detail = client.get(f"/api/projects/{project_id}", headers=bob_headers)
    assert bob_detail.status_code == 403

    # Add Bob directly in DB to verify Policy 1 allows member access
    bob = UserRepository.get_by_email(db_session, "bob@example.com")
    assert bob is not None
    MemberRepository.add_member(db_session, uuid.UUID(project_id), bob.id)
    db_session.commit()

    bob_list_after = client.get("/api/projects", headers=bob_headers).json()["data"]
    assert len(bob_list_after) == 1
    assert bob_list_after[0]["is_owner"] is False

    bob_detail_after = client.get(f"/api/projects/{project_id}", headers=bob_headers)
    assert bob_detail_after.status_code == 200
    assert bob_detail_after.json()["data"]["member_count"] == 2

    # Non-existent project returns 404
    assert client.get(f"/api/projects/{uuid.uuid4()}", headers=alice_headers).status_code == 404


def test_update_and_delete_project_enforce_owner_policies(
    client: TestClient, db_session: Session
) -> None:
    alice_headers = _create_user_and_headers(client, "Alice", "alice@example.com")
    bob_headers = _create_user_and_headers(client, "Bob", "bob@example.com")

    created = client.post(
        "/api/projects",
        json={"name": "Project X", "description": "Initial"},
        headers=alice_headers,
    )
    project_id = created.json()["data"]["id"]

    # Add Bob as a member
    bob = UserRepository.get_by_email(db_session, "bob@example.com")
    assert bob is not None
    MemberRepository.add_member(db_session, uuid.UUID(project_id), bob.id)
    db_session.commit()

    # Bob (member, non-owner) cannot update or delete
    assert (
        client.put(
            f"/api/projects/{project_id}",
            json={"name": "Hijacked", "description": "Nope"},
            headers=bob_headers,
        ).status_code
        == 403
    )
    assert client.delete(f"/api/projects/{project_id}", headers=bob_headers).status_code == 403

    # Alice (owner) can update
    updated = client.put(
        f"/api/projects/{project_id}",
        json={"name": "Project X v2", "description": "Updated"},
        headers=alice_headers,
    )
    assert updated.status_code == 200
    assert updated.json()["data"]["name"] == "Project X v2"

    # Alice (owner) can delete and memberships cascade
    deleted = client.delete(f"/api/projects/{project_id}", headers=alice_headers)
    assert deleted.status_code == 204
    assert client.get(f"/api/projects/{project_id}", headers=alice_headers).status_code == 404
    assert db_session.query(ProjectMember).count() == 0
