"""Phase 13 End-to-End multi-user API integration test covering all modules and PBAC policies."""

from fastapi.testclient import TestClient


def test_complete_two_user_project_task_pbac_workflow(client: TestClient) -> None:
    # 1 & 2. Register User A and User B
    reg_a = client.post(
        "/api/auth/register",
        json={"name": "User A", "email": "usera@example.com", "password": "StrongPass1"},
    )
    assert reg_a.status_code == 201
    user_a_id = reg_a.json()["data"]["id"]

    reg_b = client.post(
        "/api/auth/register",
        json={"name": "User B", "email": "userb@example.com", "password": "StrongPass1"},
    )
    assert reg_b.status_code == 201
    user_b_id = reg_b.json()["data"]["id"]

    # 3. Log in as User A
    token_a = client.post(
        "/api/auth/login",
        json={"email": "usera@example.com", "password": "StrongPass1"},
    ).json()["data"]["access_token"]
    headers_a = {"Authorization": f"Bearer {token_a}"}

    # 4. User A creates a project
    proj = client.post(
        "/api/projects",
        json={"name": "E2E Workspace", "description": "Full workflow project"},
        headers=headers_a,
    )
    assert proj.status_code == 201
    project_id = proj.json()["data"]["id"]

    # 5. User A adds User B as a member
    add_b = client.post(
        f"/api/projects/{project_id}/members",
        json={"email": "userb@example.com"},
        headers=headers_a,
    )
    assert add_b.status_code == 201

    # 6. Log in as User B
    token_b = client.post(
        "/api/auth/login",
        json={"email": "userb@example.com", "password": "StrongPass1"},
    ).json()["data"]["access_token"]
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # 7. User B views the shared project
    view_b = client.get(f"/api/projects/{project_id}", headers=headers_b)
    assert view_b.status_code == 200
    assert view_b.json()["data"]["member_count"] == 2
    assert view_b.json()["data"]["is_owner"] is False

    # 8. User B creates an unassigned draft task
    draft_task = client.post(
        f"/api/projects/{project_id}/tasks",
        json={"title": "E2E Task", "description": "", "priority": "High"},
        headers=headers_b,
    )
    assert draft_task.status_code == 201
    task_id = draft_task.json()["data"]["id"]

    # Attempting to complete without assignee fails Policy 7
    assert (
        client.patch(
            f"/api/tasks/{task_id}",
            json={"status": "Completed"},
            headers=headers_b,
        ).status_code
        == 400
    )

    # 9 & 10. User B assigns task to User B and updates description & status
    updated = client.patch(
        f"/api/tasks/{task_id}",
        json={
            "assignee_id": user_b_id,
            "description": "Completed full-stack E2E verification",
            "status": "In Progress",
        },
        headers=headers_b,
    )
    assert updated.status_code == 200

    # Prohibited: User A (owner, but neither creator nor assignee) cannot update User B's task
    assert (
        client.patch(
            f"/api/tasks/{task_id}",
            json={"priority": "Low"},
            headers=headers_a,
        ).status_code
        == 403
    )

    # Prohibited: User A cannot delete an In Progress task (Policy 6)
    assert client.delete(f"/api/tasks/{task_id}", headers=headers_a).status_code == 403

    # 11. User B marks task as Completed after satisfying required conditions
    completed = client.patch(
        f"/api/tasks/{task_id}",
        json={"status": "Completed"},
        headers=headers_b,
    )
    assert completed.status_code == 200
    assert completed.json()["data"]["status"] == "Completed"

    # 12 & 13. User A verifies dashboard stats and owner operations
    stats_a = client.get("/api/dashboard/stats", headers=headers_a).json()["data"]
    assert stats_a["total_projects"] == 1
    assert stats_a["active_projects"] == 0
    assert stats_a["completed_tasks"] == 1

    # User A creates a Todo task and deletes it (Policy 6 allowed)
    owner_todo = client.post(
        f"/api/projects/{project_id}/tasks",
        json={"title": "Disposable Todo", "description": "Temp"},
        headers=headers_a,
    ).json()["data"]
    # 14. Prohibited: User B (non-owner) cannot delete Todo task or update project
    assert client.delete(f"/api/tasks/{owner_todo['id']}", headers=headers_b).status_code == 403
    assert (
        client.put(
            f"/api/projects/{project_id}",
            json={"name": "Hijack", "description": ""},
            headers=headers_b,
        ).status_code
        == 403
    )
    # User A (owner) deletes the Todo task and removes User B, then verifies logout revocation
    assert client.delete(f"/api/tasks/{owner_todo['id']}", headers=headers_a).status_code == 204
    assert client.delete(f"/api/projects/{project_id}/members/{user_b_id}", headers=headers_a).status_code == 204
    assert client.get(f"/api/projects/{project_id}", headers=headers_b).status_code == 403
    assert user_a_id != user_b_id
    assert client.post("/api/auth/logout", headers=headers_a).status_code == 200
    assert client.get("/api/auth/me", headers=headers_a).status_code == 401
