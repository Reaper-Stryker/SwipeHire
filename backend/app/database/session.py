from typing import Generator, Optional

from fastapi import HTTPException, status
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import settings

engine: Optional[Engine] = None
SessionLocal: Optional[sessionmaker] = None


def normalize_database_url(url: str) -> str:
    """Normalize common PostgreSQL URL prefixes for SQLAlchemy + psycopg 3.

    Supabase and some hosts provide ``postgres://`` or ``postgresql://`` URLs,
    which should use the ``postgresql+psycopg://`` dialect with psycopg 3.
    """
    cleaned = url.strip()
    if cleaned.startswith("postgres://"):
        return cleaned.replace("postgres://", "postgresql+psycopg://", 1)
    if cleaned.startswith("postgresql://"):
        return cleaned.replace("postgresql://", "postgresql+psycopg://", 1)
    return cleaned


def init_db_engine() -> None:
    """Initialize SQLAlchemy engine only when DATABASE_URL is configured."""
    global engine, SessionLocal

    if not settings.is_database_configured:
        engine = None
        SessionLocal = None
        return

    engine = create_engine(
        normalize_database_url(settings.database_url),
        pool_pre_ping=True,
        future=True,
    )
    SessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
        future=True,
    )


def check_database_connection() -> bool:
    """Return True if the configured database responds to a lightweight SELECT 1."""
    if engine is None:
        return False
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


init_db_engine()


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency yielding a database session.

    Raises 503 if DATABASE_URL has not been configured yet so the rest of the
    API skeleton can run without a live PostgreSQL instance.
    """
    if SessionLocal is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Database is not configured. Set DATABASE_URL in backend/.env "
                "and restart the server."
            ),
        )

    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
