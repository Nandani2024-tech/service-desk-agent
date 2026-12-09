"""POST /process: one thread in, one ticket out. HTTP translation only, no business logic."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import time
from collections import defaultdict, deque

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.models.thread import Thread
from app.pipeline import orchestrator
from app.runlog import log_thread
from app.store.traces import get_store

router = APIRouter()


_hits: dict[str, deque] = defaultdict(deque)


def client_ip(request: Request) -> str:
    fwd = request.headers.get("x-forwarded-for", "")
    return fwd.split(",")[0].strip() if fwd else (request.client.host if request.client else "?")


def rate_ok(ip: str, per_min: int, now: float | None = None) -> bool:
    """Per-IP sliding-minute limit on the live site (PROCESS_RATE_PER_MIN; 0 = off)."""
    if per_min <= 0:
        return True
    now = now or time.monotonic()
    q = _hits[ip]
    while q and now - q[0] >= 60:
        q.popleft()
    if len(q) >= per_min:
        return False
    q.append(now)
    return True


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
async def process(thread: Thread, request: Request):
    settings = get_settings()
    if not rate_ok(client_ip(request), settings.process_rate_per_min):
        return JSONResponse(status_code=429, content={
            "error": "rate_limited", "message": f"Demo limit: {settings.process_rate_per_min} threads per minute "
                                                "per visitor. Please wait a minute."})
    llm = getattr(request.app.state, "llm", None)
    capped = False
    if llm and not take_llm_slot(request.app.state.llm_day, settings.llm_daily_cap):
        llm, capped = None, True  # over the live-site cap: honest rules-only ticket, no LLM spend
    ticket, trace = await orchestrator.run(thread, request.app.state.tools, settings, llm=llm)
    if capped:
        trace.llm_mode, trace.llm_fallback = "daily_cap", "rules_only"
    out = ticket.model_dump(mode="json")  # exactly the schema's keys, nothing extra
    get_store(settings.data_dir).save(out, trace, thread=thread.model_dump(mode="json"))
    log_thread(settings.log_dir, out, trace)
    # The body is exactly the ticket; how it was made goes in a header (the cockpit tells the visitor when the
    # daily AI cap was used up and the basic rules answered).
    return JSONResponse(out, headers={"X-Munshi-Mode": trace.llm_mode})
