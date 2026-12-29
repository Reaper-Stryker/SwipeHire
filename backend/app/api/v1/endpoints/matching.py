from dataclasses import asdict

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.responses import success_response
from app.database.session import get_db
from app.models.user import User
from app.repositories.job_repository import eligible_jobs, serialize_job
from app.services.matching import job_matcher

router = APIRouter()


@router.get("/recommended", summary="Get deterministic job recommendations for current user")
@router.get("/recommendations", include_in_schema=False)
def get_recommended_jobs(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=12, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    score = job_matcher(db, current_user)
    ranked = [(job, score(job)) for job in eligible_jobs(db, current_user.id)]
    ranked.sort(key=lambda pair: (-pair[1].match_score, -pair[1].applicable_weight_total,
                                  pair[0].title.casefold(), pair[1].job_id))
    total = len(ranked)
    start = (page - 1) * limit
    items = []
    for job, result in ranked[start:start + limit]:
        items.append({
            **serialize_job(job),
            "match_score": result.match_score,
            "match_category": result.match_category,
            "reasons": result.reasons,
            "breakdown": {**asdict(result.breakdown), "applicable_weight_total": result.applicable_weight_total},
        })
    return success_response(
        message="Job recommendations retrieved successfully",
        data={"items": items, "page": page, "limit": limit,
              "total": total, "total_pages": max(1, (total + limit - 1) // limit)},
    )
