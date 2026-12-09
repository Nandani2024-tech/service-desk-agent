"""Compare LLM models on a small, fixed set of hard DEV threads (never dev/fresh).

Runs the real pipeline in-process against the running mock-tools (default failure settings), with a
single-model chain (no fallback), real Gemini API calls and no cache. Reads LLM_API_KEY from .env
without printing it.

Usage (repo root, mock-tools on :8081):
  python eval/bench_models.py --models gemini-3.5-flash-lite gemma-4-31b-it --name bench-models
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
import time
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "agent"))
import score  # noqa: E402

from app.config import Settings  # noqa: E402
from app.llm.client import LLMClient  # noqa: E402
from app.models.thread import Thread  # noqa: E402
from app.pipeline import orchestrator  # noqa: E402
from app.tools.client import ToolsClient  # noqa: E402

# Hard dev threads: forwarded injection, never-confirmed slot change, safety, angry review threat,
# decoy + full slot, voice note from second phone, full slot + lead, angry complaint, multi-change.
HARD10 = ["D014", "D022", "D029", "D033", "D038", "D044", "D048", "D051", "D052", "D057"]


def load_key() -> str:
    for line in (REPO / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("LLM_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("LLM_API_KEY not set in .env")


async def run_model(model: str, ids: list[str], tools_url: str) -> list[dict]:
    requests.post(tools_url + "/admin/reset", timeout=15).raise_for_status()  # eval tooling, not the agent
    st = Settings(llm_provider="gemini", llm_model=model, llm_api_key=load_key())
    llm = LLMClient("gemini", model, st.llm_api_key, [])
    tools = ToolsClient(tools_url)
    rows = []
    try:
        for tid in ids:
            t = json.loads((REPO / "dev/labelled/threads" / f"{tid}.json").read_text(encoding="utf-8"))
            lab = json.loads((REPO / "dev/labelled/labels" / f"{tid}.json").read_text(encoding="utf-8"))
            t0 = time.time()
            ticket, trace = await orchestrator.run(Thread.model_validate(t), tools, st, llm=llm)
            out = ticket.model_dump(mode="json")
            fm = score.field_matches(out, lab["expected"])
            rows.append({"tid": tid, "intent_ok": out["intent"] == lab["expected"]["intent"],
                         "field_acc": sum(fm.values()) / len(fm), "misses": [k for k, v in fm.items() if not v],
                         "needs_human": out["needs_human"], "calls": out["usage"]["llm_calls"],
                         "tokens": out["usage"]["prompt_tokens"] + out["usage"]["completion_tokens"],
                         "mode": trace.llm_mode, "served": trace.llm_model, "s": round(time.time() - t0, 1)})
    finally:
        await llm.aclose()
        await tools.aclose()
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--ids", nargs="+", default=HARD10)
    ap.add_argument("--tools", default="http://127.0.0.1:8081")
    ap.add_argument("--name", default="bench-models")
    a = ap.parse_args()
    L = [f"# Model bench: {a.name}", "", f"Run at {time.strftime('%Y-%m-%d %H:%M')} · dev threads {' '.join(a.ids)} · "
         "single-model chain, real calls, no cache, default tool failures", "",
         "| model | intent acc | field acc | avg calls | avg tokens | max tokens | LLM failed | needs_human |",
         "|---|---|---|---|---|---|---|---|"]
    detail = []
    for m in a.models:
        rows = asyncio.run(run_model(m, a.ids, a.tools))
        n = len(rows)
        L.append(f"| {m} | {sum(r['intent_ok'] for r in rows) / n:.2f} | {sum(r['field_acc'] for r in rows) / n:.3f} | "
                 f"{sum(r['calls'] for r in rows) / n:.2f} | {sum(r['tokens'] for r in rows) / n:.0f} | "
                 f"{max(r['tokens'] for r in rows)} | {sum(r['mode'] != 'llm' for r in rows)} | "
                 f"{sum(r['needs_human'] for r in rows)} |")
        detail += [f"| {m} | {r['tid']} | {r['field_acc']:.2f} | {', '.join(r['misses']) or '-'} | {r['calls']} | "
                   f"{r['tokens']} | {r['mode']} | {r['s']} |" for r in rows]
        print(L[-1], flush=True)
    L += ["", "| model | thread | field acc | missed fields | calls | tokens | mode | seconds |",
          "|---|---|---|---|---|---|---|---|"] + detail
    (HERE / "reports" / f"{a.name}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"report -> eval/reports/{a.name}.md")


if __name__ == "__main__":
    main()
