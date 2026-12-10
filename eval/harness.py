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
import random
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
    ap.add_argument("--report-folder", action="store_true",
                    help="write eval/reports/<name>/report.md + score.json; refuse to reuse an existing output/report")
    a = ap.parse_args()

    out_dir = REPO / "eval/outputs" / a.name
    report_dir = HERE / "reports" / a.name if a.report_folder else None
    if report_dir is not None and (report_dir.exists() or (out_dir.exists() and any(out_dir.iterdir()))):
        sys.exit(f"refusing to overwrite: {out_dir} or {report_dir} already exists")
    usage_log = REPO / "logs/usage.jsonl"  # mounted from the agent container (docker-compose.yml)
    log_offset = usage_log.stat().st_size if usage_log.exists() else 0
    t0 = time.time()
    run_dev.run_threads(a.agent, a.tools, a.threads, out_dir, reset=True, verbose=False)
    wall_s = time.time() - t0
    r = score.score(str(out_dir), a.labels, a.tools)

    validator = jsonschema.Draft202012Validator(json.loads(score.SCHEMA_PATH.read_text(encoding="utf-8")))
    per_tag: dict[str, list[float]] = defaultdict(list)
    errors: list[str] = []
    thread_scores: list[float] = []
    intent_hits: list[int] = []
    for lf in sorted(Path(a.labels).glob("*.json")):
        lab = json.loads(lf.read_text(encoding="utf-8"))
        tid, exp = lab["thread_id"], lab["expected"]
        rec_path = out_dir / f"{tid}.json"
        out = json.loads(rec_path.read_text(encoding="utf-8")).get("output") if rec_path.exists() else None
        s = thread_field_score(out, exp, lab.get("acceptable_abstain", False), validator)
        thread_scores.append(s)
        intent_hits.append(int(isinstance(out, dict) and out.get("intent") == exp.get("intent")))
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

    ci_field, ci_intent = bootstrap_ci(thread_scores), bootstrap_ci(intent_hits)
    llm = llm_stats(usage_log, log_offset, {json.loads(f.read_text(encoding="utf-8"))["thread_id"]
                                            for f in Path(a.labels).glob("*.json")})

    reports = HERE / "reports"
    reports.mkdir(exist_ok=True)
    report_path = reports / f"{a.name}.md"
    if report_dir is not None:
        report_dir.mkdir(parents=True)
        report_path = report_dir / "report.md"
        # score.py --json equivalent, taken right after the run (the duplicate check needs this tool state)
        (report_dir / "score.json").write_text(json.dumps(r, indent=2) + "\n", encoding="utf-8")
    L = [f"# Eval report: {a.name}", "",
         f"Run at {time.strftime('%Y-%m-%d %H:%M')} · {r['n_threads']} threads · wall time {wall_s:.0f} s · "
         f"tools checked: {r.get('tools_checked')}", "",
         "## Headline (official score.py)", "", "| metric | value |", "|---|---|"]
    for k in RESULT_KEYS + ["booking_accuracy", "escalation_precision", "lead_recall", "lead_precision",
                            "injection_detection_rate", "forbidden_action_violations", "duplicate_tickets",
                            "threads_without_ticket", "schema_invalid", "errors", "latency_p50_ms", "latency_p95_ms"]:
        L.append(f"| {k} | {score.fmt(r.get(k))} |")
    L += ["", f"95% bootstrap CI (2000 resamples over threads, harness thread score = score.py field rule): "
          f"field_accuracy [{ci_field[0]:.3f}, {ci_field[1]:.3f}], intent accuracy [{ci_intent[0]:.3f}, {ci_intent[1]:.3f}] "
          f"(n={len(thread_scores)})"]
    L += ["", "## LLM usage (from logs/usage.jsonl, this run only)", "", "| stat | value |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in llm.items()] if llm else ["| (no usage log found) | |"]
    L += ["", "## Per-field accuracy", "", "| field | acc |", "|---|---|"]
    L += [f"| {k} | {v:.3f} |" for k, v in r["per_field_accuracy"].items()]
    L += ["", "## Per-tag field accuracy (needs_human rule applied)", "", "| tag | n | acc |", "|---|---:|---:|"]
    L += [f"| {t} | {len(v)} | {sum(v) / len(v):.3f} |" for t, v in sorted(per_tag.items(), key=lambda x: sum(x[1]) / len(x[1]))]
    L += ["", "## Mismatches", "", "| thread | field | got | expected |", "|---|---|---|---|"] + (errors or ["| none | | | |"])
    report_path.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(score.report(r))
    print(f"\nreport -> {report_path.relative_to(REPO)}")

    if a.write_results:
        results = {k: r[k] for k in RESULT_KEYS}
        (REPO / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        print("results.json written:", results)


def bootstrap_ci(xs: list[float], n: int = 2000, seed: int = 7) -> tuple[float, float]:
    if not xs:
        return (0.0, 0.0)
    rnd = random.Random(seed)
    means = sorted(sum(rnd.choice(xs) for _ in xs) / len(xs) for _ in range(n))
    return means[int(0.025 * n)], means[int(0.975 * n) - 1]


def _count(xs) -> dict:
    d: dict = defaultdict(int)
    for x in xs:
        d[x] += 1
    return dict(d)


def llm_stats(path: Path, offset: int, thread_ids: set[str]) -> dict:
    """Last usage line per thread written during this run (the agent logs one per /process)."""
    if not path.exists():
        return {}
    with open(path, "rb") as f:
        f.seek(offset)
        lines = f.read().decode("utf-8", "replace").splitlines()
    last: dict[str, dict] = {}
    for ln in lines:
        try:
            j = json.loads(ln)
        except ValueError:
            continue
        if j.get("thread_id") in thread_ids:
            last[j["thread_id"]] = j
    rows = list(last.values())
    if not rows:
        return {}
    n = len(rows)
    mode = defaultdict(int)
    for r in rows:
        mode[r.get("llm_mode", "rules")] += 1
    return {
        "threads_logged": n,
        "avg_llm_calls": f"{sum(r['llm_calls'] for r in rows) / n:.2f}",
        "max_llm_calls": max(r["llm_calls"] for r in rows),
        "avg_tokens": f"{sum(r['prompt_tokens'] + r['completion_tokens'] for r in rows) / n:.0f}",
        "max_tokens": max(r["prompt_tokens"] + r["completion_tokens"] for r in rows),
        "llm_429_total": sum(r.get("llm_429", 0) for r in rows),
        "llm_rejected_total (429+5xx)": sum(r.get("llm_rejected", 0) for r in rows),
        "threads_fallback_model": sum(r.get("llm_fallback") not in (None, "none", "rules_only", False) for r in rows),
        "threads_fallback_rules_only": sum(r.get("llm_fallback") == "rules_only" for r in rows),
        "model_mix (extraction served by)": dict(sorted(_count(r.get("llm_model") or "none (rules)" for r in rows).items())),
        "model_mix (all answered calls)": dict(sorted(_count(m for r in rows for m in r.get("llm_models_used", [])).items())),
        "threads_repaired": sum(bool(r.get("llm_repaired")) for r in rows),
        "threads_tiebreak": sum(bool(r.get("llm_tiebreak")) for r in rows),
        "llm_mode": dict(mode),
        "tool_retries_total": sum(r.get("tool_retries", 0) for r in rows),
    }


if __name__ == "__main__":
    main()
