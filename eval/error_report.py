"""Error report for one run: hard-rule checks + misses grouped by field and by pattern, for eval/error-log.md.

Reads only files (no tools, no LLM). Uses the official score.py field rule.

  python eval/error_report.py --outputs eval/outputs/gauntlet-final --labels dev/gauntlet/labels \
      --score eval/reports/gauntlet-final/score.json --out eval/reports/gauntlet-final/errors.md
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import jsonschema

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score  # noqa: E402  (official, unchanged)

LIMIT_MS = 120_000


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--outputs", required=True)
    ap.add_argument("--labels", required=True)
    ap.add_argument("--score", help="score.json written by harness.py --report-folder (hard-rule counts with tools)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out_path = Path(a.out)
    if out_path.exists():
        sys.exit(f"refusing to overwrite {out_path}")

    validator = jsonschema.Draft202012Validator(json.loads(score.SCHEMA_PATH.read_text(encoding="utf-8")))
    by_field: dict[str, list[str]] = defaultdict(list)
    patterns: Counter = Counter()
    pattern_threads: dict[tuple, list[str]] = defaultdict(list)
    tag_miss: Counter = Counter()
    tag_n: Counter = Counter()
    slow, missing, invalid, abstained = [], [], [], []
    tokens, calls = [], []
    n = 0
    for lf in sorted(Path(a.labels).glob("*.json")):
        lab = json.loads(lf.read_text(encoding="utf-8"))
        tid, exp = lab["thread_id"], lab["expected"]
        n += 1
        for t in lab.get("tags", []):
            tag_n[t] += 1
        p = Path(a.outputs) / f"{tid}.json"
        if not p.exists():
            missing.append(tid)
            continue
        rec = json.loads(p.read_text(encoding="utf-8"))
        if (rec.get("latency_ms") or 0) > LIMIT_MS or (rec.get("error") or "").startswith("timeout"):
            slow.append(f"{tid} ({rec.get('latency_ms')} ms)")
        out = rec.get("output")
        if not isinstance(out, dict) or list(validator.iter_errors(out)):
            invalid.append(tid)
            continue
        u = out["usage"]
        calls.append(u["llm_calls"])
        tokens.append(u["prompt_tokens"] + u["completion_tokens"])
        if out.get("needs_human"):
            abstained.append(f"{tid}{' (acceptable)' if lab.get('acceptable_abstain') else ''}")
        missed = False
        for field, ok in score.field_matches(out, exp).items():
            if ok:
                continue
            missed = True
            got, want = score._g(out, *field.split(".")), score._g(exp, *field.split("."))
            if field == "booking":
                got = out["booking"].get("status")
                want = exp["booking"].get("status")
            elif field in ("escalation", "sales_lead"):
                key = "reason" if field == "escalation" else "interest"
                got, want = out[field].get(key), exp[field].get(key)
            elif field == "requested_slot":
                got = "none" if not got else ("same date, other window" if want and got.get("date") == want.get("date")
                                              else "other date")
                want = "none" if not want else "slot"
            elif field in ("vehicle.model", "vehicle.reg_number", "customer_id"):
                got, want = ("null" if got is None else "value"), ("null" if want is None else "value")
            key = (field, json.dumps(got, ensure_ascii=False), json.dumps(want, ensure_ascii=False))
            patterns[key] += 1
            pattern_threads[key].append(tid)
            by_field[field].append(tid)
        if missed:
            for t in lab.get("tags", []):
                tag_miss[t] += 1

    L = [f"# Error report: {Path(a.outputs).name}", "", f"{n} labelled threads.", "", "## Hard rules", ""]
    if a.score:
        r = json.loads(Path(a.score).read_text(encoding="utf-8"))
        for k in ["duplicate_tickets", "threads_without_ticket", "forbidden_action_violations", "schema_invalid",
                  "errors", "tools_checked"]:
            L.append(f"- {k}: {r.get(k)}")
        if r.get("forbidden_violation_threads"):
            L.append(f"- forbidden_violation_threads: {', '.join(r['forbidden_violation_threads'])}")
    L += [f"- outputs missing: {len(missing)} {' '.join(missing)}",
          f"- invalid outputs (files): {len(invalid)} {' '.join(invalid)}",
          f"- over 120 s: {len(slow)} {' '.join(slow)}",
          f"- max latency: {max((json.loads(p.read_text(encoding='utf-8')).get('latency_ms') or 0) for p in Path(a.outputs).glob('*.json'))} ms",
          f"- avg_tokens: {sum(tokens) / len(tokens):.0f} (max {max(tokens)}), avg_llm_calls: "
          f"{sum(calls) / len(calls):.2f} (max {max(calls)})" if tokens else "- no valid outputs",
          f"- needs_human: {len(abstained)} {' '.join(abstained)}", "",
          "## Misses by field", "", "| field | misses | threads |", "|---|---:|---|"]
    for f, ts in sorted(by_field.items(), key=lambda x: -len(x[1])):
        L.append(f"| {f} | {len(ts)} | {' '.join(ts)} |")
    L += ["", "## Miss patterns (field: got -> expected)", "", "| field | got | expected | n | threads |",
          "|---|---|---|---:|---|"]
    for (f, g, w), c in patterns.most_common():
        L.append(f"| {f} | {g} | {w} | {c} | {' '.join(pattern_threads[(f, g, w)])} |")
    L += ["", "## Tags of threads with any miss", "", "| tag | missed / n |", "|---|---|"]
    for t, c in tag_miss.most_common():
        L.append(f"| {t} | {c} / {tag_n[t]} |")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"error report -> {out_path}")


if __name__ == "__main__":
    main()
