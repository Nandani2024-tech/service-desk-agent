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

from app.api import health, process
from app.config import get_settings
from app.tools.client import ToolsClient

WEB_DIST = Path(os.environ.get("WEB_DIST", Path(__file__).resolve().parents[1] / "web_dist"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.tools = ToolsClient(get_settings().mock_tools_url)
    yield
    await app.state.tools.aclose()


app = FastAPI(title="Munshi", lifespan=lifespan)
app.include_router(process.router)
app.include_router(health.router)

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
