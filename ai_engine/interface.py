"""Shared interface contract between SwipeHire backend and ``ai_engine``.

This module defines pure-Python data structures (using only stdlib) so the
FastAPI backend can import the contract without installing heavy ML packages
(scikit-learn, spaCy, PyMuPDF). All ML logic stays inside ``ai_engine/``.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Protocol


@dataclass(frozen=True)
class ResumeInput:
    """Normalized user resume & profile signals sent into the matching engine."""

    user_id: str
    resume_text: str = ""
    skills: List[str] = field(default_factory=list)
    preferred_roles: List[str] = field(default_factory=list)
    preferred_locations: List[str] = field(default_factory=list)
    experience_level: Optional[str] = None


@dataclass(frozen=True)
class JobCandidate:
    """Normalized job listing candidate evaluated by the matching engine."""

    job_id: str
    title: str
    company: str
    description: str = ""
    required_skills: List[str] = field(default_factory=list)
    location: Optional[str] = None
    job_type: Optional[str] = None
    is_remote: bool = False


@dataclass(frozen=True)
class MatchResult:
    """Scored recommendation output returned by the matching engine."""

    job_id: str
    match_score: float  # Normalized range: 0.0 to 1.0
    matched_skills: List[str] = field(default_factory=list)
    missing_skills: List[str] = field(default_factory=list)
    explanation: Optional[str] = None

    def to_dict(self) -> Dict:
        return {
            "job_id": self.job_id,
            "match_score": self.match_score,
            "matched_skills": self.matched_skills,
            "missing_skills": self.missing_skills,
            "explanation": self.explanation,
        }


class MatchingEngineProtocol(Protocol):
    """Contract any concrete ``ai_engine`` matcher must satisfy."""

    def rank_jobs(
        self,
        candidate: ResumeInput,
        jobs: List[JobCandidate],
        limit: int = 20,
    ) -> List[MatchResult]:
        ...
