"""Export all ORM models so Alembic autogenerate can discover them."""

from app.models.interaction import Application, SwipeAction
from app.models.job import Job, JobSource
from app.models.user import Resume, User, UserProfile

__all__ = [
    "User",
    "UserProfile",
    "Resume",
    "JobSource",
    "Job",
    "SwipeAction",
    "Application",
]
