"""Munshi: FastAPI app. /process (scored), /health, and the UI at / and /app when it is built.

The compose image is Python-only (docs/02 decision 1): when no UI build is present, / and /app
return a plain page instead of failing.
"""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.api import cockpit, health, process
from app.config import get_settings
from app.llm.client import LLMClient
from app.store.traces import get_store
from app.tools.client import ToolsClient

WEB_DIST = Path(os.environ.get("WEB_DIST", Path(__file__).resolve().parents[1] / "web_dist"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    st = get_settings()
    n = get_store(st.data_dir).load_seed(st.seed_dir)
    if n:
        print(f"Loaded {n} seed tickets from {st.seed_dir}", flush=True)
    app.state.tools = ToolsClient(st.mock_tools_url)
    app.state.llm = None
    app.state.llm_day = {"date": None, "count": 0}  # live-site daily cap counter (LLM_DAILY_CAP)
    if st.llm_enabled:
        try:
            app.state.llm = LLMClient(st.llm_provider, st.llm_model, st.llm_api_key, list(st.llm_fallback_models),
                                      st.llm_rpm)
            print(f"LLM chain: {app.state.llm.chain} -> rules-only", flush=True)
        except ValueError as exc:  # unsupported provider: run rules-only rather than not at all
            print(f"LLM disabled: {exc}", flush=True)
    yield
    await app.state.tools.aclose()
    if app.state.llm:
        await app.state.llm.aclose()


app = FastAPI(title="Munshi", lifespan=lifespan)
app.include_router(process.router)
app.include_router(health.router)
app.include_router(cockpit.router)

_PLACEHOLDER = ("<!doctype html><title>Munshi</title><h1>Munshi</h1>"
                "<p>Service desk agent. POST a thread to <code>/process</code>. "
                "The UI is served on the live deployment.</p>")

if (WEB_DIST / "index.html").exists():
    if (WEB_DIST / "assets").is_dir():
        app.mount("/assets", StaticFiles(directory=WEB_DIST / "assets"), name="assets")

    @app.get("/", include_in_schema=False)
    async def landing() -> FileResponse:
        return FileResponse(WEB_DIST / "index.html")

    @app.get("/app", include_in_schema=False)
    @app.get("/app/{_path:path}", include_in_schema=False)
    async def cockpit(_path: str = "") -> FileResponse:
        return FileResponse(WEB_DIST / "app" / "index.html")
else:
    @app.get("/", include_in_schema=False)
    @app.get("/app", include_in_schema=False)
    async def placeholder() -> HTMLResponse:
        return HTMLResponse(_PLACEHOLDER)
