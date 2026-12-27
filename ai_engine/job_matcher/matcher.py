"""Resume-to-job matching pipeline (e.g., TF-IDF + cosine similarity)."""

from typing import Dict, List


def match_jobs(
    resume_text: str,
    user_skills: List[str],
    jobs: List[Dict],
) -> List[Dict]:
    """Placeholder for ranking jobs against a user's resume and skills."""
    raise NotImplementedError(
        "Implement job matching pipeline with scikit-learn in ai_engine/job_matcher."
    )
