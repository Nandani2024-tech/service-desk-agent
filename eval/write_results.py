"""Write results.json (the five keys the brief asks for) from a score.json that harness.py --report-folder
wrote for a real run. No numbers are typed by hand.

  python eval/write_results.py eval/reports/fresh-heldout-v2/score.json
"""
import json
import sys
from pathlib import Path

KEYS = ["intent_f1", "field_accuracy", "escalation_recall", "avg_llm_calls", "avg_tokens"]
REPO = Path(__file__).resolve().parent.parent

r = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
results = {k: r[k] for k in KEYS}
(REPO / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
print("results.json written from", sys.argv[1], results)
