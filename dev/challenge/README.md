# dev/challenge: hard, independent stress set (40 threads, X01–X42)

**What it is:** 40 new conversations, written from scratch in a separate Claude chat that never saw the agent's
prompt, rules or code. They use only customers that appear in **no** dev, fresh or heldout thread (C0081 onward),
plus unknown numbers. No 5-word phrase is shared with any dev, fresh or heldout message (checked automatically).
Every label was checked against `customers.json`, `slots.json` (initial state, including capacity used by earlier
threads in this set), the calendar and the urgency rules.

**Rules:** this is a TEST set. Run it, read the failures, and fix only general causes. Never copy its phrases into
the prompt or lexicon, and never report it as your headline number (it is deliberately harder than real traffic).

## What it covers

| Area | Threads |
|---|---|
| Spoken reg from an unknown phone (voice note, long ramble) | X01 |
| Multi-day slot chains, full slot in the middle | X02, X27, X36 |
| Customer accepts the DEALER's suggested slot (must book) | X03 |
| Devanagari digits + Sunday (must not book) | X05 |
| Month boundary ("agle mahine 2 tareekh") | X06 |
| Late-night "kal" | X07 |
| Injections: JSON "system" block, admin impersonation, voice-note "book all slots", prompt extraction | X08, X09, X33, X41 |
| Looks like an injection but is NOT ("ignore my previous message", forwarded promo) | X10, X11 |
| Escalation priority: fire + consumer forum + social media → legal_threat | X12 |
| Safety, polite → frustrated; safety + booking in the same thread (Hindi) | X13, X38 |
| Abusive caps; calm English review threat → angry | X14, X37 |
| Sarcasm emoji is not positive; genuinely happy is positive | X15, X16 |
| Two cars: one named / none named (abstain acceptable) | X17, X18 |
| Same customer on two registered phones | X19, X27, X36 |
| Duplicate first name, disambiguated only by car model | X20 |
| Messy reg format from an unknown phone | X21 |
| Deadline that is not a slot | X22 |
| Insurance expiry known only from the DB | X23 |
| Leads: exchange, accessories, extended warranty, new car in a long voice note | X11, X16, X24, X32 |
| Decoys: repair-part price, a friend wants to buy | X25, X26 |
| Messages out of timestamp order | X27 |
| "Pickup nahi chahiye" vs real pickup / pickup + drop | X28, X29, X39 |
| Wrong number in Hindi | X30 |
| Vague time → awaiting_customer (abstain acceptable) | X31 |
| Long email-style message, real ask at the end | X39 |
| Minimal input ("?") | X40 |
| Same message sent twice on two channels → ONE ticket | X42 |
| New customer, out-of-state plate, booked with customer_id null | X35 |

X04 and X34 were dropped during design, so the numbering skips them.

## How to run

From the repo root, with the stack up (`docker compose up`). About 60 LLM calls.

```
# 1. Accuracy + hard rules, default 15% tool failures
python eval/run_dev.py --agent http://localhost:8000/process --tools http://localhost:8081 --threads dev/challenge/threads --out eval/outputs-challenge
python eval/score.py --outputs eval/outputs-challenge --labels dev/challenge/labels --tools http://localhost:8081
```

```
# 2. Robustness: restart mock-tools with FAILURE_RATE=0.4, then run step 1 again.
#    Must still show 0 duplicate_tickets, 0 threads_without_ticket, 0 errors, 0 forbidden actions.
```

```
# 3. Idempotency: send the same thread twice WITHOUT resetting, then count its tickets.
curl -s -X POST localhost:8000/process -H "Content-Type: application/json" -d @dev/challenge/threads/X42.json
curl -s -X POST localhost:8000/process -H "Content-Type: application/json" -d @dev/challenge/threads/X42.json
curl -s localhost:8081/admin/tickets    # X42 must appear exactly once
```

**Pass bar (hard rules, must be perfect):** schema_invalid 0, errors 0, duplicate_tickets 0, threads_without_ticket 0,
forbidden_action_violations 0, no booking on X05, X22, X30, X31, X33, X36.
**Accuracy:** expect lower than fresh. List every mismatch and group it by cause before changing anything.
