# DECISIONS

Munshi, a service desk agent for Sharma Motors. Full working notes are in `ai-logs/decisions-draft.md` and `docs/02-architecture-plan.md`.

## Model and provider
Free tier, one key. Limits are from our AI Studio rate-limit page on 2026-12-09. API ids come from `models.list`.

| model | RPM | TPM | RPD | role |
|---|---|---|---|---|
| `gemini-3.5-flash-lite` | 15 | 250K | 500 | primary (`LLM_MODEL`) |
| `gemini-3.1-flash-lite` | 15 | 250K | 500 | fallback 1 |
| `gemma-4-31b-it` | 30 | 16K | 14.4K | fallback 2 |
| all Flash models, 2.5 Flash Lite | – | – | 20 | dropped |

- **Flash dropped:** we measured a per-day 429 at 20 requests (`quotaValue: 20`). About 200 hidden threads need about 240 requests, so Flash would fail the graders' run after roughly 20 threads.
- **Gemini only:** graders supply one key, so a fallback to another provider would have no key. Ollama was rejected too: it needs a multi-GB model pull, its Hinglish is weak, and CPU latency doesn't fit the 120 s limit.
- **Gemma stays last.** On 10 hard dev threads it failed 5 of 10 times (timeouts or 503s) and took 20–74 s per thread. Flash Lite failed 0 times and took 4–11 s.

## Rate limits and failures
1. **Per-model limiter.** Each model has a limiter set just under its RPM (and TPM for Gemma). When a model's minute budget is full, the request moves to the next model immediately.
2. **429s are classified by quota id.**
   - Per-minute: retry after the server's delay (up to 12 s) or after a jittered backoff, but only if it fits the deadline. Otherwise move to the next model.
   - Per-day: the model is marked exhausted until 13:30 IST, skipped on every later thread, and never retried.
3. **5xx or timeout:** one retry, then the next model.
4. **After the last model:** a **rules-only ticket**. It's a normal ticket with no `needs_human` (rules-only scored 0.939 on the fresh set, and `needs_human` caps every field at 0.3). It's logged as `llm_fallback: rules_only`.
5. **Deadline:** LLM calls stop 30 s before the per-thread deadline, so the slot check and `create_ticket` always run.
- **What gets logged:** the model that served each thread is recorded. `llm_calls` counts every request sent, including rejected ones (which have 0 tokens), and thinking tokens are counted. There is no prompt cache, so every number comes from real calls.
- **Live site:** capped at 50 LLM-backed `/process` calls per day.

## How a thread is processed
1. **One extraction call.** It uses structured output with the schema's enums, and message text is marked as untrusted. The LLM extracts facts; code decides dates, urgency, slot, booking and escalation priority.
2. **Code checks the answer.** Quotes must be exact substrings of the thread, and dates and message ids must be valid. If a check fails there is **one repair call**; anything still failing is dropped.
3. **Tie-break.** If the rules and the LLM disagree on intent or escalation, one tie-break call decides.
- **Who decides each field:** the LLM wins on intent, issue, mood and lead, with the rules as a safety net. Escalation and injection count if either the rules or the LLM flags them.
- **Bookings:** only a slot from the customer's own trusted text is ever booked. A slot that was refused, offered only by the dealer, or appears inside injected text never is.
- **Rejected designs:** routing by intent, sectioning, orchestrator-workers, and an LLM judge. They cost more calls for little gain at this budget; details are in the draft.

## Evaluation and honesty
- **The dev set (60) is contaminated:** the rules were written after reading it.
- **Fresh set (30):** a random sample (seed 2027) of the unlabelled threads. The labels were drafted by Claude without running the agent, then human-reviewed (one correction). Nothing is tuned on it.
- **Caveat:** the same AI drafted these labels and the prompt, so they may share blind spots, and n=30 is small.

| run | intent_f1 | field_acc (95% CI) | esc_recall | avg calls | avg tokens | model mix |
|---|---|---|---|---|---|---|
| phaseA-dev (rules) | 1.000 | 0.997 | 1.000 | 0 | 0 | none |
| phaseA-fresh (rules) | 0.860 | 0.939 | 0.750 | 0 | 0 | none |
| phaseB-dev | 0.975 | 0.988 [0.977, 0.995] | 1.000 | 1.25 | 1,956 | 3.5 FL 59, 3.1 FL 1 |
| **phaseB-fresh** | **1.000** | **0.991 [0.979, 1.000]** | **1.000** | **1.23** | **1,997** | 3.5 FL 30 |

`results.json` holds the phaseB-fresh numbers. All four runs had 0 duplicates, 0 missing tickets, 0 forbidden actions and 0 invalid outputs.

## Where it still fails
- **Mood edges:** a polite "thanks" read as positive; annoyance read as neutral.
- **Issue on complaints:** set to none when it should be body_paint or other.
- **Reschedule vs first booking:** when a slot was "available" but never confirmed (D022).
- **A part price read as an accessory lead** (D038).
- **D055 can't be fixed:** two dev labels expect the last place in the same slot, so whichever runs second gets a 409.
