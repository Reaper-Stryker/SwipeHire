from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class JobImportRequest(BaseModel):
    source_name: str = Field(..., min_length=1, max_length=120)
    source_type: Literal["api", "rss", "manual"] = "manual"
    base_url: Optional[str] = Field(default=None, max_length=512)
    attribution_text: Optional[str] = Field(default=None, max_length=255)
    deactivate_missing: bool = False
    jobs: List[Dict[str, Any]] = Field(..., min_length=1)
