"""Expose the shared repository-level AI engine when running from backend/."""

from pathlib import Path

_REPOSITORY_AI_ENGINE = Path(__file__).resolve().parents[2] / "ai_engine"
__path__ = [str(_REPOSITORY_AI_ENGINE)]
