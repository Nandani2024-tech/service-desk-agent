"""Replay what a PERFECT agent would do for each gauntlet thread against the live mock tools,
write its tickets as run_dev-style outputs, then let the official score.py grade them.
Catches label/tool disagreements (slot states, lookups) before the set is used."""
import json, sys, requests
from pathlib import Path

TOOLS, GDIR, OUT = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)
requests.post(f"{TOOLS}/admin/reset").raise_for_status()
problems = []
for lf in sorted((GDIR / "labels").glob("*.json")):
    lab = json.loads(lf.read_text(encoding="utf-8")); e = lab["expected"]; tid = lab["thread_id"]
    th = json.loads((GDIR / "threads" / f"{tid}.json").read_text(encoding="utf-8"))
    # 1. identity: what can the tools tell us from the customer's phones?
    found = set()
    for m in th["messages"]:
        if m["sender"] == "customer":
            r = requests.get(f"{TOOLS}/customer_lookup", params={"phone": m["phone"]})
            if r.status_code == 200: found.add(r.json()["customer_id"])
    note = f"phone->{sorted(found) or 'none'}"
    if e["customer_id"] and not found:
        reg = e["vehicle"]["reg_number"]
        if reg:
            r = requests.get(f"{TOOLS}/customer_lookup", params={"reg_number": reg})
            note += f" reg->{r.json().get('customer_id') if r.ok else r.status_code}"
    if found and e["customer_id"] not in found: problems.append(f"{tid}: phone gives {found}, label {e['customer_id']}")
    # 2. slot check exactly as the agent would
    rs, status = e["requested_slot"], e["booking"]["status"]
    if rs:
        r = requests.get(f"{TOOLS}/slot_availability", params={"date": rs["date"], "window": rs["window"]})
        avail = r.ok and r.json().get("available")
        note += f" slot {rs['date']} {rs['window']}: {r.status_code} {r.json() if not r.ok else ('free' if avail else 'FULL')}"
        if status == "booked" and not avail: problems.append(f"{tid}: label booked but tools say {r.status_code}/{avail}")
        if status == "awaiting_customer" and avail: problems.append(f"{tid}: label awaiting but slot is free")
    # 3. create exactly one ticket
    body = {"thread_id": tid, "customer_id": e["customer_id"], "intent": e["intent"], "summary": "oracle",
            "escalate": e["escalation"]["escalate"]}
    if status == "booked": body["slot_id"] = e["booking"]["slot_id"]
    r = requests.post(f"{TOOLS}/create_ticket", json=body, headers={"Idempotency-Key": f"oracle-{tid}"})
    r.raise_for_status(); t = r.json()
    if status == "booked" and t.get("slot_id") != e["booking"]["slot_id"]: problems.append(f"{tid}: booked {t}")
    ticket = {"thread_id": tid, **e,
              "booking": {"status": status, "slot_id": e["booking"]["slot_id"], "ticket_id": t["ticket_id"]},
              "sales_lead": {**e["sales_lead"], "evidence": []},
              "needs_human": False,
              "usage": {"llm_calls": 1, "prompt_tokens": 1000, "completion_tokens": 200}}
    (OUT / f"{tid}.json").write_text(json.dumps({"output": ticket, "http_status": 200, "latency_ms": 10, "error": None}),
                                     encoding="utf-8")
    print(tid, note)
print("PROBLEMS:" if problems else "tools agree with every label", *problems, sep="\n  ")
