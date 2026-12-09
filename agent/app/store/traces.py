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
    trace       TEXT NOT NULL,          -- JSON: steps, tool calls, signals, timings
    thread      TEXT                    -- JSON: the input thread (for the cockpit's chat view)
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
                cols = {r[1] for r in c.execute("PRAGMA table_info(runs)")}
                if "thread" not in cols:  # DB from before the column existed
                    c.execute("ALTER TABLE runs ADD COLUMN thread TEXT")
            self._ok = True
        except Exception:
            pass

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path, timeout=5)

    def save(self, ticket: dict, trace, source: str = "live", thread: Optional[dict] = None,
             created_at: Optional[float] = None) -> None:
        if not self._ok:
            return
        try:
            tr = trace if isinstance(trace, dict) else asdict(trace)
            with self._lock, self._connect() as c:
                c.execute("INSERT INTO runs (thread_id, created_at, source, ticket, trace, thread) "
                          "VALUES (?, ?, ?, ?, ?, ?)",
                          (ticket["thread_id"], created_at or time.time(), source,
                           json.dumps(ticket, ensure_ascii=False),
                           json.dumps(tr, ensure_ascii=False, default=str),
                           json.dumps(thread, ensure_ascii=False, default=str) if thread else None))
        except Exception:
            pass

    def count(self, source: Optional[str] = None) -> int:
        if not self._ok:
            return 0
        with self._connect() as c:
            if source:
                return c.execute("SELECT COUNT(*) FROM runs WHERE source = ?", (source,)).fetchone()[0]
            return c.execute("SELECT COUNT(*) FROM runs").fetchone()[0]

    def load_seed(self, seed_dir: str) -> int:
        """(Re)load the committed real eval runs (agent/seed/*.jsonl) at startup; live rows are kept."""
        if not self._ok:
            return 0
        with self._lock, self._connect() as c:
            c.execute("DELETE FROM runs WHERE source = 'seed'")
        n = 0
        for f in sorted(Path(seed_dir).glob("*.jsonl")) if Path(seed_dir).is_dir() else []:
            for line in f.read_text(encoding="utf-8").splitlines():
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                self.save(rec["ticket"], rec.get("trace") or {"note": "trace not captured for this run",
                                                              "run": rec.get("run")},
                          source="seed", thread=rec.get("thread"), created_at=rec.get("created_at"))
                n += 1
        return n

    def latest(self, limit: int = 200) -> list[dict]:
        if not self._ok:
            return []
        with self._connect() as c:
            rows = c.execute("SELECT thread_id, created_at, source, ticket, trace, thread FROM runs "
                             "ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
        return [{"thread_id": r[0], "created_at": r[1], "source": r[2], "ticket": json.loads(r[3]),
                 "trace": json.loads(r[4]), "thread": json.loads(r[5]) if r[5] else None} for r in rows]


_store: Optional[TraceStore] = None


def get_store(data_dir: str) -> TraceStore:
    global _store
    if _store is None:
        _store = TraceStore(data_dir)
    return _store
