"""Service layer bridge between FastAPI endpoints and ``ai_engine``.

No ML/NLP logic lives here. This service prepares plain data structures
from SQLAlchemy models and delegates scoring/parsing to ``ai_engine`` modules
inside the same Python process (no separate microservice required).
"""

from pathlib import Path
import sys
from typing import Dict, List, Optional

# Ensure the monorepo root is importable when uvicorn/pytest runs inside backend/
_REPO_ROOT = str(Path(__file__).resolve().parents[3])
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from ai_engine.interface import (  # noqa: E402
    JobCandidate,
    MatchingEngineProtocol,
    MatchResult,
    ResumeInput,
)


class MatchingService:
    """Placeholder orchestrator for resume-to-job matching.

    Inject a concrete ``MatchingEngineProtocol`` implementation once
    the AI/ML developer completes the ``ai_engine/job_matcher`` pipeline.
    """

    def __init__(self, engine: Optional[MatchingEngineProtocol] = None) -> None:
        self._engine = engine

    @property
    def is_engine_ready(self) -> bool:
        return self._engine is not None

    def get_recommendations(
        self,
        candidate: ResumeInput,
        jobs: List[JobCandidate],
        limit: int = 20,
    ) -> List[Dict]:
        """Return ranked match results as API-ready dictionaries."""
        if not jobs:
            return []

        if self._engine is None:
            raise NotImplementedError(
                "No AI matching engine is attached yet. Implement and wire "
                "ai_engine.job_matcher before calling get_recommendations()."
            )

        results: List[MatchResult] = self._engine.rank_jobs(
            candidate=candidate,
            jobs=jobs,
            limit=limit,
        )
        return [item.to_dict() for item in results[:limit]]
