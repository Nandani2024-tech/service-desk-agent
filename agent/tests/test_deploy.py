"""Live-site pieces: per-IP rate limit, seed loading into the trace store."""
import json

from app.api.process import rate_ok
from app.store.traces import TraceStore


def test_per_ip_rate_limit():
    assert all(rate_ok("1.1.1.1", 5, now=100.0 + i) for i in range(5))
    assert rate_ok("1.1.1.1", 5, now=110.0) is False
    assert rate_ok("2.2.2.2", 5, now=110.0)  # other visitors unaffected
    assert rate_ok("1.1.1.1", 5, now=161.0)  # a minute later
    assert rate_ok("9.9.9.9", 0)  # 0 = off (graders)


def test_seed_reloads_without_duplicates_and_keeps_live(tmp_path):
    seed = tmp_path / "seed"
    seed.mkdir()
    rec = {"thread": {"thread_id": "D001", "messages": []}, "ticket": {"thread_id": "D001", "intent": "other"},
           "run": "phaseB-dev", "created_at": 1.0}
    (seed / "run.jsonl").write_text(json.dumps(rec) + "\n", encoding="utf-8")
    st = TraceStore(str(tmp_path / "data"))
    assert st.load_seed(str(seed)) == 1
    st.save({"thread_id": "L1", "intent": "other"}, {}, source="live", created_at=0.5)
    assert st.load_seed(str(seed)) == 1  # reload on restart: replaces seed rows, keeps live ones
    assert st.count("seed") == 1 and st.count("live") == 1
    row = st.latest()[0]
    assert row["source"] == "seed" and row["thread"]["thread_id"] == "D001" and row["trace"]["run"] == "phaseB-dev"


def test_intent_cue_is_customer_words():
    from app.pipeline.rules.classify import intent_cue
    assert intent_cue("cancel", ["Hi", "Thanks for the reminder. Please cancel my booking"]) == "Please cancel my booking"
    assert intent_cue("status_query", ["hello"]) is None
    assert intent_cue("other", ["anything"]) is None
