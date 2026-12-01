"""Phase 3 tests for user profile endpoints and user search."""

from fastapi.testclient import TestClient


def _auth_headers(client: TestClient, name: str, email: str) -> dict[str, str]:
    client.post(
        "/api/auth/register",
        json={"name": name, "email": email, "password": "StrongPass1"},
    )
    resp = client.post(
        "/api/auth/login",
        json={"email": email, "password": "StrongPass1"},
    )
    token = resp.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_get_and_update_user_profile(client: TestClient) -> None:
    headers = _auth_headers(client, "Alice Initial", "alice@example.com")

    profile = client.get("/api/users/me", headers=headers)
    assert profile.status_code == 200
    assert profile.json()["data"]["name"] == "Alice Initial"
    assert "password_hash" not in profile.json()["data"]

    updated = client.patch("/api/users/me", json={"name": "Alice Updated"}, headers=headers)
    assert updated.status_code == 200
    assert updated.json()["data"]["name"] == "Alice Updated"


def test_search_users_requires_auth_and_returns_safe_fields(client: TestClient) -> None:
    assert client.get("/api/users").status_code == 401

    headers = _auth_headers(client, "Alice One", "alice@example.com")
    _auth_headers(client, "Bob Builder", "bob@example.com")

    resp = client.get("/api/users?search=bob", headers=headers)
    assert resp.status_code == 200
    results = resp.json()["data"]
    assert len(results) == 1
    assert results[0]["email"] == "bob@example.com"
    assert "password_hash" not in results[0]
