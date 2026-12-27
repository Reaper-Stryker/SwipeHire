from typing import Literal, Optional
from uuid import UUID

from pydantic import BaseModel


class SwipeCreateRequest(BaseModel):
    job_id: UUID
    direction: Literal["left", "right"]


class ApplicationUpdateRequest(BaseModel):
    status: Optional[
        Literal["saved", "applied", "interviewing", "offer", "rejected"]
    ] = None
    notes: Optional[str] = None
