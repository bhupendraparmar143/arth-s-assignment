"""Phase 17 tests for audit logging and PBAC-scoped project activity timeline."""

from fastapi.testclient import TestClient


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


def test_project_activity_timeline_records_events_and_enforces_visibility(
    client: TestClient,
) -> None:
    owner_id, owner_headers = _register_and_login(client, "Alice", "alice@example.com")
    bob_id, bob_headers = _register_and_login(client, "Bob", "bob@example.com")
    _outsider_id, outsider_headers = _register_and_login(client, "Eve", "eve@example.com")

    proj = client.post(
        "/api/projects",
        json={"name": "Timeline Project", "description": "Audit test"},
        headers=owner_headers,
    ).json()["data"]
    pid = proj["id"]

    client.post(f"/api/projects/{pid}/members", json={"user_id": bob_id}, headers=owner_headers)
    task = client.post(
        f"/api/projects/{pid}/tasks",
        json={"title": "Audit task", "description": "Track lifecycle", "assignee_id": bob_id},
        headers=bob_headers,
    ).json()["data"]
    client.patch(
        f"/api/tasks/{task['id']}",
        json={"status": "Completed"},
        headers=bob_headers,
    )

    # Non-member cannot view activity timeline (Policy 1)
    assert client.get(f"/api/projects/{pid}/activity", headers=outsider_headers).status_code == 403

    # Project member can view ordered activity timeline
    resp = client.get(f"/api/projects/{pid}/activity", headers=bob_headers)
    assert resp.status_code == 200
    events = resp.json()["data"]
    event_types = [e["event_type"] for e in events]
    assert "project.created" in event_types
    assert "member.added" in event_types
    assert "task.created" in event_types
    assert "task.completed" in event_types
    assert owner_id != bob_id
