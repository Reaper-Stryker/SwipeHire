from typing import Literal, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class SwipeCreateRequest(BaseModel):
    job_id: UUID
    direction: Literal["left", "right"]

    model_config = ConfigDict(extra="forbid")


class ApplicationCreateRequest(BaseModel):
    job_id: UUID
    status: Literal["saved", "applied", "interviewing", "offer", "rejected"] = "saved"
    notes: Optional[str] = Field(default=None, max_length=5000)

    model_config = ConfigDict(extra="forbid")


class ApplicationUpdateRequest(BaseModel):
    status: Optional[
        Literal["saved", "applied", "interviewing", "offer", "rejected"]
    ] = None
    notes: Optional[str] = Field(default=None, max_length=5000)

    model_config = ConfigDict(extra="forbid")
