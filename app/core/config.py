"""Application configuration helpers."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from functools import lru_cache
from typing import List


@dataclass
class Settings:
    template_file: str = field(default_factory=lambda: os.getenv("TEMPLATE_FILE", "template_paths.json"))
    allowed_origins: List[str] = field(
        default_factory=lambda: _parse_csv(os.getenv("ALLOW_ORIGINS", "http://localhost:5173,http://localhost:3000"))
    )
    api_key: str | None = field(default_factory=lambda: os.getenv("API_KEY"))


def _parse_csv(value: str) -> List[str]:
    entries = [item.strip() for item in value.split(",") if item.strip()]
    return entries or ["*"]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
