from pathlib import Path

from fastapi.testclient import TestClient
import pymupdf
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import models  # noqa: F401
from app.config import settings
from app.database.base import Base
from app.database.session import get_db
from app.main import app


def _make_pdf_bytes(lines: list[str] | None = None) -> bytes:
    """Create a real in-memory PDF document using PyMuPDF."""
    doc = pymupdf.open()
    page = doc.new_page()
    if lines:
        y = 72
        for line in lines:
            page.insert_text((72, y), line, fontsize=11)
            y += 18
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


SAMPLE_RESUME_LINES = [
    "Alex Rivera",
    "Software Engineer with 3+ years of experience building web APIs.",
    "Skills",
    "Python, FastAPI, React, PostgreSQL, Docker, Git, SQLAlchemy",
    "Education",
    "B.Tech in Computer Science",
    "National Institute of Technology 2022",
    "Experience",
    "Backend Developer at Nova Tech 2022 - 2025",
    "Built REST APIs using FastAPI and PostgreSQL.",
    "Software Engineering Intern at Acme Corp 2021 - 2022",
]


@pytest.fixture()
def resume_client(tmp_path, monkeypatch):
    """TestClient with isolated SQLite DB and isolated upload directory."""
    db_file = tmp_path / "resume_test.sqlite3"
    upload_dir = tmp_path / "private_uploads"
    monkeypatch.setattr(settings, "upload_dir", str(upload_dir))
    monkeypatch.setattr(settings, "max_resume_size_mb", 1)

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
        with TestClient(app) as client:
            yield client, upload_dir
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def _auth_headers(client: TestClient, email: str = "alex@example.com") -> dict:
    res = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Alex Rivera",
            "email": email,
            "password": "StrongPassword123!",
        },
    )
    assert res.status_code == 201
    token = res.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_resume_endpoints_require_authentication(resume_client):
    client, _ = resume_client
    pdf = _make_pdf_bytes(SAMPLE_RESUME_LINES)
    assert (
        client.post(
            "/api/v1/resume/upload",
            files={"file": ("resume.pdf", pdf, "application/pdf")},
        ).status_code
        == 401
    )
    assert client.get("/api/v1/resume/me").status_code == 401
    assert client.get("/api/v1/resume/me/parsed").status_code == 401
    assert client.delete("/api/v1/resume/me").status_code == 401


def test_upload_and_parse_resume_success(resume_client):
    client, upload_dir = resume_client
    headers = _auth_headers(client)
    pdf = _make_pdf_bytes(SAMPLE_RESUME_LINES)

    res = client.post(
        "/api/v1/resume/upload",
        headers=headers,
        files={"file": ("../../malicious_resume.pdf", pdf, "application/pdf")},
    )
    assert res.status_code == 201
    body = res.json()
    assert body["success"] is True
    data = body["data"]
    assert data["is_ai_extracted"] is False
    assert data["extraction_method"] == "rule_based"
    assert data["file_name"] == "malicious_resume.pdf"
    assert data["file_size_bytes"] == len(pdf)

    # Confirm server generated a safe filename inside upload_dir (no path traversal)
    stored_files = list(upload_dir.glob("*.pdf"))
    assert len(stored_files) == 1
    assert stored_files[0].parent.resolve() == upload_dir.resolve()
    assert "malicious" not in stored_files[0].name

    parsed = data["parsed_data"]
    for expected_skill in ("Python", "FastAPI", "React", "PostgreSQL", "Docker"):
        assert expected_skill in parsed["skills"]
    assert parsed["years_of_experience"] == 3.0
    assert len(parsed["education"]) >= 1
    assert parsed["education"][0]["graduation_year"] == "2022"
    assert len(parsed["work_experience"]) >= 1
    assert len(parsed["internships"]) >= 1

    # GET /resume/me & GET /resume/me/parsed
    meta_res = client.get("/api/v1/resume/me", headers=headers)
    assert meta_res.status_code == 200
    assert meta_res.json()["data"]["file_name"] == "malicious_resume.pdf"

    parsed_res = client.get("/api/v1/resume/me/parsed", headers=headers)
    assert parsed_res.status_code == 200
    assert parsed_res.json()["data"]["is_ai_extracted"] is False
    assert parsed_res.json()["data"]["extraction_method"] == "rule_based"
    assert "FastAPI" in parsed_res.json()["data"]["extracted_text"]


def test_upload_rejects_invalid_extension_mime_and_signature(resume_client):
    client, _ = resume_client
    headers = _auth_headers(client)
    pdf = _make_pdf_bytes(SAMPLE_RESUME_LINES)

    # Non-.pdf extension
    r_ext = client.post(
        "/api/v1/resume/upload",
        headers=headers,
        files={"file": ("notes.txt", b"hello", "text/plain")},
    )
    assert r_ext.status_code == 400

    # Wrong MIME type with .pdf extension
    r_mime = client.post(
        "/api/v1/resume/upload",
        headers=headers,
        files={"file": ("resume.pdf", pdf, "text/plain")},
    )
    assert r_mime.status_code == 400

    # Fake PDF signature
    r_sig = client.post(
        "/api/v1/resume/upload",
        headers=headers,
        files={"file": ("fake.pdf", b"NOT-A-PDF-HEADER", "application/pdf")},
    )
    assert r_sig.status_code == 400


def test_upload_rejects_oversized_pdf(resume_client):
    client, _ = resume_client
    headers = _auth_headers(client)
    oversized = b"%PDF-1.4\n" + (b"0" * (1024 * 1024 + 100))

    res = client.post(
        "/api/v1/resume/upload",
        headers=headers,
        files={"file": ("big.pdf", oversized, "application/pdf")},
    )
    assert res.status_code == 413


def test_upload_rejects_empty_and_malformed_pdf(resume_client):
    client, upload_dir = resume_client
    headers = _auth_headers(client)

    # Blank PDF (no usable text / image-only equivalent)
    blank_pdf = _make_pdf_bytes(lines=None)
    r_empty = client.post(
        "/api/v1/resume/upload",
        headers=headers,
        files={"file": ("blank.pdf", blank_pdf, "application/pdf")},
    )
    assert r_empty.status_code == 422

    # Corrupted PDF body with valid %PDF- prefix
    r_bad = client.post(
        "/api/v1/resume/upload",
        headers=headers,
        files={"file": ("corrupt.pdf", b"%PDF-1.4\ngarbage-corrupted-bytes", "application/pdf")},
    )
    assert r_bad.status_code == 422

    # Rejected files must not be left behind on disk
    assert list(Path(upload_dir).glob("*.pdf")) == []


def test_resume_access_isolation_between_users(resume_client):
    client, _ = resume_client
    headers_a = _auth_headers(client, email="usera@example.com")
    headers_b = _auth_headers(client, email="userb@example.com")
    pdf = _make_pdf_bytes(SAMPLE_RESUME_LINES)

    assert (
        client.post(
            "/api/v1/resume/upload",
            headers=headers_a,
            files={"file": ("usera.pdf", pdf, "application/pdf")},
        ).status_code
        == 201
    )

    # User B cannot see or delete User A's resume
    assert client.get("/api/v1/resume/me", headers=headers_b).status_code == 404
    assert client.get("/api/v1/resume/me/parsed", headers=headers_b).status_code == 404
    assert client.delete("/api/v1/resume/me", headers=headers_b).status_code == 404

    # User A's resume is still intact
    assert client.get("/api/v1/resume/me", headers=headers_a).status_code == 200


def test_resume_replace_and_delete(resume_client):
    client, upload_dir = resume_client
    headers = _auth_headers(client)

    pdf_v1 = _make_pdf_bytes(["Alex Rivera", "Skills", "Python, SQL"])
    pdf_v2 = _make_pdf_bytes(["Alex Rivera", "Skills", "TypeScript, React, Docker"])

    r1 = client.post(
        "/api/v1/resume/upload",
        headers=headers,
        files={"file": ("v1.pdf", pdf_v1, "application/pdf")},
    )
    assert r1.status_code == 201
    assert len(list(upload_dir.glob("*.pdf"))) == 1

    # Replace with v2
    r2 = client.post(
        "/api/v1/resume/upload",
        headers=headers,
        files={"file": ("v2.pdf", pdf_v2, "application/pdf")},
    )
    assert r2.status_code == 201
    assert r2.json()["data"]["file_name"] == "v2.pdf"
    assert "React" in r2.json()["data"]["parsed_data"]["skills"]
    # Old file should be removed; only 1 file remains
    assert len(list(upload_dir.glob("*.pdf"))) == 1

    # Delete
    d = client.delete("/api/v1/resume/me", headers=headers)
    assert d.status_code == 200
    assert client.get("/api/v1/resume/me", headers=headers).status_code == 404
    assert list(upload_dir.glob("*.pdf")) == []


def test_full_profile_update(resume_client):
    client, _ = resume_client
    headers = _auth_headers(client)

    res = client.put(
        "/api/v1/users/me",
        headers=headers,
        json={
            "full_name": "Alex M. Rivera",
            "headline": "Full-Stack Developer",
            "location": "Remote",
            "experience_level": "entry_level",
            "preferred_roles": ["Software Engineer", "Backend Intern"],
            "preferred_locations": ["Remote", "Bengaluru"],
            "skills": ["Python", "React", "FastAPI"],
            "bio": "CS senior building AI-powered tools.",
        },
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert data["full_name"] == "Alex M. Rivera"
    assert data["profile"]["location"] == "Remote"
    assert data["profile"]["experience_level"] == "entry_level"
    assert data["profile"]["preferred_roles"] == ["Software Engineer", "Backend Intern"]
    assert data["profile"]["preferred_locations"] == ["Remote", "Bengaluru"]
    assert data["profile"]["skills"] == ["Python", "React", "FastAPI"]
    assert data["profile"]["bio"] == "CS senior building AI-powered tools."
