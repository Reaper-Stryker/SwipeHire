"""Permitted job-source adapters (manual, JSON dataset, RSS, and official API base)."""

from abc import abstractmethod
import json
from pathlib import Path
from typing import Any, Dict, List, Optional
import xml.etree.ElementTree as ET

from app.services.job_ingestion.base import JobSourceAdapter, SourceConfig


class ManualJobAdapter(JobSourceAdapter):
    """Adapter for explicitly provided manual job dictionaries."""

    def __init__(self, source: SourceConfig, jobs: List[Dict[str, Any]]) -> None:
        self.source = source
        self._jobs = jobs

    def fetch_jobs(self) -> List[Dict[str, Any]]:
        return list(self._jobs)


class JsonDatasetAdapter(JobSourceAdapter):
    """Adapter for loading permitted job listings from a local JSON file."""

    def __init__(self, file_path: Path, source: Optional[SourceConfig] = None) -> None:
        self._file_path = Path(file_path)
        self.source = source or SourceConfig(
            name="SwipeHire Sample Dataset",
            source_type="manual",
            attribution_text="Sample development dataset — not live job listings.",
        )

    def fetch_jobs(self) -> List[Dict[str, Any]]:
        payload = json.loads(self._file_path.read_text(encoding="utf-8"))
        if isinstance(payload, dict):
            jobs = payload.get("jobs", [])
            meta = payload.get("source")
            if isinstance(meta, dict):
                self.source = SourceConfig(
                    name=meta.get("name", self.source.name),
                    source_type=meta.get("source_type", self.source.source_type),
                    base_url=meta.get("base_url"),
                    attribution_text=meta.get("attribution_text"),
                )
            return list(jobs)
        if isinstance(payload, list):
            return list(payload)
        raise ValueError("JSON dataset must be a list of jobs or an object with a 'jobs' list.")


class RssFeedAdapter(JobSourceAdapter):
    """Adapter for RSS feeds that explicitly permit content reuse.

    Accepts XML content directly (no unauthorized scraping or anti-bot bypass).
    """

    def __init__(
        self,
        source: SourceConfig,
        xml_content: str,
        *,
        reuse_permitted: bool = False,
        default_company: str = "Unknown Company",
    ) -> None:
        self.source = source
        self._xml_content = xml_content
        self._reuse_permitted = reuse_permitted
        self._default_company = default_company

    def fetch_jobs(self) -> List[Dict[str, Any]]:
        if not self._reuse_permitted:
            raise PermissionError(
                f"RSS source '{self.source.name}' is not marked as permitting content reuse."
            )

        root = ET.fromstring(self._xml_content)
        items: List[Dict[str, Any]] = []

        for item in root.findall("./channel/item"):
            raw_title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            guid = (item.findtext("guid") or link or "").strip() or None
            description = (item.findtext("description") or "").strip() or None
            pub_date = (item.findtext("pubDate") or "").strip() or None
            category = (item.findtext("category") or "").strip() or None

            company = self._default_company
            title = raw_title
            if " - " in raw_title:
                maybe_company, maybe_title = raw_title.split(" - ", 1)
                if maybe_company.strip() and maybe_title.strip():
                    company = maybe_company.strip()
                    title = maybe_title.strip()

            items.append(
                {
                    "external_id": guid,
                    "title": title,
                    "company": company,
                    "description": description,
                    "apply_url": link,
                    "source_url": link,
                    "posted_at": pub_date,
                    "job_type": category,
                }
            )
        return items


class OfficialApiAdapter(JobSourceAdapter):
    """Base interface for future official provider API adapters.

    Concrete subclasses should authenticate using environment variables and
    respect each provider's rate limits and terms of service.
    """

    @abstractmethod
    def fetch_jobs(self) -> List[Dict[str, Any]]:
        """Fetch raw job listings from the provider's official API."""
