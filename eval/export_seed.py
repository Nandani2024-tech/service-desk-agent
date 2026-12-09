"""Export real eval runs (input thread + the ticket /process returned) to agent/seed/*.jsonl.

The live site loads these at startup and labels them as a dev-set run; nothing is invented. The traces of
those runs were not kept, so a small display trace is rebuilt offline (no LLM): the customer's name from
the dealership data, evidence quotes from the deterministic rules plus the ticket's own lead evidence, and
the LLM usage line the agent logged for that thread (matched on thread id, calls and tokens).
Usage: python eval/export_seed.py --runs phaseB-dev:dev/labelled/threads phaseB-fresh:dev/fresh/threads
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "agent"))
from app.models.thread import Thread  # noqa: E402
from app.pipeline.orchestrator import evidence_from  # noqa: E402
from app.pipeline.preprocess import preprocess  # noqa: E402
from app.pipeline.reconcile import collect_signals  # noqa: E402


def usage_lines() -> dict:
    out: dict = {}
    p = REPO / "logs/usage.jsonl"
    for ln in p.read_text(encoding="utf-8").splitlines() if p.exists() else []:
        try:
            j = json.loads(ln)
        except ValueError:
            continue
        key = (j.get("thread_id"), j.get("llm_calls"), j.get("prompt_tokens"), j.get("completion_tokens"))
        out[key] = j
    return out


def stored_traces(db: str) -> dict:
    """Real traces the agent saved during a run (data/traces.db), keyed by the exact ticket it returned."""
    out: dict = {}
    if not db or not Path(db).exists():
        return out
    with sqlite3.connect(db) as c:
        for ticket, trace in c.execute("SELECT ticket, trace FROM runs WHERE source = 'live' ORDER BY created_at"):
            tr = json.loads(trace)
            if "evidence" in tr:  # traces from before the evidence field are rebuilt offline instead
                out[json.dumps(json.loads(ticket), sort_keys=True)] = tr
    return out


def display_trace(thread: dict, ticket: dict, names: dict, usage: dict, run: str, latency_ms) -> dict:
    sig = collect_signals(preprocess(Thread.model_validate(thread)))
    u = ticket["usage"]
    line = usage.get((ticket["thread_id"], u["llm_calls"], u["prompt_tokens"], u["completion_tokens"]), {})
    return {
        "run": run, "note": "display trace rebuilt offline: evidence from the rules + the ticket",
        "customer_name": names.get(ticket.get("customer_id"), ""),
        "evidence": evidence_from(sig, None, ticket["escalation"]["reason"], ticket["injection_detected"],
                                  ticket["sales_lead"]["evidence"], ticket["intent"]),
        "latency_ms": latency_ms, "llm_calls": u["llm_calls"],
        "prompt_tokens": u["prompt_tokens"], "completion_tokens": u["completion_tokens"],
        "llm_model": line.get("llm_model", ""), "llm_fallback": line.get("llm_fallback", ""),
        "llm_mode": line.get("llm_mode", ""), "needs_human_reasons": [],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", required=True, help="name:threads_dir")
    ap.add_argument("--traces-db", default="", help="data/traces.db of the run: use its real traces "
                    "(AI evidence included) when the stored ticket equals the output exactly")
    ap.add_argument("--out", default=str(REPO / "agent/seed/dev-run-2026-12-09.jsonl"))
    a = ap.parse_args()
    lines = []
    names = {c["customer_id"]: c["name"] for c in
             json.loads((REPO / "mock-tools/data/customers.json").read_text(encoding="utf-8"))}
    usage = usage_lines()
    real = stored_traces(a.traces_db)
    n_real = 0
    for spec in a.runs:
        name, tdir = spec.split(":", 1)
        for f in sorted((REPO / "eval/outputs" / name).glob("D*.json")):
            rec = json.loads(f.read_text(encoding="utf-8"))
            if rec.get("http_status") != 200 or not isinstance(rec.get("output"), dict):
                continue
            thread = json.loads((REPO / tdir / f"{f.stem}.json").read_text(encoding="utf-8"))
            tr = real.get(json.dumps(rec["output"], sort_keys=True))
            if tr:
                n_real += 1
                tr = {**tr, "run": name}
            else:
                tr = display_trace(thread, rec["output"], names, usage, name, rec.get("latency_ms"))
            lines.append(json.dumps({"run": name, "created_at": f.stat().st_mtime, "latency_ms": rec.get("latency_ms"),
                                     "thread": thread, "ticket": rec["output"], "trace": tr}, ensure_ascii=False))
    Path(a.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(lines)} records -> {a.out} ({n_real} with the real stored trace, the rest rebuilt offline)")


if __name__ == "__main__":
    main()
