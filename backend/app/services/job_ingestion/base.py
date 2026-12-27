"""Shared schema, normalization, hashing, and adapter protocol for job ingestion."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import hashlib
import re
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

_WHITESPACE_RE = re.compile(r"\s+")
_HTML_TAG_RE = re.compile(r"<[^>]+>")

_JOB_TYPE_MAP = {
    "intern": "internship",
    "internship": "internship",
    "full-time": "full_time",
    "full time": "full_time",
    "full_time": "full_time",
    "fulltime": "full_time",
    "part-time": "part_time",
    "part time": "part_time",
    "part_time": "part_time",
    "contract": "contract",
    "freelance": "contract",
    "temporary": "temporary",
}

_WORK_MODE_MAP = {
    "remote": "remote",
    "wfh": "remote",
    "work from home": "remote",
    "hybrid": "hybrid",
    "onsite": "onsite",
    "on-site": "onsite",
    "on site": "onsite",
    "in-office": "onsite",
}

_EXPERIENCE_MAP = {
    "intern": "internship",
    "internship": "internship",
    "entry": "entry_level",
    "entry level": "entry_level",
    "entry-level": "entry_level",
    "entry_level": "entry_level",
    "fresher": "entry_level",
    "new grad": "entry_level",
    "junior": "junior",
    "mid": "mid",
    "mid-level": "mid",
    "mid level": "mid",
    "senior": "senior",
    "lead": "senior",
}


class JobNormalizationError(ValueError):
    """Raised when a raw job record is missing required fields or invalid."""


@dataclass(frozen=True)
class SourceConfig:
    name: str
    source_type: str = "manual"  # api | rss | manual
    base_url: Optional[str] = None
    attribution_text: Optional[str] = None


@dataclass(frozen=True)
class NormalizedJob:
    title: str
    company: str
    apply_url: str
    source_name: str
    content_hash: str
    external_id: Optional[str] = None
    description: Optional[str] = None
    required_skills: List[str] = field(default_factory=list)
    location: Optional[str] = None
    job_type: Optional[str] = None
    experience_level: Optional[str] = None
    work_mode: Optional[str] = None
    is_remote: bool = False
    salary_range: Optional[str] = None
    source_url: Optional[str] = None
    posted_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    is_active: bool = True


@dataclass
class SourceSyncResult:
    source_name: str
    source_type: str
    status: str  # success | partial | failed
    created: int = 0
    updated: int = 0
    skipped: int = 0
    invalid: int = 0
    deactivated: int = 0
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "source_name": self.source_name,
            "source_type": self.source_type,
            "status": self.status,
            "created": self.created,
            "updated": self.updated,
            "skipped": self.skipped,
            "invalid": self.invalid,
            "deactivated": self.deactivated,
            "errors": self.errors,
        }


class JobSourceAdapter(ABC):
    """Common interface for all permitted job-source adapters."""

    source: SourceConfig

    @abstractmethod
    def fetch_jobs(self) -> List[Dict[str, Any]]:
        """Return raw job dictionaries from this source."""


def _clean_text(value: Any, *, max_len: Optional[int] = None) -> Optional[str]:
    if value is None:
        return None
    text = _HTML_TAG_RE.sub(" ", str(value))
    text = _WHITESPACE_RE.sub(" ", text).strip()
    if not text:
        return None
    return text[:max_len] if max_len else text


def _validate_url(value: Any, field_name: str, *, required: bool = False) -> Optional[str]:
    cleaned = _clean_text(value, max_len=1024)
    if not cleaned:
        if required:
            raise JobNormalizationError(f"Missing required URL field '{field_name}'.")
        return None
    parsed = urlparse(cleaned)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise JobNormalizationError(
            f"Invalid URL for '{field_name}': must start with http:// or https://."
        )
    return cleaned


def _parse_datetime(value: Any) -> Optional[datetime]:
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    raw = str(value).strip()
    if not raw:
        return None
    # Try ISO 8601 first
    try:
        iso = raw.replace("Z", "+00:00")
        dt = datetime.fromisoformat(iso)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        pass
    # Try RFC 2822 (common in RSS feeds)
    try:
        dt = parsedate_to_datetime(raw)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def _normalize_skills(raw_skills: Any) -> List[str]:
    if not raw_skills:
        return []
    if isinstance(raw_skills, str):
        items = [s.strip() for s in raw_skills.split(",")]
    elif isinstance(raw_skills, list):
        items = [str(s).strip() for s in raw_skills if s is not None]
    else:
        return []

    seen = set()
    result: List[str] = []
    for item in items:
        cleaned = _WHITESPACE_RE.sub(" ", item).strip()
        if not cleaned:
            continue
        key = cleaned.lower()
        if key not in seen:
            seen.add(key)
            result.append(cleaned)
    return result


def compute_content_hash(
    *,
    title: str,
    company: str,
    location: Optional[str],
    job_type: Optional[str],
    apply_url: str,
) -> str:
    """Deterministic SHA-256 fingerprint for deduplication across repeated imports."""
    parts = [
        title.strip().lower(),
        company.strip().lower(),
        (location or "").strip().lower(),
        (job_type or "").strip().lower(),
        apply_url.strip().lower(),
    ]
    digest_input = "|".join(parts).encode("utf-8")
    return hashlib.sha256(digest_input).hexdigest()


def normalize_job_record(raw: Dict[str, Any], source_name: str) -> NormalizedJob:
    """Normalize a raw dict from any adapter into a validated ``NormalizedJob``."""
    if not isinstance(raw, dict):
        raise JobNormalizationError("Job record must be an object.")

    title = _clean_text(raw.get("title"), max_len=255)
    if not title:
        raise JobNormalizationError("Missing required field 'title'.")

    company = _clean_text(raw.get("company"), max_len=255)
    if not company:
        raise JobNormalizationError("Missing required field 'company'.")

    apply_url = _validate_url(
        raw.get("apply_url") or raw.get("url") or raw.get("link"),
        "apply_url",
        required=True,
    )
    source_url = _validate_url(raw.get("source_url") or raw.get("link"), "source_url")
    location = _clean_text(raw.get("location"), max_len=255)
    description = _clean_text(raw.get("description"))
    salary_range = _clean_text(raw.get("salary_range") or raw.get("salary"), max_len=120)
    external_id = _clean_text(raw.get("external_id") or raw.get("id"), max_len=255)

    raw_job_type = (_clean_text(raw.get("job_type") or raw.get("employment_type")) or "").lower()
    job_type = _JOB_TYPE_MAP.get(raw_job_type, raw_job_type or None)

    raw_exp = (_clean_text(raw.get("experience_level")) or "").lower()
    experience_level = _EXPERIENCE_MAP.get(raw_exp, raw_exp or None)

    raw_work_mode = (_clean_text(raw.get("work_mode")) or "").lower()
    work_mode = _WORK_MODE_MAP.get(raw_work_mode, raw_work_mode or None)
    is_remote_flag = bool(raw.get("is_remote", False))

    if work_mode == "remote":
        is_remote_flag = True
    elif is_remote_flag and not work_mode:
        work_mode = "remote"
    elif location and "remote" in location.lower() and not work_mode:
        work_mode = "remote"
        is_remote_flag = True

    posted_at = _parse_datetime(raw.get("posted_at") or raw.get("pub_date"))
    expires_at = _parse_datetime(raw.get("expires_at"))

    is_active = bool(raw.get("is_active", True))
    if expires_at is not None and expires_at <= datetime.now(timezone.utc):
        is_active = False

    content_hash = compute_content_hash(
        title=title,
        company=company,
        location=location,
        job_type=job_type,
        apply_url=apply_url,  # type: ignore[arg-type]
    )

    return NormalizedJob(
        title=title,
        company=company,
        apply_url=apply_url,  # type: ignore[arg-type]
        source_name=_clean_text(raw.get("source_name"), max_len=120) or source_name,
        content_hash=content_hash,
        external_id=external_id,
        description=description,
        required_skills=_normalize_skills(raw.get("required_skills") or raw.get("skills")),
        location=location,
        job_type=job_type,
        experience_level=experience_level,
        work_mode=work_mode,
        is_remote=is_remote_flag,
        salary_range=salary_range,
        source_url=source_url,
        posted_at=posted_at,
        expires_at=expires_at,
        is_active=is_active,
    )
