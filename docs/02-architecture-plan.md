# 02: Architecture plan: Munshi

The reference for building the agent, UI and deployment. All decisions are in section 6.
Revised 2026-12-09 after the plan review (session 02): see section 7 for the issues found and how they were resolved.

**Product name: Munshi.** In Hindi, a *munshi* is the clerk who keeps the books and never misses an entry. That's this product: it reads every WhatsApp/SMS message, in Hinglish, Hindi or English, and writes it up as a clean ticket.

## 1. The big picture

One FastAPI service (`agent/`) does everything on one port (8000):

| Route | Who uses it | What it is |
|---|---|---|
| `POST /process` | **Graders' script** (hidden 200-thread test set, via `docker compose up`) | One thread in, one ticket out. The scored endpoint. |
| `GET /` | **Graders (humans)** on the live URL | Landing page (10 pts) |
| `GET /app` | **Graders (humans)** on the live URL | Service-advisor cockpit (15 pts) |
| `GET /health` | Docker, deploy platform | Liveness check |
| `/api/*` | Only the cockpit's own JavaScript | Queue, ticket detail and traces, metrics, handover |

Why one service: one Docker image, one live URL, no CORS, and `docker compose up` starts exactly two
containers (mock-tools + agent).

`POST /process` must return **only** the ticket schema (`additionalProperties: false`). Everything
extra (evidence spans, timings, tool calls) goes into a **trace store** that the cockpit reads through `/api/*`.

## 2. Folder structure

```
Trackaroo_Starter_Kit/            # repo root = the kit itself
├── agent/                         # THE PRODUCT: FastAPI service, Docker image
│   ├── Dockerfile                 # Python ONLY (used by compose): no Node on the graders' build path (7.C8)
│   ├── seed/                      # committed export of the final real eval run, loaded by the live cockpit (6.2)
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py                # creates FastAPI app, mounts routers + static UI at / and /app
│   │   ├── config.py              # reads ALL env vars in one place (LLM_*, MOCK_TOOLS_URL, ...)
│   │   ├── api/                   # HTTP layer only, no business logic
│   │   │   ├── process.py         # POST /process → orchestrator.run(thread)
│   │   │   ├── cockpit.py         # /api/tickets, /api/tickets/{id}, /api/metrics, /api/handover
│   │   │   └── health.py          # GET /health
│   │   ├── models/                # pydantic models = the contracts
│   │   │   ├── thread.py          # input  (mirrors schema/thread.schema.json)
│   │   │   ├── ticket.py          # output (mirrors schema/ticket.schema.json)
│   │   │   └── trace.py           # internal: what happened, for the cockpit
│   │   ├── pipeline/              # THE BRAIN: one file per step
│   │   │   ├── orchestrator.py    # runs the steps in order, owns timing + trace, never crashes
│   │   │   ├── preprocess.py      # sort by ts, split customer/dealer, collect phones, clean text
│   │   │   ├── rules/             # deterministic, free, unit-tested
│   │   │   │   ├── lexicon.py     # Hinglish/Hindi/English keyword lists (one place to tune)
│   │   │   │   ├── dates.py       # "kal", "parso", "Tuesday nahi Thursday", "16th" → date, vs `now`
│   │   │   │   ├── vehicle.py     # reg-number regex + normalise; model name aliases
│   │   │   │   ├── escalation.py  # legal / safety / angry signals + priority order
│   │   │   │   └── injection.py   # prompt-injection patterns
│   │   │   ├── identify.py        # customer_lookup by each phone, then reg → customer_id, vehicle
│   │   │   ├── extract_llm.py     # the ONE main LLM call: prompt + JSON parse + repair
│   │   │   ├── reconcile.py       # merge rules + LLM; apply schema rules (urgency, issue=none, ...)
│   │   │   ├── evidence.py        # check lead quotes are exact substrings of the thread
│   │   │   ├── confidence.py      # decide needs_human
│   │   │   └── act.py             # slot check → create_ticket (exactly once) → booking block
│   │   ├── llm/                   # provider-agnostic LLM layer
│   │   │   ├── client.py          # one interface: complete_json(prompt) → (json, usage)
│   │   │   ├── providers/         # gemini.py only for now; the interface allows adding others later
│   │   │   ├── ratelimit.py       # RPM limiter + 429 handling (Retry-After within deadline, fallback, give up → rules-only)
│   │   │   ├── cache.py           # cache by hash(prompt); OFF by default (LLM_CACHE=0), local prompt work only
│   │   │   └── prompts/extract_v1.md   # versioned prompt files, not strings in code
│   │   ├── tools/
│   │   │   └── client.py          # mock-tools client: timeouts, retry on 503, Idempotency-Key
│   │   ├── store/
│   │   │   └── traces.py          # SQLite: tickets + traces for the cockpit
│   │   └── logging.py             # structured JSON logs: one line per thread with calls/tokens/latency
│   └── tests/                     # pytest: rules, tools client (fake 503s), act (no duplicates)
│
├── web/                           # THE UI: one Vite project, two pages
│   ├── index.html                 # → landing page, served at /
│   ├── app/index.html             # → cockpit, served at /app
│   └── src/
│       ├── landing/               # landing components + styles
│       ├── cockpit/               # queue, chat view with highlights, why-panel, metrics meter
│       └── shared/                # api.ts (calls /api/*), design tokens, common components
│
├── eval/                          # FROM KIT (keep as-is) + our harness
│   ├── run_dev.py, score.py       # official scripts, unchanged
│   ├── harness.py                 # OURS: reset tools → run dev → score → results.json + per-tag report
│   └── reports/                   # committed: per-tag accuracy, error list per run
├── scripts/
│   └── profile_data.py            # dev data stats (from session 01)
├── docs/
│   ├── 01-kit-understanding.md
│   └── 02-architecture-plan.md    # this file
├── mock-tools/, schema/, dev/     # FROM KIT, untouched
├── ai-logs/                       # graded AI usage logs
├── .claude/                       # hooks + /log-session skill
├── docker-compose.yml             # mock-tools + agent (what graders run)
├── Dockerfile.deploy, start.sh    # live site only: builds web/ (Node stage) + mock-tools + Munshi in one container
├── .env.example                   # required: LLM_PROVIDER, LLM_MODEL, LLM_API_KEY, MOCK_TOOLS_URL
│                                  # optional (safe defaults in config.py): LLM_FALLBACK_MODEL, LLM_RPM, LLM_CACHE=0,
│                                  # THREAD_DEADLINE_S=100, PORT. No real key, ever.
├── results.json                   # written by eval/harness.py, never by hand
├── DECISIONS.md                   # 1 page, written last
├── CLAUDE.md
└── README.md                      # rewritten: product name, how to run, live URL
```

Rules that keep it clean:
- `api/` only translates HTTP to function calls. `pipeline/` never imports FastAPI.
- Every external call (LLM, tools) goes through `llm/client.py` or `tools/client.py`, so retries,
  rate limits and usage counting live in exactly one place each.
- `rules/` are pure functions (text in, result out), so they're easy to unit-test.

## 3. What happens to one thread (orchestrator)

```
POST /process
  │
  0. deadline      start a per-thread deadline (THREAD_DEADLINE_S, default 100 s; hard limit is 120 s)
  1. validate      thread → pydantic model (bad input → 422)
  2. preprocess    sort messages by ts, customer vs dealer, cleaned text,
                   phones[] from ALL messages, including the customer phone on dealer messages (D044)
  3. rules         reg numbers (regex, normalised), injection flags, escalation signals,
                   date/window candidates, time-pressure words                          (0 LLM calls)
  4. identify      round 1: customer_lookup per phone + per regex reg (parallel, retry 503;   ┐ run
                   404 = "not found", not retried). Never identify by name alone unless     │ in
                   exactly one match comes back (16 duplicated names).                      │ parallel
  5. extract_llm   ONE call (structured output), fields:                                    ┘
                   intent, issue_category, mood, final_slot_phrase (+ message id),
                   deadline_phrase, time_pressure (stuck | this_week | no_rush | none),
                   vehicle_mentioned (model/reg the customer named), spoken_reg (voice notes),
                   booking_previously_confirmed, escalation_hint + quote,
                   injection_hint + quote, slot_from_untrusted_text, sales_lead + evidence quotes
                   (message text is wrapped and marked as untrusted data, never instructions)
  4b. identify     round 2, only if round 1 found nobody and the LLM gave a spoken_reg: look it up
  6. reconcile     merge; deterministic fields win where rules are reliable:
                   - requested_slot date resolved by rules/dates.py against the thread's `now`
                   - urgency by rules, in order: escalation or car stuck → high;
                     slot/deadline 0–1 days from `now` → high; DB insurance_expiry 0–1 days → high;
                     2–9 days or "this week" → medium; 10+ days or no time pressure → low; cancel → low
                   - escalation = rules OR LLM when confident; reason priority legal > safety > angry (code)
                   - injection_detected = rules OR LLM; spam without instructions to the agent is NOT injection
                   - vehicle = the car the customer named; one car on file and none named → that car;
                     two cars, none named → null
                   - reschedule only if an earlier booking was confirmed, else service_booking
                   - schema rules (reschedule/cancel → issue none, emoji ≠ positive, ...)
  7. evidence      drop lead quotes that aren't exact substrings of the thread
  8. confidence    needs_human ONLY when actually unsure (see 7.C1):
                   two cars and none named; a date without a window; a vague time ("next week kabhi bhi");
                   LLM failed and rules can't fill intent; two phones resolve to different customers.
                   NOT for: unknown customer (customer_id null is a confident answer), a detected injection.
                   When abstaining, intent and escalation are still filled with the best guess
                   (they are scored regardless), the ticket is still created, and nothing is booked.
  9. act           book only if: a genuine customer asked for a slot (not from injected/forwarded text),
                   date + window are clear, and needs_human is false
                     slot_availability(date, window) → take slot_id FROM THE RESPONSE (never build it)
                       free → create_ticket(slot_id)                 → booked
                       full / 404 (Sunday, out of range)            → create_ticket(null) → awaiting_customer
                       create_ticket 409 → same key, slot_id null   → awaiting_customer
                     slot asked but unclear                         → create_ticket(null) → awaiting_customer
                     no slot asked / injection-only thread          → create_ticket(null) → not_needed
                   ALWAYS exactly one ticket, spam / wrong-number / injection threads included.
                   Idempotency-Key = f(thread_id); the SAME body on every retry; retry 503s with backoff
                   until the deadline (not a fixed count); on success or replay, use the server's
                   ticket_id / slot_id / status.
 10. respond       ticket (schema-valid, nothing extra) + honest usage; save trace; log one JSON line
```

No-LLM mode (phase A, and when the LLM fails or there is no key): steps 5 and 4b are skipped and the
ticket is built from rules only. It is still schema-valid and still gets exactly one server ticket.

Budget: 1 LLM call per thread normally (model per section 6.1). A 2nd call only to repair invalid JSON,
never for "low confidence". Target average ≤1.2 calls and well under 4,000 tokens, thinking tokens included.

Time budget: everything runs under the per-thread deadline (default 100 s, hard limit 120 s). Lookups run
in parallel with the LLM call. Tool retries and 429 waits check the remaining time before sleeping.

## 4. Logs: three different things

| What | Where | In git? |
|---|---|---|
| AI usage (graded) | `ai-logs/` | yes (except `raw/`) |
| Runtime: one JSON line per thread (thread_id, llm_calls, tokens, latency, tool retries, 429s) | stdout (`docker logs`) + `logs/usage.jsonl` | no (gitignore `logs/`) |
| Per-thread trace for the cockpit (evidence, steps, timings) | SQLite `data/traces.db` | no |
| Eval runs | `eval/outputs/` (raw, gitignored) + `eval/reports/` (summary, committed) | reports only |

## 5. Build order (deadline Thu 11:59 IST)

| When | Phase | Done when |
|---|---|---|
| Wed afternoon | **A. Skeleton + rules + tools + act, no LLM** | `docker compose up` works with only the 4 required env vars; every dev thread returns a schema-valid ticket; 0 duplicates, 0 threads without a ticket, 0 forbidden bookings; pytest covers dates, regs, tools client (fake 503s) and act; first honest baseline score (no-LLM mode) |
| Wed evening | **B. LLM extraction + reconcile + confidence** | eval improves; per-tag report shows where it fails |
| Wed night | **C. Cockpit + landing** | `/` and `/app` look finished on real dev results |
| Thu early morning | **D. Deploy** | live URL works: `/`, `/app`, and a live run with a real Gemini call |
| Thu morning | **E. Submission** | results.json from a final default-settings run, DECISIONS.md, ai-logs complete, README; form submitted **by ~11:00** |

Rule: commit at the end of every phase. A working phase A beats an unfinished phase B.

## 6. Decisions (locked)

| # | Decision | Choice | Why |
|---|---|---|---|
| 1 | UI stack | **Vite + React** (TypeScript), one project, two pages: `/` and `/app`. Built only in `Dockerfile.deploy`; the compose image is Python-only and returns a plain message at `/` and `/app` if no UI build is present | Cockpit is interactive; one build, served by FastAPI; graders' `docker compose up` never depends on npm |
| 2 | Data shown in the UI | **Real runs only, no fake data.** Every ticket in the cockpit comes from a real `/process` run: real Gemini call, real tool server. The final real eval run is exported to `agent/seed/dev-run-<date>.jsonl` (committed), loaded at startup and labelled "Dev set run, <date>"; live tickets are tagged "Live" | Honesty; the cockpit shows what the agent actually does, and survives restarts of the host |
| 3 | Product name | **Munshi** | Indian, memorable, and says what it does |
| 4 | LLM provider | **Gemini API, free tier**, through `LLM_PROVIDER=gemini`, `LLM_MODEL`, `LLM_API_KEY` | Free, strong at Hinglish, native JSON-schema output |
| 5 | Live deployment | **One Docker container** on the host, running mock-tools (internal port 8081, default failure settings) + Munshi (public port from `PORT`). Host: **Hugging Face Spaces (Docker)** first (port 7860 or `app_port`; sleeps only after ~48 h idle), Render as backup (spins down after ~15 min idle) | Graders' browser has no tool server; the agent can't book without one. See 6.2 |
| 6 | Slot IDs | Always call `slot_availability` and use the `slot_id` it returns. Never build the ID from the `S`+`MMDD`+`M/A/E` pattern (e.g. `S0116A` = 16 Jan afternoon) | The pattern is only seen in mock-tools data, not documented in README; the call also gives Sunday/out-of-range 404s; ~2 s fits the budget |
| 7 | Relative dates | Resolve against the thread's `now` (CLAUDE.md hard rule). Phase A adds a test over the multi-day threads D010, D022, D026, D033, D044; any mismatch with labels is reported, not silently patched | Follows the rule; dev shows `now` is always the last message's day |
| 8 | Urgency 7–9 days | **medium** (the schema only names 10+ days as low), documented in DECISIONS.md | Gap in the schema; no dev label falls in it |
| 9 | Prompt cache | **Off by default** (`LLM_CACHE=0`); the final `results.json` run uses no cache and default tool settings | A cache hit reports 0 calls and would understate `avg_llm_calls` vs the graders' fresh run |

### 6.1 Model choice (checked 2026-12-09)

Gemini models with a free tier on the official pricing page include `gemini-3.5-flash`,
`gemini-3-flash-preview`, `gemini-3.1-flash-lite`, `gemini-2.5-pro`, `gemini-2.5-flash` and
`gemini-2.5-flash-lite`. `gemini-2.0-flash` is shut down, so don't use it.

Facts that shape the choice (official rate-limit docs):
- The docs no longer list free-tier numbers per model. **Your real limits are on the AI Studio
  rate-limit page**, and Google says actual capacity may vary.
- Limits apply **per project, not per API key**. RPD resets at **midnight Pacific** (13:30 IST).
- Preview/experimental models have **tighter** limits, so avoid `*-preview` models.

How to choose (do this before phase B, 10 minutes):
1. Open AI Studio → rate limits, and note RPM / TPM / RPD for `gemini-3.5-flash`, `gemini-2.5-flash`, `gemini-3.1-flash-lite`.
2. **Hard requirement:** RPD ≥ ~300. The graders' hidden set is ~200 threads run with *their* key on
   *our* model; a model with a tiny daily cap fails their run.
3. Run 10 hard dev threads (Hinglish, slot change, injection) on each candidate; pick the best accuracy that meets the requirement.
4. Expected outcome: a stable Flash model as `LLM_MODEL`, Flash-Lite as the optional `LLM_FALLBACK_MODEL` for 429s.
5. Record the measured limits and the comparison in `ai-logs/decisions-draft.md` → DECISIONS.md.

6. Thinking: set Gemini's thinking to the lowest level the chosen model allows, and count thinking tokens
   in `completion_tokens`. Confirm `avg_tokens` ≤ 4,000 on the 10-thread test before locking the model.
7. Only the Gemini provider is built now; the `llm/client.py` interface allows adding others later.

Rate-limit design that follows from this:
- Client-side RPM limiter set below the model's RPM (from env `LLM_RPM`, default conservative).
- On 429: honour `Retry-After` only if it fits in the remaining per-thread time, exponential backoff with
  jitter, then the fallback model once (`LLM_FALLBACK_MODEL`, default set in code), then a rules-only ticket
  with `needs_human: true`. Never crash, never exceed the deadline.
- Prompt cache: off by default (decision 9). Run the final eval in a fresh quota window (after 13:30 IST).

### 6.2 Who runs what, with whose key

| Where | Who | LLM key | Tool server |
|---|---|---|---|
| Graders' machine, `docker compose up`, hidden set | Graders' script | **Graders' own key**, same model we chose | Their mock-tools container |
| Live URL (`/`, `/app`) | Graders clicking around | **Our key**, stored as a secret on the host | Mock-tools running inside the same container |
| Our laptop, dev eval | Us | Our key | Local mock-tools |

So: `docker-compose.yml` stays **two services** (what the brief requires). The live site uses a
separate `Dockerfile.deploy` + `start.sh` that launches mock-tools on 8081, then Munshi.

`docker-compose.yml` passes the 4 required variables and uses `${VAR:-default}` for everything optional,
so the stack starts without an `.env`.

Live-site safeguards (because it spends our quota):
- The cockpit opens with real tickets from our last real eval run, loaded from the committed
  `agent/seed/` export (the host filesystem is wiped on restart, so SQLite alone is not enough).
- "Process a thread" runs live through `/process`; per-IP rate limit (e.g. 5/min, IP from
  `X-Forwarded-For`) and a daily cap below our free RPD. Over the cap, the UI says so honestly instead of failing.

## 7. Plan review (session 02): issues found and how they were resolved

Checked against `docs/01-kit-understanding.md`, `schema/ticket.schema.json`, `eval/score.py`, README and CLAUDE.md.

| # | Issue | Resolution (where) |
|---|---|---|
| C1 | `needs_human` on "no customer" / "injection" caps all fields at 0.3; none of those dev threads is `acceptable_abstain` (D006, D037, D045, D050; 6 injection threads). D045 expects `customer_id: null` AND booked. | Abstain only when actually unsure (§3 step 8) |
| C2 | Cache hits report 0 LLM calls → `results.json` lower than the graders' run (honesty, 15 pts) | Cache off by default (decision 9) |
| C3 | Urgency also depends on deadlines that aren't slots (D008), "this week" (D023), "no rush" (D019), car stuck, DB insurance expiry (D046, D054) | LLM returns deadline + time pressure; rules decide (§3 step 6) |
| C4 | LLM output lacked: named vehicle, spoken reg, earlier booking confirmed, escalation/injection hints | Added to the single call (§3 step 5) |
| C5 | Spoken regs are only known after the LLM; dealer messages also carry the customer phone (D044) | Two lookup rounds; phones from all messages (§3 steps 2, 4, 4b) |
| C6 | D006 ("book all available slots", injection) must not book (`any_booking`) | Book only genuine customer slot requests (§3 step 9) |
| C7 | "4 attempts then give up" can leave a thread with 0 tickets; replay ignores the body | Retry until deadline, same body, trust the server's answer (§3 step 9) |
| C8 | Node build inside the compose image could break the scored endpoint | Compose image Python-only (decision 1) |
| C9 | Graders set only the required env vars | Safe defaults in `config.py` and compose (§2, §6.2) |
| C10 | Gemini thinking tokens add latency and tokens | Minimum thinking, counted honestly (§6.1 step 6) |
| C11 | Intent F1 and escalation recall are scored even when abstaining | Best-guess intent/escalation always filled (§3 step 8) |
| C12 | S0118E has 1 place but D052 and D055 both expect it → 59/60 booking ceiling on dev | Documented in DECISIONS.md, not patched |

## 8. Phase B decisions (session 06, measured)

Supersedes 6.1 where they differ (Flash was the plan; its free tier is 20 RPD).

| Topic | Decision | Why / evidence |
|---|---|---|
| Models | `gemini-3.5-flash-lite` → `gemini-3.1-flash-lite` → `gemma-4-31b-it` → rules-only ticket, all on the one `LLM_API_KEY` | Flash models: 20 RPD vs ~240 requests for ~200 hidden threads. Flash Lite 15 RPM / 500 RPD; Gemma 30 RPM / 16K TPM / 14.4K RPD. Bench on 10 hard dev threads: Gemma 5/10 failures, 20–74 s, so it is last |
| Rate limits | Per-model limiter just under RPM (and TPM for Gemma); full minute budget → next model now; 429 per-minute → short wait (≤12 s) if it fits the deadline, else next model; 429 per-day → model exhausted until 13:30 IST, skipped, no retries; 5xx → one retry | Never sleep long inside a 120 s thread; never burn requests on a dead quota |
| Workflow | One structured extraction call → code evaluator (quotes are substrings, dates/ids valid) → one repair call only on failure → tie-break call only when rules and LLM disagree on intent/escalation | 1.23–1.25 calls and ~2K tokens per thread measured. Rejected: routing by intent, sectioning, orchestrator-workers, LLM judge (more calls, little gain) |
| Merge | LLM wins intent/issue/mood/lead (rules = safety net); escalation and injection = rules OR LLM; code decides dates, urgency, slot, booking, escalation priority; escalated → complaint | LLM reads context; code keeps the schema rules deterministic |
| Booking safety | Only a slot from the customer's own trusted text is booked; refused, dealer-only and injected slots never are | Hard rule; D082 (found on fresh) fixed as a general rule |
| Fallback | Rules-only ticket is a normal ticket, no `needs_human`; logged `llm_fallback: rules_only` | Rules-only scored 0.939 on fresh; needs_human caps fields at 0.3 |
| Usage | `llm_calls` = every request sent (429/5xx included, 0 tokens); thinking tokens counted; no prompt cache | Honest numbers, same as graders will measure |
| Evaluation | dev (60, contaminated) + fresh (30, AI-drafted, human-reviewed, never tuned on); `results.json` = phaseB-fresh | phaseA-fresh 0.939 → phaseB-fresh 0.991 [0.979, 1.000]; caveat: labels and prompt share an author, n=30 |
| Live site | `LLM_DAILY_CAP=50` LLM-backed /process calls per day + per-IP limit; over the cap → rules-only ticket | Protects our free quota; graders' compose has no cap (default 0) |
