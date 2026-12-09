"""POST /process: one thread in, one ticket out. HTTP translation only, no business logic."""
from __future__ import annotations

from fastapi import APIRouter, Request

from app.config import get_settings
from app.models.thread import Thread
from app.pipeline import orchestrator
from app.runlog import log_thread
from app.store.traces import get_store

router = APIRouter()


@router.post("/process")
async def process(thread: Thread, request: Request) -> dict:
    settings = get_settings()
    ticket, trace = await orchestrator.run(thread, request.app.state.tools, settings)
    out = ticket.model_dump(mode="json")  # exactly the schema's keys, nothing extra
    get_store(settings.data_dir).save(out, trace)
    log_thread(settings.log_dir, out, trace)
    return out
