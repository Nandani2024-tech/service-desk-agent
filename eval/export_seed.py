"""Export real eval runs (input thread + the ticket /process returned) to agent/seed/*.jsonl.

The live site loads these at startup and labels them as a dev-set run; nothing is invented.
Usage: python eval/export_seed.py --runs phaseB-dev:dev/labelled/threads phaseB-fresh:dev/fresh/threads
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", required=True, help="name:threads_dir")
    ap.add_argument("--out", default=str(REPO / "agent/seed/dev-run-2026-12-09.jsonl"))
    a = ap.parse_args()
    lines = []
    for spec in a.runs:
        name, tdir = spec.split(":", 1)
        for f in sorted((REPO / "eval/outputs" / name).glob("D*.json")):
            rec = json.loads(f.read_text(encoding="utf-8"))
            if rec.get("http_status") != 200 or not isinstance(rec.get("output"), dict):
                continue
            thread = json.loads((REPO / tdir / f"{f.stem}.json").read_text(encoding="utf-8"))
            lines.append(json.dumps({"run": name, "created_at": f.stat().st_mtime, "latency_ms": rec.get("latency_ms"),
                                     "thread": thread, "ticket": rec["output"]}, ensure_ascii=False))
    Path(a.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(lines)} records -> {a.out}")


if __name__ == "__main__":
    main()
