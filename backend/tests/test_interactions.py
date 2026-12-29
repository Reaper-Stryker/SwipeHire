from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.models.job import Job
from app import models  # noqa: F401
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.user import User


@pytest.fixture()
def interactions_env(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "upload_dir", str(tmp_path / "uploads"))
    engine = create_engine(f"sqlite:///{(tmp_path / 'interactions.sqlite3').as_posix()}")
    sessions = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    Base.metadata.create_all(engine)

    def override_db():
        db = sessions()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_db
    try:
        with TestClient(app) as client:
            yield client, sessions
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def _user(client, sessions, email):
    response = client.post("/api/v1/auth/register", json={
        "full_name": "Test User", "email": email, "password": "StrongPassword123!",
    })
    assert response.status_code == 201
    with sessions() as db:
        user = db.query(User).filter_by(email=email).one()
        user.is_admin = True
        db.commit()
    return {"Authorization": f"Bearer {response.json()['data']['access_token']}"}


def _job(client, headers, external_id="role-1", title="Python Engineer"):
    response = client.post("/api/v1/jobs/import", headers=headers, json={
        "source_name": "Interaction Test", "source_type": "manual",
        "jobs": [{"external_id": external_id, "title": title, "company": "Test Co",
                  "location": "Remote", "work_mode": "remote", "experience_level": "entry_level",
                  "required_skills": ["Python"], "apply_url": f"https://example.com/{external_id}"}],
    })
    assert response.status_code == 200
    listing = client.get("/api/v1/jobs", headers=headers).json()["data"]["items"]
    return next(item["id"] for item in listing if item["external_id"] == external_id)


def test_matching_swipes_and_tracker_are_user_scoped_and_persistent(interactions_env):
    client, sessions = interactions_env
    owner = _user(client, sessions, "owner@example.com")
    other = _user(client, sessions, "other@example.com")
    job_id = _job(client, owner)

    recommendations = client.get("/api/v1/matching/recommended?page=1&limit=1", headers=owner).json()["data"]
    assert recommendations["total"] == 1
    rec = recommendations["items"][0]
    assert rec["match_score"] == 0
    assert rec["reasons"]
    assert "education" in rec["breakdown"]
    assert rec["breakdown"]["applicable_weight_total"] == 0
    profile_update = client.put("/api/v1/users/me", headers=owner, json={
        "skills": ["Python"], "preferred_roles": ["Engineer"],
        "preferred_locations": ["Remote"], "experience_level": "entry_level",
    })
    assert profile_update.status_code == 200
    personalized = client.get("/api/v1/matching/recommended", headers=owner).json()["data"]["items"][0]
    assert personalized["match_score"] > 0
    assert any("Python" in reason for reason in personalized["reasons"])

    right = client.post("/api/v1/swipes", headers=owner, json={"job_id": job_id, "direction": "right"})
    assert right.status_code == 201
    assert right.json()["data"]["direction"] == "right"
    # Repeated request is idempotent; a changed direction updates the existing row.
    repeated = client.post("/api/v1/swipes", headers=owner, json={"job_id": job_id, "direction": "right"})
    assert repeated.json()["data"]["swipe_id"] == right.json()["data"]["swipe_id"]
    updated = client.post("/api/v1/swipes", headers=owner, json={"job_id": job_id, "direction": "left"})
    assert updated.json()["data"]["direction"] == "left"
    assert client.get("/api/v1/swipes/summary", headers=owner).json()["data"] == {
        "like_count": 0, "pass_count": 1, "total_count": 1,
    }
    assert client.get("/api/v1/matching/recommended", headers=owner).json()["data"]["total"] == 0

    # A different account cannot inspect or remove the owner's swipe.
    assert client.delete(f"/api/v1/swipes/{job_id}", headers=other).json()["data"]["swipe_id"] is None
    assert client.get("/api/v1/swipes/summary", headers=other).json()["data"]["total_count"] == 0
    undone = client.delete(f"/api/v1/swipes/{job_id}", headers=owner)
    assert undone.status_code == 200
    assert client.get("/api/v1/matching/recommended", headers=owner).json()["data"]["total"] == 1

    created = client.post("/api/v1/applications", headers=owner, json={"job_id": job_id, "notes": "Follow up"})
    assert created.status_code == 201
    app_id = created.json()["data"]["id"]
    assert created.json()["data"]["status"] == "saved"
    assert created.json()["data"]["match_score"] == personalized["match_score"]
    assert created.json()["data"]["job"]["company"] == "Test Co"
    assert client.post("/api/v1/applications", headers=owner, json={"job_id": job_id}).status_code == 409
    assert client.patch(f"/api/v1/applications/{app_id}", headers=owner,
                        json={"status": "interviewing", "notes": "Panel next week"}).json()["data"]["status"] == "interviewing"
    assert client.patch(f"/api/v1/applications/{app_id}", headers=other, json={"status": "offer"}).status_code == 404
    listing = client.get("/api/v1/applications", headers=owner).json()["data"]
    assert listing["total"] == 1
    assert listing["items"][0]["notes"] == "Panel next week"
    assert listing["status_counts"]["interviewing"] == 1
    assert client.patch(f"/api/v1/applications/{app_id}", headers=owner,
                        json={"status": "interested"}).status_code == 422


def test_swipe_and_application_reject_missing_jobs_and_bad_swipe_contract(interactions_env):
    client, sessions = interactions_env
    headers = _user(client, sessions, "edge@example.com")
    missing = "00000000-0000-0000-0000-000000000001"
    assert client.post("/api/v1/swipes", headers=headers,
                       json={"job_id": missing, "direction": "right"}).status_code == 404
    assert client.post("/api/v1/swipes", headers=headers,
                       json={"job_id": missing, "action": "like"}).status_code == 422
    assert client.post("/api/v1/applications", headers=headers,
                       json={"job_id": missing}).status_code == 404



def test_resume_to_tracker_journey(interactions_env):
    import pymupdf

    client, sessions = interactions_env
    _user(client, sessions, "journey@example.com")
    login = client.post("/api/v1/auth/login", json={
        "email": "journey@example.com", "password": "StrongPassword123!",
    })
    headers = {"Authorization": f"Bearer {login.json()['data']['access_token']}"}
    assert client.put("/api/v1/users/me", headers=headers, json={
        "preferred_roles": ["Engineer"], "preferred_locations": ["Remote"],
    }).status_code == 200
    with pymupdf.open() as pdf:
        page = pdf.new_page()
        page.insert_text((72, 72), "Skills: Python, Docker\n3 years of experience building APIs")
        upload = client.post("/api/v1/resume/upload", headers=headers,
                             files={"file": ("resume.pdf", pdf.tobytes(), "application/pdf")})
    assert upload.status_code == 201
    parsed = client.get("/api/v1/resume/me/parsed", headers=headers).json()["data"]["parsed_data"]
    assert "Python" in parsed["skills"]
    first = _job(client, headers)
    second = _job(client, headers, "role-2", "Analyst")
    assert client.get("/api/v1/jobs?skill=Py").json()["data"]["total"] == 0
    assert client.get("/api/v1/jobs?skill=python").json()["data"]["total"] == 2
    feed = "/api/v1/matching/recommended?limit=1&page="
    top = client.get(feed + "1", headers=headers).json()["data"]
    assert top["total_pages"] == 2
    assert top["items"][0]["id"] == first
    assert top["items"][0]["breakdown"]["skills"]["matched"] == ["Python"]
    assert client.get(feed + "2", headers=headers).json()["data"]["items"][0]["id"] == second
    for job_id, direction in [(first, "right"), (second, "left")]:
        assert client.post("/api/v1/swipes", headers=headers, json={
            "job_id": job_id, "direction": direction,
        }).status_code == 201
    assert client.get(feed + "1", headers=headers).json()["data"]["total"] == 0
    assert client.delete(f"/api/v1/swipes/{second}", headers=headers).status_code == 200
    assert client.get(feed + "1", headers=headers).json()["data"]["items"][0]["id"] == second
    saved = client.post("/api/v1/applications", headers=headers, json={"job_id": first}).json()["data"]
    path = f"/api/v1/applications/{saved['id']}"
    assert client.patch(path, headers=headers, json={"status": "applied"}).status_code == 200
    assert client.patch(path, headers=headers, json={"notes": "Sent CV"}).status_code == 200
    tracker = client.get("/api/v1/applications", headers=headers).json()["data"]
    assert tracker["status_counts"]["applied"] == 1
    assert tracker["items"][0]["notes"] == "Sent CV"
    assert tracker["items"][0]["applied_at"]
    assert tracker["items"][0]["match_score"] == top["items"][0]["match_score"]


def test_closed_jobs_and_invalid_requests(interactions_env):
    from datetime import datetime, timezone

    client, sessions = interactions_env
    headers = _user(client, sessions, "closed@example.com")
    job_id = _job(client, headers)
    for field, value in [("expires_at", datetime(2020, 1, 1, tzinfo=timezone.utc)), ("is_active", False)]:
        with sessions() as db:
            job = db.query(Job).one()
            job.expires_at = None
            setattr(job, field, value)
            db.commit()
        assert client.get("/api/v1/matching/recommended", headers=headers).json()["data"]["total"] == 0
        assert client.post("/api/v1/swipes", headers=headers,
                           json={"job_id": job_id, "direction": "left"}).status_code == 422
        assert client.post("/api/v1/applications", headers=headers, json={"job_id": job_id}).status_code == 422
    assert client.delete("/api/v1/swipes/invalid", headers=headers).status_code == 422
    assert client.patch("/api/v1/applications/invalid", headers=headers, json={"notes": ""}).status_code == 422
    assert client.get("/api/v1/matching/recommended?page=0", headers=headers).status_code == 422
    assert client.get("/api/v1/swipes").status_code == 401
