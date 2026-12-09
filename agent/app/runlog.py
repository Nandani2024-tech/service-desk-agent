"""One structured JSON line per thread: stdout (docker logs) + logs/usage.jsonl.

Never contains message text, phone numbers or keys: only ids, counts and timings.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path


def log_thread(log_dir: str, ticket: dict, trace) -> None:
    line = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "thread_id": ticket["thread_id"],
        "llm_calls": ticket["usage"]["llm_calls"],
        "prompt_tokens": ticket["usage"]["prompt_tokens"],
        "completion_tokens": ticket["usage"]["completion_tokens"],
        "latency_ms": trace.latency_ms,
        "tool_calls": len(trace.tool_calls),
        "tool_retries": sum(max(0, c.get("attempts", 1) - 1) for c in trace.tool_calls),
        "intent": ticket["intent"],
        "booking": ticket["booking"]["status"],
        "needs_human": ticket["needs_human"],
        "error": trace.error,
    }
    s = json.dumps(line)
    print(s, file=sys.stdout, flush=True)
    try:
        p = Path(log_dir)
        p.mkdir(parents=True, exist_ok=True)
        with open(p / "usage.jsonl", "a", encoding="utf-8") as f:
            f.write(s + "\n")
    except OSError:
        pass
