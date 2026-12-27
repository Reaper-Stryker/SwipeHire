from typing import Generator, Optional

from fastapi import HTTPException, status
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import settings

engine: Optional[Engine] = None
SessionLocal: Optional[sessionmaker] = None


def init_db_engine() -> None:
    """Initialize SQLAlchemy engine only when DATABASE_URL is configured."""
    global engine, SessionLocal

    if not settings.is_database_configured:
        engine = None
        SessionLocal = None
        return

    engine = create_engine(
        settings.database_url,
        pool_pre_ping=True,
        future=True,
    )
    SessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
        future=True,
    )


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
