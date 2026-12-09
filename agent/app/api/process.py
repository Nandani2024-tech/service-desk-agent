"""POST /process: one thread in, one ticket out. HTTP translation only, no business logic."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Request

from app.config import get_settings
from app.models.thread import Thread
from app.pipeline import orchestrator
from app.runlog import log_thread
from app.store.traces import get_store

router = APIRouter()


def take_llm_slot(day: dict, cap: int, now: datetime | None = None) -> bool:
    """Live-site daily cap on LLM-backed /process calls (LLM_DAILY_CAP; 0 = no cap). The day boundary
    is the free-tier RPD reset (08:00 UTC = 13:30 IST)."""
    if cap <= 0:
        return True
    today = ((now or datetime.now(timezone.utc)) - timedelta(hours=8)).date()
    if day.get("date") != today:
        day["date"], day["count"] = today, 0
    if day["count"] >= cap:
        return False
    day["count"] += 1
    return True


@router.post("/process")
async def process(thread: Thread, request: Request) -> dict:
    settings = get_settings()
    llm = getattr(request.app.state, "llm", None)
    capped = False
    if llm and not take_llm_slot(request.app.state.llm_day, settings.llm_daily_cap):
        llm, capped = None, True  # over the live-site cap: honest rules-only ticket, no LLM spend
    ticket, trace = await orchestrator.run(thread, request.app.state.tools, settings, llm=llm)
    if capped:
        trace.llm_mode, trace.llm_fallback = "daily_cap", "rules_only"
    out = ticket.model_dump(mode="json")  # exactly the schema's keys, nothing extra
    get_store(settings.data_dir).save(out, trace)
    log_thread(settings.log_dir, out, trace)
    return out
