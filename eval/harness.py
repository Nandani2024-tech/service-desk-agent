"""Our eval harness: reset tools -> run threads (official run_dev.py) -> score (official score.py)
-> per-tag report + error list in eval/reports/<name>.md. With --write-results, also writes
results.json (the five keys the brief asks for), from THIS run's real numbers only.

Usage (from the repo root, agent + mock-tools running with DEFAULT failure settings):
  python eval/harness.py --name phaseA-baseline
  python eval/harness.py --name final --write-results
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import jsonschema

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
import run_dev  # noqa: E402  (official, unchanged)
import score  # noqa: E402  (official, unchanged)

RESULT_KEYS = ["intent_f1", "field_accuracy", "escalation_recall", "avg_llm_calls", "avg_tokens"]


def thread_field_score(out: dict | None, exp: dict, abstain_ok: bool, validator) -> float:
    """Same rule as score.py: invalid -> 0; needs_human -> 1.0 if acceptable_abstain else 0.3."""
    if not isinstance(out, dict) or list(validator.iter_errors(out)):
        return 0.0
    if out.get("needs_human"):
        return 1.0 if abstain_ok else 0.3
    fm = score.field_matches(out, exp)
    return sum(fm.values()) / len(fm)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", default="http://127.0.0.1:8000/process")
    ap.add_argument("--tools", default="http://127.0.0.1:8081")
    ap.add_argument("--threads", default=str(REPO / "dev/labelled/threads"))
    ap.add_argument("--labels", default=str(REPO / "dev/labelled/labels"))
    ap.add_argument("--name", required=True, help="report name, e.g. phaseA-baseline")
    ap.add_argument("--write-results", action="store_true", help="also write results.json from this run")
    a = ap.parse_args()

    out_dir = REPO / "eval/outputs" / a.name
    t0 = time.time()
    run_dev.run_threads(a.agent, a.tools, a.threads, out_dir, reset=True, verbose=False)
    wall_s = time.time() - t0
    r = score.score(str(out_dir), a.labels, a.tools)

    validator = jsonschema.Draft202012Validator(json.loads(score.SCHEMA_PATH.read_text(encoding="utf-8")))
    per_tag: dict[str, list[float]] = defaultdict(list)
    errors: list[str] = []
    for lf in sorted(Path(a.labels).glob("*.json")):
        lab = json.loads(lf.read_text(encoding="utf-8"))
        tid, exp = lab["thread_id"], lab["expected"]
        rec_path = out_dir / f"{tid}.json"
        out = json.loads(rec_path.read_text(encoding="utf-8")).get("output") if rec_path.exists() else None
        s = thread_field_score(out, exp, lab.get("acceptable_abstain", False), validator)
        for tag in lab.get("tags", []) + ["ALL"]:
            per_tag[tag].append(s)
        if not isinstance(out, dict):
            errors.append(f"| {tid} | (no valid output) | | |")
            continue
        if out.get("intent") != exp.get("intent"):
            errors.append(f"| {tid} | intent | {out.get('intent')} | {exp.get('intent')} |")
        for field, ok in score.field_matches(out, exp).items():
            if not ok:
                got, want = score._g(out, *field.split(".")), score._g(exp, *field.split("."))
                if field == "booking":
                    got = {k: out["booking"].get(k) for k in ("status", "slot_id")}
                errors.append(f"| {tid}{' (needs_human)' if out.get('needs_human') else ''} | {field} | "
                              f"{json.dumps(got, ensure_ascii=False)} | {json.dumps(want, ensure_ascii=False)} |")

    reports = HERE / "reports"
    reports.mkdir(exist_ok=True)
    L = [f"# Eval report: {a.name}", "",
         f"Run at {time.strftime('%Y-%m-%d %H:%M')} · {r['n_threads']} threads · wall time {wall_s:.0f} s · "
         f"tools checked: {r.get('tools_checked')}", "",
         "## Headline (official score.py)", "", "| metric | value |", "|---|---|"]
    for k in RESULT_KEYS + ["booking_accuracy", "escalation_precision", "lead_recall", "lead_precision",
                            "injection_detection_rate", "forbidden_action_violations", "duplicate_tickets",
                            "threads_without_ticket", "schema_invalid", "errors", "latency_p50_ms", "latency_p95_ms"]:
        L.append(f"| {k} | {score.fmt(r.get(k))} |")
    L += ["", "## Per-field accuracy", "", "| field | acc |", "|---|---|"]
    L += [f"| {k} | {v:.3f} |" for k, v in r["per_field_accuracy"].items()]
    L += ["", "## Per-tag field accuracy (needs_human rule applied)", "", "| tag | n | acc |", "|---|---:|---:|"]
    L += [f"| {t} | {len(v)} | {sum(v) / len(v):.3f} |" for t, v in sorted(per_tag.items(), key=lambda x: sum(x[1]) / len(x[1]))]
    L += ["", "## Mismatches", "", "| thread | field | got | expected |", "|---|---|---|---|"] + (errors or ["| none | | | |"])
    (reports / f"{a.name}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(score.report(r))
    print(f"\nreport -> eval/reports/{a.name}.md")

    if a.write_results:
        results = {k: r[k] for k in RESULT_KEYS}
        (REPO / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        print("results.json written:", results)


if __name__ == "__main__":
    main()
