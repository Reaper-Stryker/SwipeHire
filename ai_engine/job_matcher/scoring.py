"""Compatibility score calculation between a user profile and a job."""

from typing import List, Tuple


def calculate_compatibility_score(
    user_skills: List[str],
    required_skills: List[str],
    text_similarity: float = 0.0,
) -> Tuple[float, List[str], List[str]]:
    """Placeholder returning (score, matched_skills, missing_skills)."""
    raise NotImplementedError(
        "Implement weighted compatibility score formula in ai_engine/job_matcher."
    )
