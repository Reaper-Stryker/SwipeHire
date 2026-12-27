"""CLI command to promote an existing user to admin."""

import sys
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app.cli import promote_admin
from app.config import settings
from app.database.base import Base
from app.database.session import get_db, SessionLocal, init_db_engine
from app.main import app
from app.models.user import User


def _setup_db(db_file="promote_test.sqlite3"):
    """Set up a test SQLite database."""
    engine = create_engine(
        f"sqlite:///{db_file}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=engine
    )
    Base.metadata.create_all(bind=engine)
    return engine, TestingSessionLocal


def test_promote_admin_cli():
    """Test the promote-admin CLI command logic."""
    engine, TestingSessionLocal = _setup_db()
    
    with sessionmaker(bind=engine)() as db:
        # Test promoting a nonexistent user
        ok, msg = promote_admin(db, "nonexistent@example.com")
        assert ok is False, f"Expected False, got {ok}: {msg}"
        assert "No registered user" in msg, f"Expected 'No registered user' in message, got: {msg}"
        
        print("✓ Nonexistent user produces clear error")
    
    engine.dispose()
    import os
    if os.path.exists("promote_test.sqlite3"):
        os.remove("promote_test.sqlite3")
    
    print("✓ CLI promotion test passed!")


if __name__ == "__main__":
    test_promote_admin_cli()
