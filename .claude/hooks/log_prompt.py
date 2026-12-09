#!/usr/bin/env python3
"""UserPromptSubmit hook: append every prompt you type to ai-logs/prompts.md.

Runs automatically. Never blocks the prompt: any error is swallowed and we exit 0.
API keys are redacted before anything is written.
"""
import json
import os
import re
import sys
from datetime import datetime

SECRET_PATTERNS = [
    r"AIza[0-9A-Za-z_\-]{30,}",      # Google / Gemini
    r"gsk_[0-9A-Za-z]{20,}",         # Groq
    r"sk-or-[0-9A-Za-z\-_]{20,}",    # OpenRouter
    r"sk-[0-9A-Za-z\-_]{20,}",       # generic OpenAI-style
    r"ghp_[0-9A-Za-z]{20,}",         # GitHub token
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
    prompt = (data.get("prompt") or "").strip()
    if not prompt:
        return
    root = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
    path = os.path.join(root, "ai-logs", "prompts.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)

    session = (data.get("session_id") or "unknown")[:8]
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    new_file = not os.path.exists(path)
    with open(path, "a", encoding="utf-8") as f:
        if new_file:
            f.write("# Prompt log\n\nEvery prompt typed into Claude Code, in order. "
                    "Written automatically by `.claude/hooks/log_prompt.py`.\n\n")
        f.write(f"### {stamp} · session `{session}`\n\n")
        quoted = "\n".join("> " + line for line in redact(prompt).splitlines())
        f.write(quoted + "\n\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
