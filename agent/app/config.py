"""All environment variables are read here, and only here.

Required by the brief: LLM_PROVIDER, LLM_MODEL, LLM_API_KEY, MOCK_TOOLS_URL.
Everything else is optional and has a safe default, so graders only need the four above.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from functools import lru_cache


def _str(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


def _float(name: str, default: float) -> float:
    try:
        return float(os.environ.get(name, default))
    except ValueError:
        return default


def _bool(name: str, default: bool) -> bool:
    v = os.environ.get(name)
    if v is None:
        return default
    return v.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    llm_provider: str
    llm_model: str
    llm_api_key: str = field(repr=False)  # never printed or logged
    mock_tools_url: str = "http://127.0.0.1:8081"
    llm_fallback_model: str = ""
    llm_rpm: float = 10.0
    llm_cache: bool = False
    thread_deadline_s: float = 100.0
    data_dir: str = "data"
    log_dir: str = "logs"

    @property
    def llm_enabled(self) -> bool:
        return bool(self.llm_provider and self.llm_provider != "none" and self.llm_api_key)


@lru_cache
def get_settings() -> Settings:
    return Settings(
        llm_provider=_str("LLM_PROVIDER", "none").lower(),
        llm_model=_str("LLM_MODEL"),
        llm_api_key=_str("LLM_API_KEY"),
        mock_tools_url=_str("MOCK_TOOLS_URL", "http://127.0.0.1:8081").rstrip("/"),
        llm_fallback_model=_str("LLM_FALLBACK_MODEL"),
        llm_rpm=_float("LLM_RPM", 10.0),
        llm_cache=_bool("LLM_CACHE", False),
        thread_deadline_s=min(_float("THREAD_DEADLINE_S", 100.0), 110.0),  # hard limit is 120 s
        data_dir=_str("DATA_DIR", "data"),
        log_dir=_str("LOG_DIR", "logs"),
    )
