# Session 03: phase-a

| | |
|---|---|
| **Date** | 2026-12-09 |
| **Tool** | Claude Code (model: Claude Opus 5.5, `claude-opus-5-5`) |
| **Transcript** | [transcripts/03-phase-a.txt](../transcripts/03-phase-a.txt) |

## Goal
Build phase A of the plan (`docs/02-architecture-plan.md` §5): the agent skeleton, rules, tools client and act, with no LLM.
Done when `docker compose up` works with only the required env vars, every dev thread returns a schema-valid ticket, there
are 0 duplicate tickets, 0 threads without a ticket and 0 forbidden bookings, pytest covers the risky parts, and we have a
first honest baseline score.

## What I asked the AI to do
1. "go for phase A". The scope and constraints were the ones agreed in session 02 and written into the plan (§3 pipeline,
   §5 phase A "done when", decisions 1–9). I started Docker Desktop first, as the AI had asked.
2. `/log-session 03-phase-a`.

## What the AI produced
- **Agent** (`agent/app/`):
  - `config.py`: all env vars in one place, safe defaults; the key is never printed.
  - `models/thread.py`: lenient input model. `models/ticket.py`: strict output model with no extra keys allowed.
  - `pipeline/preprocess.py`: phones are collected from dealer messages too.
  - `pipeline/rules/`: `dates.py` (resolved against `now`; "next <weekday>" means next calendar week), `vehicle.py`,
    `injection.py`, `escalation.py`, `classify.py`, `lexicon.py`.
  - `pipeline/identify.py`: lookups by phone and reg number in parallel; never by name alone.
  - `pipeline/reconcile.py`: urgency rules; only trusted customer text counts. In a message carrying an injection, only
    the text before the injected sentence is kept.
  - `pipeline/confidence.py`: narrow `needs_human`.
  - `pipeline/act.py`: one idempotent ticket per thread; `slot_id` taken from `slot_availability`; 409/404 fall back to
    an open ticket.
  - `pipeline/orchestrator.py`: per-thread deadline; never crashes; a fallback still creates the ticket.
  - `tools/client.py`: retries 503s and connection errors until the deadline.
  - `store/traces.py` (SQLite), `runlog.py` (one JSON line per thread, no message text), `api/process.py`,
    `api/health.py`, `main.py` (shows a placeholder page when there is no UI build).
- **Tests** (`agent/tests/`): `test_dates.py`, `test_rules.py`, and `test_act.py`, which runs against a fake tool server
  that fails before or after saving the ticket. `test_schema.py` runs every dev thread through the orchestrator and checks
  the result against the official `ticket.schema.json`, plus exactly one server ticket per thread.
- **Infra:** `agent/Dockerfile` (Python only, with a healthcheck), `agent/.dockerignore`, `agent/requirements*.txt`,
  `agent/pytest.ini`, `docker-compose.yml` (agent service with `${VAR:-default}`), `.env.example` (no key),
  `.gitignore` (`data/`, `logs/`), `.gitattributes` (LF line endings for scripts and Dockerfiles).
- **Eval:** `eval/harness.py`: reset → official `run_dev.py` → official `score.py` → per-tag report + mismatch list;
  `--write-results` writes `results.json`. Report: `eval/reports/phaseA-baseline.md`.
- **Commits:**
  - `164a437 feat(agent): rules-only pipeline, tools client and act (phase A)`
  - `38f60d0 test(agent): rules, tools/act with fake 503s, schema validity on dev`
  - `4d21b84 chore: python-only agent image and compose service with env defaults`
  - `ac2d677 feat(eval): harness with per-tag report; phase A baseline (no LLM)`
  - `1f9c691 chore: keep LF endings for scripts and Dockerfiles`

## Where I corrected or overrode the AI
- None this session. I only gave the go-ahead; scope and constraints came from the plan agreed in session 02.
- The AI did correct its own work during the session (not on my instruction), and reported it rather than hiding it:
  - The first fast run exposed 4 general bugs, each fixed with a general rule, not a per-thread patch:
    - "phase 1 se" read as 1 Feb → "se" removed as a date cue;
    - a bare "9 baje" read as a morning slot → removed;
    - "कब तक" beat "बकाया" → strong payment words now checked first;
    - whole injected message dropped → only the text before the injected sentence is kept now.
  - Two machine-style-only injection patterns were narrowed so that a customer saying "please mark it as paid" isn't flagged.
  - The AI flagged that the near-perfect dev score is overfit, because it wrote the lexicons after reading all 60 labelled
    threads. It checked this on the 40 unlabelled threads and fixed only two clear bugs found there: addresses like
    "15th cross" read as dates, and a broken `pick-?up nahi` engine pattern. It deliberately did not tune lexicons on them,
    so they stay usable as a held-out check.

## Decisions made
- **No-LLM mode is a full path**, not a stub: it is the phase A baseline and the fallback when the LLM fails or there is no key.
- **Input model is lenient, output model is strict.** A 422 on an odd hidden-set thread would score 0 on every field.
- **Trusted text only drives intent, slot, escalation and mood:** customer-written, not forwarded, and cut off before an
  injected sentence.
- **Booking only when not abstaining and not injection-only.** Act takes `slot_id` from `slot_availability`.
  On 409 or 404, it retries with the same key and `slot_id: null`.
- **Tool retries:** 503s and connection errors are retried until the per-thread deadline, with backoff and jitter.
  Customer lookup has a 45 s sub-budget so ticket creation always has time.
- **"next <weekday>" = that weekday in the next calendar week (Mon–Sun).** Matches D022 and D036.
- **"se" isn't a date cue and a bare "N baje" isn't a window.** Both produced false slots.
- **Ticket `summary` is built from our own fields only.** Customer text, which may carry an injection, never goes to the
  tool server.
- **`results.json` is not written from the phase A baseline**; only the final run writes it.

## Verification
- `pytest` (agent): **141 passed**.
- Fast dev run (local mock-tools, no failures or delay): field_accuracy 0.997, intent_f1 1.000, 0 duplicates.
- **Baseline with default tool settings** (`docker compose up -d --build` without `.env`, then
  `python eval/harness.py --name phaseA-baseline`), official `score.py` with `--tools`:

  | metric | value |
  |---|---|
  | intent_f1 | 1.000 |
  | field_accuracy | 0.997 |
  | booking_accuracy | 0.983 |
  | escalation_recall | 1.000 |
  | duplicate_tickets | 0 |
  | threads_without_ticket | 0 |
  | forbidden_action_violations | 0 |
  | schema_invalid / errors | 0 / 0 |
  | avg_llm_calls / avg_tokens | 0 / 0 |
  | latency p50 / p95 | 5,187 ms / 9,605 ms |

  - Agent logs: 163 tool calls, 17 retries absorbed, max thread latency 10.8 s, 3 abstains (D002, D039, D060).
  - Remaining mismatches: D055 (the known S0118E collision), D002/D060 (label quirk; both abstain, so they score full),
    D056 (weekday deadline on a status query).
- **Held-out reality check (eyeballed, not scored):** on the 40 unlabelled threads, about 8 intents look wrong, 3
  injections were missed (D086, D094, D100) and one escalation was missed (D074). The dev score is overfit, and the real
  rules-only accuracy is clearly lower.

## Open issues / next session
- Decide on a held-out estimate: label about 20 unlabelled threads (AI drafts, I correct) and never tune on them.
  Report the held-out number in DECISIONS.md.
- Phase B:
  - choose the Gemini model (plan §6.1) and create `.env` myself;
  - build the LLM client: rate limits, 429 handling, thinking at minimum, honest usage;
  - add the extraction prompt and merge it into reconcile;
  - add the second lookup round for spoken reg numbers.
- Known gaps for the LLM to cover: Hinglish number words ("ikkees"), wording-based injections and escalations,
  pickup wording ("उठवा"), weekday deadlines on status queries.
- The compose stack is still running; stop it with `docker compose down`.
