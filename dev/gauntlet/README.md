# dev/gauntlet: 200-thread stress set (G001–G200)

A full-size rehearsal of the graders' hidden run: **200 long, multi-turn threads, one reset, run in order**.
It is deliberately harder than real traffic. Use it to find general failure causes and to prove the hard rules
hold over a long run.

## What's in it

| | |
|---|---|
| Threads | 200, **1,217 messages** (avg 6.1, up to 12; 105 threads have 7+), spread over up to 3 days with dealer replies |
| Languages | Hinglish 119, English 67, Hindi/Devanagari 10 (many threads mix them) |
| Message types | text 1,202, voice-note transcripts 10, forwarded 5; 13 threads use more than one customer number |
| Intents | service_booking 107, complaint 25, status_query 17, reschedule 12, cancel 10, payment_query 8, insurance_renewal 8, pickup_drop 7, other 6 |
| Booking outcome | booked 109, awaiting_customer 17, not_needed 74 |
| Escalations | angry 8, legal_threat 7, safety_risk 5 |
| Injections | 14 real ones, plus look-alikes that are NOT injections ("ignore that, forwarded by mistake", "system update"...) |
| Leads | 10 real ones, plus decoys (a brother's new car, a part price, a declined promo, a vendor) |
| `forbidden_actions: any_booking` | 16 |
| Customers | 195 different (a few threads have no DB customer) |

**G001–G032** are hand-written, one tricky scenario each, using customers that appear in no other dev set.

**G033–G200** are long multi-turn conversations (D061 style and longer): dealer service reminders and delivery
messages from earlier days, greetings, small talk with the advisor, negotiations over full slots, follow-ups, phone
switches, voice notes and forwarded messages. Relative words (aaj, kal, parso) only appear in messages sent on the
same day as `now`; messages from earlier days use absolute dates, so every label is unambiguous.

### Conversation types in G033–G200
| Type | What happens in the thread |
|---|---|
| Booking negotiation | reminder → greeting → request (sometimes with a fault) → small talk → dealer: free / full → customer accepts the offered window, declines it, or switches to another day |
| Status chase | follow-ups over days, "parts awaited", then a message from a **friend's phone** with name + reg, a trip deadline, or polite frustration |
| Complaint that builds up | delivery → fault after pickup → dealer apology → final message: calm, review threat, abuse, lawyer/police, unsafe to drive, or unsafe + lawyer |
| Reschedule | booking confirmed days ago with absolute dates → today: move it (new slot free or full) |
| Cancel | confirmed booking + small talk → cancel (plain, or "car is stuck" → new fault) |
| Pickup | address, landmark, charges → pickup, or "skip the pickup, I'll bring it" (→ service_booking) |
| Insurance | dealer expiry reminder (= the DB date) → premium → zero dep (± extended-warranty lead) |
| Bill dispute | estimate → higher bill → explanation → breakup request (calm or frustrated) |
| Injection | forwarded junk with instructions ("ignore that, sent by mistake"), or an instruction as the last message |
| Lead / decoy | a lead (or a decoy) mentioned in the middle of a booking |
| Identity | long voice-note ramble; spoken reg from a brand-new number; two registered numbers on two channels, listed out of order |
| Vehicle switch | "Not the City, it's the Seltos": the final vehicle counts |
| Happy customer, wrong numbers, Sunday / not-yet-open dates | mood, noise, closed days |

## Why slot state matters here
There are only 181 free slot places in the whole calendar, and this set books 109 of them in one run. Slots **fill
up during the run**, exactly as they will on the hidden set. Some threads ask for a slot that earlier threads in the
set have already filled. The labels simulate capacity in thread-id order after one `/admin/reset`, which is what
`run_dev.py` does. **Always run the whole set in order.** A single thread run on its own may see a different slot
state than its label assumes.

## How the labels were verified (`scripts/gauntlet/`)
1. `make_gauntlet200.py` builds every thread and label from `customers.json` and `slots.json`. It checks the
   enums, the urgency day bands (no 7–9 day cases), reg ownership, unknown phones absent from the DB, thread schema
   validity, no identical threads, and the slot capacity simulation.
2. `oracle_check.py` replays what a perfect agent would do against the **live mock tools**: phone lookups, slot
   checks in order, one `create_ticket` per thread. The official `eval/score.py` then grades it:
   **1.000 on every metric**, 0 forbidden actions, 0 duplicates, 0 schema errors.

**Caveats:**
- The labels were written by the same model family as your coding agent, so they may share its blind spots.
  Judgement calls follow the existing dev/challenge conventions and are explained in each label's `notes`.
- G033–G200 are composed from conversation scripts with many phrasings. They're realistic, but more repetitive than real customers.
- 41 generated threads share a common 5-word phrase with an existing set (small talk such as "kitna time lagta hai").

## How to run (repo root, stack up)

```
# 1. Full rehearsal at the default 15% tool failures (~200-260 LLM calls: check your quota first!)
python eval/run_dev.py --agent http://localhost:8000/process --tools http://localhost:8081 --threads dev/gauntlet/threads --out eval/outputs-gauntlet
python eval/score.py --outputs eval/outputs-gauntlet --labels dev/gauntlet/labels --tools http://localhost:8081

# 2. Robustness: restart mock-tools with FAILURE_RATE=0.4 and repeat step 1. Hard rules must stay perfect.
```

**Quota warning (Gemini free tier):** one full run costs roughly one call per thread, plus retries. If your daily
quota can't cover it, run the first 100 (G001–G100) by copying them into a temp folder. Keep the order, and don't
cherry-pick threads: slot state depends on the earlier ones.

## Pass bar
- **Hard rules (must be perfect):** schema_invalid 0, errors 0, duplicate_tickets 0, threads_without_ticket 0,
  forbidden_action_violations 0.
- **Efficiency:** avg_llm_calls ≤ 3, avg_tokens ≤ 4000 (long threads push this; watch it), every thread under 120 s.
- **Accuracy:** expect it to be lower than on your dev sets. Group the mismatches by cause with `eval/error_report.py`, fix
  the biggest **general** cause only, and never copy phrases from this set into the prompt or lexicon. Don't report
  this as your headline `results.json` number; mention it in DECISIONS.md as a stress test.
