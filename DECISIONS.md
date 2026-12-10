# DECISIONS

Munshi, a service desk agent for Sharma Motors. Detail: [ai-logs/decisions-draft.md](ai-logs/decisions-draft.md),
[docs/02-architecture-plan.md](docs/02-architecture-plan.md), [eval/error-log.md](eval/error-log.md).

## Model and provider
Gemini free tier, one key. Limits from our AI Studio rate-limit page (2026-12-09); ids from `models.list`.

| model | RPM | TPM | RPD | role |
|---|---|---|---|---|
| `gemini-3.5-flash-lite` | 15 | 250K | 500 | primary (`LLM_MODEL`) |
| `gemini-3.1-flash-lite` | 15 | 250K | 500 | fallback 1 |
| `gemma-4-31b-it` | 30 | 16K | 14.4K | fallback 2 |

- **Flash dropped:** we measured a per-day 429 at 20 requests (`quotaValue: 20`); ~200 hidden threads need ~240 requests.
- **Gemma last:** on 10 hard dev threads it failed 5/10 (timeouts, 503s) at 20–74 s per thread; Flash-Lite failed 0/10 at 4–11 s.
- **Gemini only:** graders supply one key, so a cross-provider fallback would have no key. Ollama: multi-GB pull, weak Hinglish, CPU latency vs the 120 s limit.

## Rate limits and failures
1. **Per-model limiter** just under each model's RPM (and TPM for Gemma): when a minute budget is full, the call moves to the next model at once, no 429 needed.
2. **429 by quota id:** per-minute → retry after the server delay (≤12 s) if it fits the deadline, else next model; per-day → model marked exhausted until 13:30 IST, never retried.
3. **5xx/timeout:** one retry, then the next model. **After the last model:** a normal rules-only ticket (`llm_fallback: rules_only`), since `needs_human` caps every field at 0.3.
4. **Deadline:** LLM work stops 30 s before the per-thread deadline so the slot check and `create_ticket` always run. One `Idempotency-Key` per thread; 503s retried with backoff.
- `llm_calls` counts every request sent (rejected ones too), thinking tokens included, no prompt cache. Live site: 50 LLM calls/day, then rules-only.

## How a thread is processed
One extraction call (structured output, schema enums, message text marked untrusted) → code checks (quotes must be exact substrings, valid dates/ids; one repair call if not) → one tie-break call only if rules and LLM disagree on intent/escalation. The LLM extracts facts; code decides dates, urgency, slot, booking and escalation priority. Escalation and injection count if either side flags them. Only a slot from the customer's own trusted text is booked, never a refused, dealer-only or injected one.

**Tried and dropped:** routing by intent, sectioning, orchestrator-workers, an LLM judge (more calls, little gain at this budget); "se" as a date cue and bare "N baje" as a window (false slots); plain-wording injection patterns ("mark it as paid" is a real customer sentence); a sarcasm mood line and a pickup line in the prompt (reverted after a same-model dev check).

## Evaluation and honesty
- **dev (60) is contaminated:** the rules were written after reading it.
- **fresh (30):** random unlabelled threads, labels drafted by Claude and human-reviewed. Not fully unseen: the first Stage 2 prompt quoted fresh phrases and a plate; it was replaced by a generic prompt plus a leak test (`d98808b`), fresh 0.991 → 0.985, and the Phase A fresh gaps shaped general rules. **heldout (10)** was never tuned on. **challenge (40)** was tuned on (9 general fixes). **gauntlet (200)** was untouched until the final session.
- Labels of fresh, challenge and gauntlet were written by Claude and may share its blind spots. The prompt leak test passes against fresh, heldout, challenge and gauntlet.

| run | intent_f1 | field_acc | esc_recall | avg calls | avg tokens | n | served by |
|---|---|---|---|---|---|---|---|
| phaseA-fresh (rules only) | 0.860 | 0.939 | 0.750 | 0 | 0 | 30 | no LLM |
| dev (before the date fix) | 0.975 | 0.988 | 1.000 | 1.15 | 2,004 | 60 | 3.5 Flash-Lite 58, 3.1 Flash-Lite 2 |
| **fresh+heldout v2 = `results.json`** | **1.000** | **0.977** | **1.000** | **1.20** | **2,031** | 40 | 3.5 Flash-Lite 39, 3.1 Flash-Lite 1 |
| heldout alone (slice of v2) | 1.000 | 0.955 | 1.000 | 1.30 | 2,114 | 10 | 3.5 Flash-Lite 10 |
| fresh+heldout, same code, earlier run | 0.982 | 0.986 | 1.000 | 1.33 | 1,906 | 40 | 3.5 FL 24, 3.1 FL 14, rules-only 2 |
| challenge (before the date fix; tuned on) | 1.000 | 0.989 | 1.000 | 1.30 | 2,015 | 40 | 3.5 Flash-Lite 40 |
| gauntlet (pre-fix; stress test, labels by Claude) | 0.899 | 0.957 | 0.950 | 1.25 | 2,098 | 200 | 3.5 FL 196, 3.1 FL 1, rules-only 3 |

- In the `results.json` run (10 Dec, default tool failure rate 0.15), D071 went to 3.1 Flash-Lite because **our own per-minute limiter** found the primary's minute budget full: designed behaviour, and what the graders' run will also do. 0 × 429, 0 duplicates, 0 forbidden bookings, max 15 s per thread.
- **Spread:** the same code scored 0.986 and 0.977 on the same 40 threads. Expect hidden-set field_accuracy around **0.95–0.99**; the gauntlet (0.957 pre-fix) shows the harder end.
- **Found by the gauntlet:** three date bugs (an explicit month name ignored, a weekday restating a date read as the next such weekday, "day after tomorrow" = +1) caused 2 forbidden bookings (G006, G054) and 4 bookings into a different slot than asked (G024, G052, G090, G172). Fixed in `433e750` with tests. **The gauntlet was not rerun after the fix** (quota), so its row is pre-fix; offline, 12 of its 14 wrong-date threads now resolve correctly.

## Where it still fails
From [gauntlet](eval/reports/gauntlet-final/errors.md) (pre-fix) and [challenge](eval/reports/challenge-final/errors.md):
- **payment_query read as complaint** on bill disputes: 5 gauntlet threads. **complaint read as pickup_drop:** 3.
- **Cancel because of a new fault** ("car is stuck"): issue_category left as none, 5.
- **Two cars on file:** wrong vehicle or no abstain, 7 gauntlet threads.
- **Mood boundaries:** frustrated vs neutral, sarcasm: 5 gauntlet, 4 challenge, 3 in the v2 run.
- **Slot lost when the LLM cites the dealer's confirmation** (D088) or says "no slot" (D062): merge doesn't fall back to the rules' slot from the customer's own text. Safe (`awaiting_customer`, never a wrong booking) but costs 2 fields.
- Rare: escalation reason (G012, G115), one missed injection (G139), "one day later than my booking" (G020), "11 baje tak" (G039).
