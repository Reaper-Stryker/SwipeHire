import json

import pytest
from fastapi.testclient import TestClient

from ai_engine.interface import JobCandidate, MatchResult, ResumeInput
from app.config import _DEV_JWT_FALLBACK, Settings
from app.core.responses import error_response, success_response
from app.database.session import normalize_database_url
from app.main import app
from app.services.matching_service import MatchingService

client = TestClient(app)


def test_settings_cors_and_db_flag():
    s = Settings(
        cors_origins="http://localhost:5173, http://127.0.0.1:3000 ",
        database_url="",
    )
    assert s.cors_origins_list == [
        "http://localhost:5173",
        "http://127.0.0.1:3000",
    ]
    assert s.is_database_configured is False


def test_settings_production_rejects_empty_jwt_secret(monkeypatch):
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    monkeypatch.delenv("APP_ENV", raising=False)
    with pytest.raises(ValueError, match="JWT_SECRET_KEY"):
        Settings(_env_file=None, app_env="production", jwt_secret_key="")


def test_settings_production_rejects_dev_fallback_jwt_secret(monkeypatch):
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    monkeypatch.delenv("APP_ENV", raising=False)
    # Implicit default fallback when JWT_SECRET_KEY env var is absent
    with pytest.raises(ValueError, match="JWT_SECRET_KEY"):
        Settings(_env_file=None, app_env="production")
    # Explicit dev fallback secret
    with pytest.raises(ValueError, match="JWT_SECRET_KEY"):
        Settings(
            _env_file=None,
            app_env="production",
            jwt_secret_key=_DEV_JWT_FALLBACK,
        )


def test_settings_production_accepts_strong_jwt_secret(monkeypatch):
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    monkeypatch.delenv("APP_ENV", raising=False)
    prod = Settings(
        _env_file=None,
        app_env="production",
        jwt_secret_key="a-very-strong-random-production-secret-value-12345",
    )
    assert prod.app_env == "production"


def test_settings_development_allows_dev_fallback_with_warning(monkeypatch):
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    monkeypatch.delenv("APP_ENV", raising=False)
    with pytest.warns(UserWarning, match="development-only JWT_SECRET_KEY"):
        dev = Settings(_env_file=None, app_env="development")
    assert dev.app_env == "development"
    assert dev.jwt_secret_key == _DEV_JWT_FALLBACK


def test_normalize_database_url():
    assert (
        normalize_database_url("postgres://u:p@host:5432/db")
        == "postgresql+psycopg://u:p@host:5432/db"
    )
    assert (
        normalize_database_url("postgresql://u:p@host:5432/db")
        == "postgresql+psycopg://u:p@host:5432/db"
    )
    assert (
        normalize_database_url("postgresql+psycopg://u:p@host:5432/db")
        == "postgresql+psycopg://u:p@host:5432/db"
    )


def test_response_helpers():
    ok = success_response("All good", data={"count": 1}, status_code=201)
    assert ok.status_code == 201
    assert json.loads(ok.body) == {
        "success": True,
        "message": "All good",
        "data": {"count": 1},
    }

    err = error_response("Bad input", code="BAD_INPUT", status_code=400)
    assert err.status_code == 400
    assert json.loads(err.body) == {
        "success": False,
        "message": "Bad input",
        "error": {"code": "BAD_INPUT", "details": None},
    }


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["data"]["docs"] == "/docs"


def test_validation_error_envelope():
    from app.database.session import get_db

    # Ensure validation runs cleanly even when DATABASE_URL is not configured
    def _dummy_db():
        yield None

    app.dependency_overrides[get_db] = _dummy_db
    try:
        response = client.post("/api/v1/auth/register", json={})
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 422
    body = response.json()
    assert body["success"] is False
    assert body["error"]["code"] == "VALIDATION_ERROR"


def test_placeholder_and_protected_endpoints():
    # User-specific routes require Bearer JWT authentication
    assert client.get("/api/v1/users/me").status_code == 401
    assert client.get("/api/v1/matching/recommendations").status_code == 401
    assert client.get("/api/v1/applications").status_code == 401
    # Admin-only import endpoint rejects unauthenticated callers
    assert client.post("/api/v1/jobs/import", json={}).status_code == 401


class _FakeMatcher:
    def rank_jobs(self, candidate: ResumeInput, jobs, limit: int = 20):
        return [
            MatchResult(
                job_id=job.job_id,
                match_score=0.9,
                matched_skills=candidate.skills,
                missing_skills=[],
                explanation="Fake test match",
            )
            for job in jobs[:limit]
        ]


def test_matching_service_interface():
    unwired = MatchingService()
    assert unwired.is_engine_ready is False
    candidate = ResumeInput(user_id="u1", skills=["Python"])
    jobs = [JobCandidate(job_id="j1", title="Intern", company="Acme")]
    assert unwired.get_recommendations(candidate, []) == []
    with pytest.raises(NotImplementedError):
        unwired.get_recommendations(candidate, jobs)

    wired = MatchingService(engine=_FakeMatcher())
    assert wired.is_engine_ready is True
    recs = wired.get_recommendations(candidate, jobs)
    assert len(recs) == 1
    assert recs[0]["job_id"] == "j1"
    assert recs[0]["match_score"] == 0.9
