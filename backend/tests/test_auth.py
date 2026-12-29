import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app import models  # noqa: F401
from app.core.security import create_access_token, hash_password, verify_password
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.user import User


@pytest.fixture()
def auth_client(tmp_path):
    """TestClient backed by an isolated temporary SQLite database."""
    db_file = tmp_path / "auth_test.sqlite3"
    engine = create_engine(
        f"sqlite:///{db_file.as_posix()}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def _override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client, TestingSessionLocal
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def _register(client: TestClient, email="alex@example.com", password="StrongPassword123!"):
    return client.post(
        "/api/v1/auth/register",
        json={"full_name": "Alex Rivera", "email": email, "password": password},
    )


def test_password_hashing_and_verification():
    raw = "StrongPassword123!"
    hashed_1 = hash_password(raw)
    hashed_2 = hash_password(raw)
    assert hashed_1 != raw
    assert hashed_1 != hashed_2  # random salt per hash
    assert verify_password(raw, hashed_1) is True
    assert verify_password("WrongPassword!", hashed_1) is False
    assert verify_password("a" * 73, hashed_1) is False
    with pytest.raises(ValueError):
        hash_password("a" * 73)


def test_register_success_stores_hashed_password(auth_client):
    client, SessionLocal = auth_client
    res = _register(client, email="Alex@Example.com")
    assert res.status_code == 201
    body = res.json()
    assert body["success"] is True
    data = body["data"]
    assert data["email"] == "alex@example.com"
    assert data["token_type"] == "bearer"
    assert data["access_token"]

    with SessionLocal() as db:
        user = db.execute(
            select(User).where(User.email == "alex@example.com")
        ).scalar_one()
        assert user.hashed_password != "StrongPassword123!"
        assert verify_password("StrongPassword123!", user.hashed_password)
        assert user.profile is not None


def test_register_duplicate_email_returns_409(auth_client):
    client, _ = auth_client
    assert _register(client, email="dup@example.com").status_code == 201
    res = _register(client, email="DUP@example.com")
    assert res.status_code == 409
    assert res.json()["success"] is False


def test_register_invalid_inputs_return_422(auth_client):
    client, _ = auth_client
    res_bad_email = client.post(
        "/api/v1/auth/register",
        json={"full_name": "Alex", "email": "not-an-email", "password": "StrongPassword1!"},
    )
    assert res_bad_email.status_code == 422

    res_short_pw = client.post(
        "/api/v1/auth/register",
        json={"full_name": "Alex", "email": "a@example.com", "password": "short"},
    )
    assert res_short_pw.status_code == 422

    res_blank_name = client.post(
        "/api/v1/auth/register",
        json={"full_name": "   ", "email": "a@example.com", "password": "StrongPassword1!"},
    )
    assert res_blank_name.status_code == 422


def test_login_success_and_invalid_credentials(auth_client):
    client, _ = auth_client
    _register(client, email="login@example.com", password="CorrectPassword1!")

    ok = client.post(
        "/api/v1/auth/login",
        json={"email": "LOGIN@example.com", "password": "CorrectPassword1!"},
    )
    assert ok.status_code == 200
    body = ok.json()
    assert body["success"] is True
    assert body["data"]["token_type"] == "bearer"
    assert body["data"]["user"]["email"] == "login@example.com"

    wrong_pw = client.post(
        "/api/v1/auth/login",
        json={"email": "login@example.com", "password": "WrongPassword!"},
    )
    assert wrong_pw.status_code == 401

    unknown = client.post(
        "/api/v1/auth/login",
        json={"email": "missing@example.com", "password": "CorrectPassword1!"},
    )
    assert unknown.status_code == 401


def test_me_get_and_put_with_valid_token(auth_client):
    client, _ = auth_client
    token = _register(client).json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    me = client.get("/api/v1/users/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["data"]["email"] == "alex@example.com"

    updated = client.put(
        "/api/v1/users/me",
        headers=headers,
        json={
            "full_name": "Alex R.",
            "headline": "Backend Intern",
            "skills": ["Python", "FastAPI"],
        },
    )
    assert updated.status_code == 200
    data = updated.json()["data"]
    assert data["full_name"] == "Alex R."
    assert data["profile"]["headline"] == "Backend Intern"
    assert data["profile"]["skills"] == ["Python", "FastAPI"]


def test_invalid_missing_and_expired_tokens_rejected(auth_client):
    client, _ = auth_client
    # Missing token
    assert client.get("/api/v1/users/me").status_code == 401
    # Malformed token
    assert (
        client.get(
            "/api/v1/users/me",
            headers={"Authorization": "Bearer not-a-valid-jwt"},
        ).status_code
        == 401
    )
    # Expired token
    expired = create_access_token(subject=str(uuid.uuid4()), expires_minutes=-5)
    assert (
        client.get(
            "/api/v1/users/me",
            headers={"Authorization": f"Bearer {expired}"},
        ).status_code
        == 401
    )
    # Valid JWT signature for nonexistent user
    ghost = create_access_token(subject=str(uuid.uuid4()), expires_minutes=5)
    assert (
        client.get(
            "/api/v1/users/me",
            headers={"Authorization": f"Bearer {ghost}"},
        ).status_code
        == 401
    )


def test_inactive_user_cannot_login_or_use_token(auth_client):
    client, SessionLocal = auth_client
    reg = _register(client, email="inactive@example.com")
    token = reg.json()["data"]["access_token"]

    with SessionLocal() as db:
        user = db.execute(
            select(User).where(User.email == "inactive@example.com")
        ).scalar_one()
        user.is_active = False
        db.commit()

    assert (
        client.post(
            "/api/v1/auth/login",
            json={"email": "inactive@example.com", "password": "StrongPassword123!"},
        ).status_code
        == 403
    )
    assert (
        client.get(
            "/api/v1/users/me",
            headers={"Authorization": f"Bearer {token}"},
        ).status_code
        == 403
    )


def test_protected_placeholder_endpoints_enforce_auth(auth_client):
    client, _ = auth_client
    # Unauthenticated -> 401
    assert client.get("/api/v1/matching/recommendations").status_code == 401
    assert client.get("/api/v1/applications").status_code == 401
    assert (
        client.post(
            "/api/v1/swipes",
            json={"job_id": str(uuid.uuid4()), "direction": "right"},
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/api/v1/resume/upload",
            files={"file": ("resume.pdf", b"%PDF-1.4", "application/pdf")},
        ).status_code
        == 401
    )

    # Authenticated recommendation route is implemented and returns a valid empty feed.
    token = _register(client, email="authed@example.com").json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    assert (
        client.get("/api/v1/matching/recommendations", headers=headers).status_code
        == 200
    )
    assert client.get("/api/v1/applications", headers=headers).status_code == 200
    assert (
        client.post(
            "/api/v1/swipes",
            headers=headers,
            json={"job_id": str(uuid.uuid4()), "direction": "right"},
        ).status_code
        == 404
    )
    assert (
        client.post(
            "/api/v1/resume/upload",
            headers=headers,
            files={"file": ("resume.pdf", b"%PDF-1.4", "application/pdf")},
        ).status_code
        == 422
    )
