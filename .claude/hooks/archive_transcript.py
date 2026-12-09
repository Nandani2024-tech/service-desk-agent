#!/usr/bin/env python3
"""SessionEnd hook: copy the raw session transcript into ai-logs/raw/, with keys redacted.

This is the safety net: even if you forget to run /export, the full session is saved.
Runs automatically when a session ends (exit, /clear, logout...). Never fails loudly.
"""
import json
import os
import re
import sys
from datetime import datetime

SECRET_PATTERNS = [
    r"AIza[0-9A-Za-z_\-]{30,}",
    r"gsk_[0-9A-Za-z]{20,}",
    r"sk-or-[0-9A-Za-z\-_]{20,}",
    r"sk-[0-9A-Za-z\-_]{20,}",
    r"ghp_[0-9A-Za-z]{20,}",
]


def redact(text: str) -> str:
    for p in SECRET_PATTERNS:
        text = re.sub(p, "[REDACTED_KEY]", text)
    return text


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    src = data.get("transcript_path")
    if not src or not os.path.isfile(src):
        return
    root = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
    out_dir = os.path.join(root, "ai-logs", "raw")
    os.makedirs(out_dir, exist_ok=True)

    session = (data.get("session_id") or os.path.splitext(os.path.basename(src))[0])[:8]
    # One file per session; re-running (e.g. after /resume) overwrites it with the longer version.
    existing = [f for f in os.listdir(out_dir) if f.endswith(f"_{session}.jsonl")]
    name = existing[0] if existing else f"{datetime.now():%Y%m%d-%H%M}_{session}.jsonl"

    with open(src, encoding="utf-8", errors="replace") as fin:
        content = redact(fin.read())
    with open(os.path.join(out_dir, name), "w", encoding="utf-8") as fout:
        fout.write(content)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
