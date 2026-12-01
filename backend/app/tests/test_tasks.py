"""Phase 7 tests for Task CRUD APIs, assignment validation, and PBAC Policies 4-7."""

import uuid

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


def _setup_project_with_members(client: TestClient):
    owner_id, owner_headers = _register_and_login(client, "Alice Owner", "alice@example.com")
    bob_id, bob_headers = _register_and_login(client, "Bob Member", "bob@example.com")
    carol_id, carol_headers = _register_and_login(client, "Carol Member", "carol@example.com")
    outsider_id, outsider_headers = _register_and_login(client, "Dan Outsider", "dan@example.com")

    proj = client.post(
        "/api/projects",
        json={"name": "ARTH Tasks", "description": "Task workflow"},
        headers=owner_headers,
    ).json()["data"]
    pid = proj["id"]

    client.post(f"/api/projects/{pid}/members", json={"user_id": bob_id}, headers=owner_headers)
    client.post(f"/api/projects/{pid}/members", json={"user_id": carol_id}, headers=owner_headers)

    return {
        "project_id": pid,
        "owner": (owner_id, owner_headers),
        "bob": (bob_id, bob_headers),
        "carol": (carol_id, carol_headers),
        "outsider": (outsider_id, outsider_headers),
    }


def test_task_endpoints_require_auth(client: TestClient) -> None:
    pid = str(uuid.uuid4())
    tid = str(uuid.uuid4())
    assert client.post(f"/api/projects/{pid}/tasks", json={"title": "X"}).status_code == 401
    assert client.get(f"/api/projects/{pid}/tasks").status_code == 401
    assert client.get(f"/api/tasks/{tid}").status_code == 401
    assert client.patch(f"/api/tasks/{tid}", json={"title": "Y"}).status_code == 401
    assert client.delete(f"/api/tasks/{tid}").status_code == 401


def test_create_and_view_tasks_enforce_membership_and_assignee_rules(client: TestClient) -> None:
    ctx = _setup_project_with_members(client)
    pid = ctx["project_id"]
    bob_id, bob_headers = ctx["bob"]
    outsider_id, outsider_headers = ctx["outsider"]

    # Non-member cannot create task (Policy 4)
    denied = client.post(
        f"/api/projects/{pid}/tasks",
        json={"title": "Sneaky task", "description": "Nope"},
        headers=outsider_headers,
    )
    assert denied.status_code == 403

    # Cannot assign task to non-member
    bad_assignee = client.post(
        f"/api/projects/{pid}/tasks",
        json={
            "title": "Bad assignee",
            "description": "Outsider cannot be assigned",
            "assignee_id": outsider_id,
            "priority": "High",
        },
        headers=bob_headers,
    )
    assert bad_assignee.status_code == 400

    # Member creates task assigned to self with due_date
    created = client.post(
        f"/api/projects/{pid}/tasks",
        json={
            "title": "Build Task API",
            "description": "Implement endpoints and policies",
            "assignee_id": bob_id,
            "priority": "High",
            "due_date": "2026-12-31T18:00:00Z",
        },
        headers=bob_headers,
    )
    assert created.status_code == 201
    task = created.json()["data"]
    assert task["status"] == "Todo"
    assert task["priority"] == "High"
    assert task["created_by"] == bob_id
    assert task["assignee_id"] == bob_id

    # Project member can list & view; outsider is denied 403
    assert len(client.get(f"/api/projects/{pid}/tasks", headers=bob_headers).json()["data"]) == 1
    assert client.get(f"/api/projects/{pid}/tasks", headers=outsider_headers).status_code == 403
    assert client.get(f"/api/tasks/{task['id']}", headers=bob_headers).status_code == 200
    assert client.get(f"/api/tasks/{task['id']}", headers=outsider_headers).status_code == 403


def test_task_update_policy_5_and_reassignment_protection(client: TestClient) -> None:
    ctx = _setup_project_with_members(client)
    pid = ctx["project_id"]
    owner_id, owner_headers = ctx["owner"]
    bob_id, bob_headers = ctx["bob"]
    carol_id, carol_headers = ctx["carol"]

    # Bob creates a task assigned to Carol
    task = client.post(
        f"/api/projects/{pid}/tasks",
        json={"title": "Auth flow", "description": "Initial", "assignee_id": carol_id},
        headers=bob_headers,
    ).json()["data"]
    tid = task["id"]

    # Project owner who is neither creator nor assignee is denied (403)
    assert (
        client.patch(f"/api/tasks/{tid}", json={"priority": "High"}, headers=owner_headers).status_code
        == 403
    )

    # Bob (creator) can update
    assert (
        client.patch(f"/api/tasks/{tid}", json={"priority": "High"}, headers=bob_headers).status_code
        == 200
    )

    # Carol (current assignee) updates and reassigns task to Owner
    reassigned = client.patch(
        f"/api/tasks/{tid}",
        json={"assignee_id": owner_id, "status": "In Progress"},
        headers=carol_headers,
    )
    assert reassigned.status_code == 200
    assert reassigned.json()["data"]["assignee_id"] == owner_id

    # Carol is no longer assignee or creator -> next update is denied (403)
    assert (
        client.patch(f"/api/tasks/{tid}", json={"title": "After loss"}, headers=carol_headers).status_code
        == 403
    )

    # Owner (now assignee) can update
    assert (
        client.put(
            f"/api/tasks/{tid}",
            json={
                "title": "Auth flow updated",
                "description": "Done by new assignee",
                "assignee_id": owner_id,
                "priority": "Medium",
                "status": "In Progress",
            },
            headers=owner_headers,
        ).status_code
        == 200
    )


def test_task_completion_policy_7_only_evaluated_on_transition_to_completed(client: TestClient) -> None:
    ctx = _setup_project_with_members(client)
    pid = ctx["project_id"]
    bob_id, bob_headers = ctx["bob"]

    # Create task without assignee and empty description
    task = client.post(
        f"/api/projects/{pid}/tasks",
        json={"title": "Draft task", "description": ""},
        headers=bob_headers,
    ).json()["data"]
    tid = task["id"]

    # Non-completion updates (moving to In Progress) succeed without requiring assignee/description
    prog = client.patch(
        f"/api/tasks/{tid}",
        json={"status": "In Progress", "priority": "High"},
        headers=bob_headers,
    )
    assert prog.status_code == 200

    # Transitioning to Completed without assignee fails (400)
    no_assignee = client.patch(
        f"/api/tasks/{tid}",
        json={"status": "Completed", "description": "Finished work"},
        headers=bob_headers,
    )
    assert no_assignee.status_code == 400
    assert "assigned project member" in no_assignee.json()["error"]["message"]

    # Transitioning to Completed with assignee but empty description fails (400)
    no_desc = client.patch(
        f"/api/tasks/{tid}",
        json={"status": "Completed", "assignee_id": bob_id, "description": "   "},
        headers=bob_headers,
    )
    assert no_desc.status_code == 400
    assert "non-empty description" in no_desc.json()["error"]["message"]

    # Transitioning to Completed with assignee and description succeeds (200)
    completed = client.patch(
        f"/api/tasks/{tid}",
        json={"status": "Completed", "assignee_id": bob_id, "description": "Implemented and tested"},
        headers=bob_headers,
    )
    assert completed.status_code == 200
    assert completed.json()["data"]["status"] == "Completed"


def test_task_delete_policy_6_requires_todo_and_project_owner(client: TestClient) -> None:
    ctx = _setup_project_with_members(client)
    pid = ctx["project_id"]
    _owner_id, owner_headers = ctx["owner"]
    bob_id, bob_headers = ctx["bob"]

    todo_task = client.post(
        f"/api/projects/{pid}/tasks",
        json={"title": "Delete me", "description": "Todo task", "assignee_id": bob_id},
        headers=bob_headers,
    ).json()["data"]
    in_prog_task = client.post(
        f"/api/projects/{pid}/tasks",
        json={"title": "Working", "description": "Active task", "assignee_id": bob_id},
        headers=bob_headers,
    ).json()["data"]
    client.patch(
        f"/api/tasks/{in_prog_task['id']}",
        json={"status": "In Progress"},
        headers=bob_headers,
    )

    # Creator/assignee (non-owner) cannot delete Todo task
    assert client.delete(f"/api/tasks/{todo_task['id']}", headers=bob_headers).status_code == 403

    # Project owner cannot delete In Progress task
    assert client.delete(f"/api/tasks/{in_prog_task['id']}", headers=owner_headers).status_code == 403

    # Project owner CAN delete Todo task
    assert client.delete(f"/api/tasks/{todo_task['id']}", headers=owner_headers).status_code == 204
    assert client.get(f"/api/tasks/{todo_task['id']}", headers=owner_headers).status_code == 404


def test_task_search_filters_sorting_pagination_and_visibility_isolation(
    client: TestClient,
) -> None:
    ctx = _setup_project_with_members(client)
    pid_shared = ctx["project_id"]
    _owner_id, owner_headers = ctx["owner"]
    bob_id, bob_headers = ctx["bob"]
    _outsider_id, outsider_headers = ctx["outsider"]

    # Create a second private project owned by Outsider (Dan) with matching keywords
    pid_private = client.post(
        "/api/projects",
        json={"name": "Secret Project", "description": "Hidden"},
        headers=outsider_headers,
    ).json()["data"]["id"]
    client.post(
        f"/api/projects/{pid_private}/tasks",
        json={
            "title": "Authentication secret leak check",
            "description": "Should never be visible to Bob",
            "priority": "High",
        },
        headers=outsider_headers,
    )

    # Create 4 tasks in shared project
    t1 = client.post(
        f"/api/projects/{pid_shared}/tasks",
        json={
            "title": "Implement JWT authentication",
            "description": "Token validation",
            "assignee_id": bob_id,
            "priority": "High",
            "due_date": "2026-12-10T00:00:00Z",
        },
        headers=owner_headers,
    ).json()["data"]
    t2 = client.post(
        f"/api/projects/{pid_shared}/tasks",
        json={
            "title": "Write PBAC docs",
            "description": "Document authentication and authorization",
            "assignee_id": bob_id,
            "priority": "Low",
            "due_date": "2026-12-20T00:00:00Z",
        },
        headers=bob_headers,
    ).json()["data"]
    t3 = client.post(
        f"/api/projects/{pid_shared}/tasks",
        json={
            "title": "Design UI board",
            "description": "Kanban columns",
            "priority": "Medium",
        },
        headers=owner_headers,
    ).json()["data"]
    t4 = client.post(
        f"/api/projects/{pid_shared}/tasks",
        json={
            "title": "Fix authentication bug",
            "description": "Handle expired JWT",
            "assignee_id": bob_id,
            "priority": "High",
        },
        headers=bob_headers,
    ).json()["data"]
    client.patch(f"/api/tasks/{t4['id']}", json={"status": "In Progress"}, headers=bob_headers)
    client.patch(f"/api/tasks/{t2['id']}", json={"status": "Completed"}, headers=bob_headers)

    # Unauthenticated request returns 401
    assert client.get("/api/tasks").status_code == 401

    # Search by keyword matches title and description, strictly excluding Outsider's project
    search_resp = client.get("/api/tasks?search=authentication", headers=bob_headers)
    assert search_resp.status_code == 200
    search_data = search_resp.json()["data"]
    assert search_data["total"] == 3
    returned_ids = {item["id"] for item in search_data["items"]}
    assert returned_ids == {t1["id"], t2["id"], t4["id"]}

    # Combined filters: search + status + priority + project_id
    combo = client.get(
        f"/api/tasks?search=authentication&status=Todo&priority=High&project_id={pid_shared}",
        headers=bob_headers,
    ).json()["data"]
    assert combo["total"] == 1
    assert combo["items"][0]["id"] == t1["id"]

    # Assigned to me filter
    mine = client.get("/api/tasks?assigned_to_me=true", headers=bob_headers).json()["data"]
    assert mine["total"] == 3
    assert t3["id"] not in {item["id"] for item in mine["items"]}

    # Pagination metadata across pages
    page1 = client.get("/api/tasks?page=1&limit=2&sort_by=priority&sort_order=desc", headers=bob_headers).json()["data"]
    assert page1["total"] == 4
    assert page1["total_pages"] == 2
    assert page1["page"] == 1
    assert page1["limit"] == 2
    assert len(page1["items"]) == 2
    assert all(item["priority"] == "High" for item in page1["items"])

    page2 = client.get("/api/tasks?page=2&limit=2&sort_by=priority&sort_order=desc", headers=bob_headers).json()["data"]
    assert len(page2["items"]) == 2
    assert [item["priority"] for item in page2["items"]] == ["Medium", "Low"]

    # Invalid query params return 422
    assert client.get("/api/tasks?page=0", headers=bob_headers).status_code == 422
    assert client.get("/api/tasks?limit=200", headers=bob_headers).status_code == 422
    assert client.get("/api/tasks?status=Unknown", headers=bob_headers).status_code == 422
    assert client.get("/api/tasks?priority=Urgent", headers=bob_headers).status_code == 422

