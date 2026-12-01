"""Phase 9 tests for Dashboard statistics API and project-visibility scoping."""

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


def test_dashboard_requires_authentication(client: TestClient) -> None:
    assert client.get("/api/dashboard/stats").status_code == 401


def test_dashboard_empty_user_returns_zeros(client: TestClient) -> None:
    _uid, headers = _register_and_login(client, "Fresh User", "fresh@example.com")
    resp = client.get("/api/dashboard/stats", headers=headers)
    assert resp.status_code == 200
    stats = resp.json()["data"]
    assert stats["total_projects"] == 0
    assert stats["active_projects"] == 0
    assert stats["total_tasks"] == 0
    assert stats["todo_tasks"] == 0
    assert stats["in_progress_tasks"] == 0
    assert stats["completed_tasks"] == 0
    assert stats["pending_tasks"] == 0
    assert stats["assigned_to_me_tasks"] == 0
    assert stats["priority_breakdown"] == {"low": 0, "medium": 0, "high": 0}
    assert stats["recent_projects"] == []
    assert stats["recent_tasks"] == []


def test_dashboard_stats_respect_project_visibility_and_definitions(client: TestClient) -> None:
    alice_id, alice_headers = _register_and_login(client, "Alice", "alice@example.com")
    bob_id, bob_headers = _register_and_login(client, "Bob", "bob@example.com")
    _carol_id, carol_headers = _register_and_login(client, "Carol", "carol@example.com")

    # Project 1 (shared between Alice and Bob): 1 Todo, 1 In Progress (assigned Bob), 1 Completed
    p1 = client.post(
        "/api/projects",
        json={"name": "Shared Active", "description": "Active"},
        headers=alice_headers,
    ).json()["data"]["id"]
    client.post(f"/api/projects/{p1}/members", json={"user_id": bob_id}, headers=alice_headers)

    client.post(
        f"/api/projects/{p1}/tasks",
        json={"title": "Todo task", "description": "Pending", "assignee_id": alice_id, "priority": "High"},
        headers=alice_headers,
    )
    t_prog = client.post(
        f"/api/projects/{p1}/tasks",
        json={"title": "Active task", "description": "WIP", "assignee_id": bob_id, "priority": "Medium"},
        headers=alice_headers,
    ).json()["data"]
    client.patch(f"/api/tasks/{t_prog['id']}", json={"status": "In Progress"}, headers=bob_headers)

    t_done = client.post(
        f"/api/projects/{p1}/tasks",
        json={"title": "Done task", "description": "Finished", "assignee_id": alice_id, "priority": "Low"},
        headers=alice_headers,
    ).json()["data"]
    client.patch(f"/api/tasks/{t_done['id']}", json={"status": "Completed"}, headers=alice_headers)

    # Project 2 (Alice only, all tasks Completed -> NOT counted as active_projects)
    p2 = client.post(
        "/api/projects",
        json={"name": "Alice Finished", "description": "Done"},
        headers=alice_headers,
    ).json()["data"]["id"]
    t_p2 = client.post(
        f"/api/projects/{p2}/tasks",
        json={"title": "Wrapped up", "description": "All good", "assignee_id": alice_id, "priority": "Low"},
        headers=alice_headers,
    ).json()["data"]
    client.patch(f"/api/tasks/{t_p2['id']}", json={"status": "Completed"}, headers=alice_headers)

    # Project 3 (Carol private project -> never visible to Alice or Bob)
    p3 = client.post(
        "/api/projects",
        json={"name": "Carol Secret", "description": "Private"},
        headers=carol_headers,
    ).json()["data"]["id"]
    client.post(
        f"/api/projects/{p3}/tasks",
        json={"title": "Secret task", "description": "Hidden", "priority": "High"},
        headers=carol_headers,
    )

    # Verify Alice stats
    alice_stats = client.get("/api/dashboard/stats", headers=alice_headers).json()["data"]
    assert alice_stats["total_projects"] == 2
    assert alice_stats["active_projects"] == 1
    assert alice_stats["total_tasks"] == 4
    assert alice_stats["todo_tasks"] == 1
    assert alice_stats["in_progress_tasks"] == 1
    assert alice_stats["completed_tasks"] == 2
    assert alice_stats["pending_tasks"] == 2
    assert alice_stats["assigned_to_me_tasks"] == 3
    assert alice_stats["priority_breakdown"] == {"low": 2, "medium": 1, "high": 1}
    assert len(alice_stats["recent_projects"]) == 2
    assert len(alice_stats["recent_tasks"]) == 4

    # Verify Bob stats (only Project 1)
    bob_stats = client.get("/api/dashboard/stats", headers=bob_headers).json()["data"]
    assert bob_stats["total_projects"] == 1
    assert bob_stats["active_projects"] == 1
    assert bob_stats["total_tasks"] == 3
    assert bob_stats["todo_tasks"] == 1
    assert bob_stats["in_progress_tasks"] == 1
    assert bob_stats["completed_tasks"] == 1
    assert bob_stats["pending_tasks"] == 2
    assert bob_stats["assigned_to_me_tasks"] == 1
    assert len(bob_stats["recent_projects"]) == 1
    assert bob_stats["recent_projects"][0]["id"] == p1
