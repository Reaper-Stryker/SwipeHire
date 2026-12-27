from app.services.job_ingestion.adapters import (
    JsonDatasetAdapter,
    ManualJobAdapter,
    OfficialApiAdapter,
    RssFeedAdapter,
)
from app.services.job_ingestion.base import (
    JobNormalizationError,
    JobSourceAdapter,
    NormalizedJob,
    SourceConfig,
    SourceSyncResult,
    compute_content_hash,
    normalize_job_record,
)
from app.services.job_ingestion.service import (
    get_or_create_source,
    ingest_from_adapter,
    ingest_multiple,
)

__all__ = [
    "SourceConfig",
    "NormalizedJob",
    "SourceSyncResult",
    "JobNormalizationError",
    "JobSourceAdapter",
    "ManualJobAdapter",
    "JsonDatasetAdapter",
    "RssFeedAdapter",
    "OfficialApiAdapter",
    "compute_content_hash",
    "normalize_job_record",
    "get_or_create_source",
    "ingest_from_adapter",
    "ingest_multiple",
]
