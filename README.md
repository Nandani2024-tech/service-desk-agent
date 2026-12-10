# Munshi: the service desk that reads every WhatsApp, so your advisors don't have to

Munshi reads each customer thread (Hinglish, Hindi, English; WhatsApp and SMS; over several days) and returns one
structured ticket. It books the slot the customer actually asked for, sends angry customers and legal threats to a
human at once, and hands hidden car buyers to sales, with the exact words as evidence.

**Live:** landing page <https://munshi-v1pi.onrender.com/> · advisor cockpit <https://munshi-v1pi.onrender.com/app>
(free Render instance: the first request after ~15 min idle takes about a minute to wake up; the live site allows
50 LLM-backed `/process` calls per day, then rules-only tickets).

The brief is in [BRIEF.md](BRIEF.md); the kit's own README is kept as [README_Trackaroo.md](README_Trackaroo.md).
Design choices, honesty notes and known failures: [DECISIONS.md](DECISIONS.md).

## Quick start

```bash
cp .env.example .env        # then set LLM_API_KEY (Gemini free tier, from Google AI Studio). Never commit .env.
docker compose up --build   # starts mock-tools on :8081 and the agent on :8000
```

| variable | required | default | meaning |
|---|---|---|---|
| `LLM_PROVIDER` | yes | `gemini` | `none` (or an empty key) = rules-only mode |
| `LLM_MODEL` | yes | `gemini-3.5-flash-lite` | primary model |
| `LLM_API_KEY` | yes | (empty) | your key; never printed or logged |
| `LLM_FALLBACK_MODELS` | no | `gemini-3.1-flash-lite,gemma-4-31b-it` | same key, separate quota buckets |
| `LLM_RPM` | no | `10` | client-side limiter for models without a built-in limit |
| `LLM_DAILY_CAP` | no | `0` (no cap) | LLM-backed calls per day (live site: 50) |
| `THREAD_DEADLINE_S` | no | `100` | per-thread budget (the graders' limit is 120 s) |

Inside compose, `MOCK_TOOLS_URL` is set to `http://mock-tools:8081` for you. The stack also starts with no `.env`
at all (rules-only tickets).

```bash
curl -s -X POST http://localhost:8000/process -H "Content-Type: application/json" \
     --data-binary @dev/labelled/threads/D001.json
# -> one ticket (schema/ticket.schema.json): intent, vehicle, issue, urgency, mood, requested_slot,
#    booking {status, slot_id, ticket_id}, escalation, sales_lead {evidence}, injection_detected,
#    needs_human, usage {llm_calls, prompt_tokens, completion_tokens}
```

Other endpoints: `GET /health`, `/` (landing), `/app` (cockpit), `/api/tickets`, `/api/results`, `/api/status`.

## Architecture in brief
Full plan: [docs/02-architecture-plan.md](docs/02-architecture-plan.md) (section 8 has the measured phase B decisions).

1. **Preprocess:** order messages by time, merge channels and phones, resolve every date against the thread's `now`
   (never the wall clock), detect injected text and mark it untrusted.
2. **Rules (no LLM):** lexicons for intent, escalation (incl. Hindi/Devanagari safety words), injection, dates and windows,
   refusals ("Tuesday nahi, Thursday"), leads. Always run; they are the safety net and the 0-LLM fallback.
3. **One LLM extraction call** (structured output with the schema's enums). The LLM extracts facts and cites quotes;
   **code** decides dates, urgency, slot, booking and escalation priority. Quotes must be exact substrings
   (one repair call if not). A tie-break call runs only when rules and LLM disagree on intent or escalation.
4. **Identify:** customer by phone, then by registration; name lookup only as a last resort.
5. **Act:** check the slot; book only a slot from the customer's own trusted text (never refused, dealer-only or
   injected); full or unclear → `awaiting_customer`. Exactly one `create_ticket` per thread with an
   `Idempotency-Key` derived from `thread_id`; 503s retried with backoff (a 503 may come after the save).
6. **Rate limits:** per-model limiter under each RPM/TPM, then fallback model; a per-day 429 marks the model
   exhausted; after the last model, a normal rules-only ticket. LLM work stops 30 s before the deadline.

Measured: ~1.2 LLM calls and ~2,000 tokens per thread (target ≤3 and ≤4,000).

## Evaluation

| set | n | what it is | labels | tuned on? |
|---|---|---|---|---|
| `dev/labelled` | 60 | the kit's practice threads | the kit's | yes: rules written after reading it |
| `dev/fresh` | 30 | random sample (seed 2027) of the kit's unlabelled threads | Claude, then human-reviewed (1 fix) | partly: an early prompt quoted fresh phrases (replaced, `d98808b`); Phase A gaps shaped general rules |
| `dev/heldout` | 10 | the other 10 unlabelled threads | separate Claude chat that never saw the code | never |
| `dev/fresh-heldout` | 40 | fresh + heldout copied together, run in one reset | as above | (the `results.json` set) |
| `dev/challenge` | 40 | hard, independently written threads (injections, sarcasm, two phones, full slots…) | separate Claude chat, auto-checked | yes: 9 general fixes |
| `dev/gauntlet` | 200 | long multi-turn stress threads, slots fill up during the run | Claude, oracle-checked against the live mock tools | no; untouched until the final session |

| run | intent_f1 | field_acc | esc_recall | avg calls | avg tokens | n | served by |
|---|---|---|---|---|---|---|---|
| phaseA-fresh (rules only) | 0.860 | 0.939 | 0.750 | 0 | 0 | 30 | no LLM |
| dev (before the date fix) | 0.975 | 0.988 | 1.000 | 1.15 | 2,004 | 60 | 3.5 Flash-Lite 58, 3.1 Flash-Lite 2 |
| **fresh+heldout v2 = `results.json`** | **1.000** | **0.977** | **1.000** | **1.20** | **2,031** | 40 | 3.5 Flash-Lite 39, 3.1 Flash-Lite 1 |
| heldout alone (slice of v2) | 1.000 | 0.955 | 1.000 | 1.30 | 2,114 | 10 | 3.5 Flash-Lite 10 |
| fresh+heldout, same code, earlier run | 0.982 | 0.986 | 1.000 | 1.33 | 1,906 | 40 | 3.5 FL 24, 3.1 FL 14, rules-only 2 |
| challenge (before the date fix; tuned on) | 1.000 | 0.989 | 1.000 | 1.30 | 2,015 | 40 | 3.5 Flash-Lite 40 |
| gauntlet (pre-fix; stress test, labels by Claude) | 0.899 | 0.957 | 0.950 | 1.25 | 2,098 | 200 | 3.5 FL 196, 3.1 FL 1, rules-only 3 |

- All runs: real Gemini calls, no cache, default tool failure rate 0.15, one `/admin/reset` per set, every hard rule
  at 0 (duplicates, missing tickets, schema errors, crashes) except the pre-fix gauntlet's 2 forbidden bookings,
  fixed in `433e750` (the gauntlet was not rerun after the fix), and one 306 s thread in the earlier fresh+heldout
  run, caused by a ~5 min Docker VM freeze on the test laptop (12.9 s inside the agent; see the error log).
- D071 in the `results.json` run went to 3.1 Flash-Lite because our own per-minute limiter found the primary's
  budget full: designed behaviour, which the graders' run will also show.
- The same code scored 0.986 and 0.977 on the same 40 threads; expect hidden-set field_accuracy around 0.95–0.99,
  with the gauntlet (0.957 pre-fix) as the harder end. Labels of fresh, challenge and gauntlet were written by Claude
  and may share its blind spots.
- Per-run reports: [eval/reports/](eval/reports/) (`<run>/report.md`, `score.json`, `errors.md`); causes and fixes:
  [eval/error-log.md](eval/error-log.md).

### Reproduce
Stack up (`docker compose up`), from the repo root, `pip install -r eval/requirements.txt`. Each run needs a new
`--name` (the harness refuses to overwrite). Runs make real LLM calls: check your daily quota first.

```bash
# results.json run (about 50 LLM calls), then write results.json from its score.json
python eval/harness.py --threads dev/fresh-heldout/threads --labels dev/fresh-heldout/labels --name fh-repro --report-folder
python eval/write_results.py eval/reports/fh-repro/score.json
# dev, challenge, gauntlet (about 70 / 55 / 250 calls)
python eval/harness.py --threads dev/labelled/threads  --labels dev/labelled/labels  --name dev-repro       --report-folder
python eval/harness.py --threads dev/challenge/threads --labels dev/challenge/labels --name challenge-repro --report-folder
python eval/harness.py --threads dev/gauntlet/threads  --labels dev/gauntlet/labels  --name gauntlet-repro  --report-folder
# rules-only (phaseA-fresh): set LLM_PROVIDER=none, recreate the agent, then
python eval/harness.py --threads dev/fresh/threads --labels dev/fresh/labels --name rules-repro --report-folder
# error report for any run
python eval/error_report.py --outputs eval/outputs/<name> --labels <labels dir> --score eval/reports/<name>/score.json --out eval/reports/<name>/errors.md
# unit tests (rules, dates, act with fake 503s, schema, prompt leak test)
cd agent && python -m pytest -q
```
The phaseA-fresh row was measured on the Phase A code (`2f4fc65`); today's rules-only mode includes later rule fixes.
Robustness: restart mock-tools with `FAILURE_RATE=0.4` and rerun a set; hard rules must stay at 0
(challenge at 0.4: 0.966, all hard rules 0; see [docs/03-challenge-eval.md](docs/03-challenge-eval.md)).

## Repo map
| path | what |
|---|---|
| `agent/` | the agent (FastAPI): `app/pipeline/` (rules, merge, act, orchestrator), `app/llm/` (Gemini client, limiter, prompts), `web/` (landing + cockpit), `tests/` |
| `mock-tools/` | the kit's tool server (customer lookup, slots, tickets; slow and failing on purpose) |
| `eval/` | official `run_dev.py` / `score.py`; our `harness.py`, `error_report.py`, `write_results.py`, `reports/`, `error-log.md` |
| `dev/` | test sets (see the table above); `scripts/gauntlet/` builds and oracle-checks the gauntlet |
| `schema/` | thread and ticket JSON schemas |
| `docs/` | kit understanding, architecture plan, challenge evaluation |
| `deploy/`, `Dockerfile.deploy` | one-container image for the live site |
| `ai-logs/` | Claude Code sessions, prompts, corrections and the decisions draft ([ai-logs/README.md](ai-logs/README.md)) |
| `results.json` | the five headline numbers, written by `eval/write_results.py` from the fresh+heldout v2 run |
