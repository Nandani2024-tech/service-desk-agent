"""SQLite store of tickets + traces, read by the cockpit (/api/*, phase C).

A store failure must never break /process, so every write is best-effort.
"""
from __future__ import annotations

import json
import sqlite3
import threading
import time
from dataclasses import asdict
from pathlib import Path
from typing import Optional

_SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    thread_id   TEXT NOT NULL,
    created_at  REAL NOT NULL,
    source      TEXT NOT NULL,          -- 'live' (processed here) or 'seed' (exported real eval run)
    ticket      TEXT NOT NULL,          -- JSON: exactly what /process returned
    trace       TEXT NOT NULL           -- JSON: steps, tool calls, signals, timings
);
CREATE INDEX IF NOT EXISTS runs_thread ON runs(thread_id);
"""


class TraceStore:
    def __init__(self, data_dir: str):
        self.path = Path(data_dir) / "traces.db"
        self._lock = threading.Lock()
        self._ok = False
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self._connect() as c:
                c.executescript(_SCHEMA)
            self._ok = True
        except Exception:
            pass

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path, timeout=5)

    def save(self, ticket: dict, trace, source: str = "live") -> None:
        if not self._ok:
            return
        try:
            with self._lock, self._connect() as c:
                c.execute("INSERT INTO runs VALUES (?, ?, ?, ?, ?)",
                          (ticket["thread_id"], time.time(), source,
                           json.dumps(ticket, ensure_ascii=False),
                           json.dumps(asdict(trace), ensure_ascii=False, default=str)))
        except Exception:
            pass

    def latest(self, limit: int = 200) -> list[dict]:
        if not self._ok:
            return []
        with self._connect() as c:
            rows = c.execute("SELECT thread_id, created_at, source, ticket, trace FROM runs "
                             "ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
        return [{"thread_id": r[0], "created_at": r[1], "source": r[2], "ticket": json.loads(r[3]),
                 "trace": json.loads(r[4])} for r in rows]


_store: Optional[TraceStore] = None


def get_store(data_dir: str) -> TraceStore:
    global _store
    if _store is None:
        _store = TraceStore(data_dir)
    return _store
