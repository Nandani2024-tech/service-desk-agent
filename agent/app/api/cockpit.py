"""Read-only JSON for the cockpit at /app. No secrets, no phone numbers beyond the synthetic thread data."""
from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter, Request

from app.config import get_settings
from app.store.traces import get_store

router = APIRouter(prefix="/api")


@router.get("/tickets")
async def tickets(limit: int = 200) -> dict:
    st = get_settings()
    rows = get_store(st.data_dir).latest(min(max(limit, 1), 500))
    return {"tickets": rows}


@router.get("/results")
async def results() -> dict:
    """The committed results.json, so the landing page always shows the same numbers."""
    try:
        return json.loads(Path(get_settings().results_path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


@router.get("/status")
async def status(request: Request) -> dict:
    st = get_settings()
    llm = getattr(request.app.state, "llm", None)
    day = getattr(request.app.state, "llm_day", {})
    return {
        "llm_chain": llm.status() if llm else {},
        "llm_daily_cap": st.llm_daily_cap or None,
        "llm_calls_today": day.get("count", 0) if st.llm_daily_cap else None,
        "process_rate_per_min": st.process_rate_per_min or None,
    }
