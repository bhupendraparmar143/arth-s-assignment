"""Phase 3 tests for user registration, login, JWT validation, and logout revocation."""

from datetime import timedelta
import uuid

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import create_access_token
from app.modules.auth.auth_repository import AuthRepository
from app.modules.users.user_repository import UserRepository


def _register_user(
    client: TestClient,
    name: str = "Alice Dev",
    email: str = "alice@example.com",
    password: str = "StrongPass1",
):
    return client.post(
        "/api/auth/register",
        json={"name": name, "email": email, "password": password},
    )


def test_register_success_and_never_exposes_password_hash(client: TestClient, db_session: Session) -> None:
    response = _register_user(client)
    assert response.status_code == 201
    body = response.json()
    assert body["success"] is True
    assert body["data"]["email"] == "alice@example.com"
    assert "password_hash" not in body["data"]
    assert "password" not in body["data"]

    stored_user = UserRepository.get_by_email(db_session, "alice@example.com")
    assert stored_user is not None
    assert stored_user.password_hash != "StrongPass1"


def test_register_duplicate_email_returns_409(client: TestClient) -> None:
    assert _register_user(client).status_code == 201
    dup = _register_user(client, email="ALICE@example.com")
    assert dup.status_code == 409
    assert dup.json()["error"]["code"] == "RESOURCE_CONFLICT"


def test_register_validation_rejects_weak_password_and_invalid_email(client: TestClient) -> None:
    weak = _register_user(client, password="weak")
    assert weak.status_code == 422

    no_digit = _register_user(client, password="NoDigitsHere")
    assert no_digit.status_code == 422

    bad_email = _register_user(client, email="not-an-email")
    assert bad_email.status_code == 422

    missing = client.post("/api/auth/register", json={"email": "a@b.com"})
    assert missing.status_code == 422


def test_login_success_and_invalid_credentials(client: TestClient) -> None:
    _register_user(client)

    ok = client.post(
        "/api/auth/login",
        json={"email": "alice@example.com", "password": "StrongPass1"},
    )
    assert ok.status_code == 200
    data = ok.json()["data"]
    assert data["token_type"] == "bearer"
    assert data["access_token"]
    assert data["user"]["email"] == "alice@example.com"
    assert "password_hash" not in data["user"]

    wrong_pw = client.post(
        "/api/auth/login",
        json={"email": "alice@example.com", "password": "WrongPassword1"},
    )
    assert wrong_pw.status_code == 401
    assert wrong_pw.json()["error"]["code"] == "AUTHENTICATION_FAILED"

    unknown_email = client.post(
        "/api/auth/login",
        json={"email": "nobody@example.com", "password": "StrongPass1"},
    )
    assert unknown_email.status_code == 401


def test_protected_endpoint_rejects_missing_invalid_and_expired_jwt(
    client: TestClient, db_session: Session
) -> None:
    assert client.get("/api/auth/me").status_code == 401

    invalid = client.get("/api/auth/me", headers={"Authorization": "Bearer not.a.valid.jwt"})
    assert invalid.status_code == 401

    _register_user(client)
    user = UserRepository.get_by_email(db_session, "alice@example.com")
    assert user is not None

    expired_token, _jti, _exp = create_access_token(
        user_id=user.id,
        expires_delta=timedelta(minutes=-5),
    )
    expired_resp = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {expired_token}"},
    )
    assert expired_resp.status_code == 401
    assert "expired" in expired_resp.json()["error"]["message"].lower()

    ghost_token, _jti2, _exp2 = create_access_token(user_id=uuid.uuid4())
    ghost_resp = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {ghost_token}"},
    )
    assert ghost_resp.status_code == 401


def test_logout_revokes_jti_and_blocks_subsequent_requests(
    client: TestClient, db_session: Session
) -> None:
    _register_user(client)
    login_resp = client.post(
        "/api/auth/login",
        json={"email": "alice@example.com", "password": "StrongPass1"},
    )
    token = login_resp.json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    me_before = client.get("/api/auth/me", headers=headers)
    assert me_before.status_code == 200

    logout_resp = client.post("/api/auth/logout", headers=headers)
    assert logout_resp.status_code == 200
    assert logout_resp.json()["success"] is True

    me_after = client.get("/api/auth/me", headers=headers)
    assert me_after.status_code == 401
    assert "revoked" in me_after.json()["error"]["message"].lower()

    # Verify token row stored only jti, not raw token
    from app.core.security import decode_access_token

    jti = decode_access_token(token)["jti"]
    assert AuthRepository.is_token_revoked(db_session, jti) is True
