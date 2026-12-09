# Session 02: plan-review

| | |
|---|---|
| **Date** | 2026-12-09 |
| **Tool** | Claude Code (model: Claude Opus 5.5, `claude-opus-5-5`) |
| **Transcript** | [transcripts/02-plan-review.txt](../transcripts/02-plan-review.txt) |

## Goal
Have the AI review my architecture plan for the agent (`docs/02-architecture-plan.md`, product name "Munshi") against the
facts measured in session 01, before writing any code. Find conflicts with the schema and scoring rules, find risks in my
locked decisions, resolve them, and confirm we're ready for phase A.

## What I asked the AI to do
1. **(Direction + constraints)** Read my plan together with `CLAUDE.md` and `docs/01-kit-understanding.md`, **without writing
   any code**, then:
   - restate in 5–8 lines what it understood: the routes and who uses each, the per-thread pipeline, what `/process` may and
     may not return, where the UI lives and how it's served, and how the live deployment differs from docker-compose;
   - list everything in the plan that **conflicts** with the 01 findings (schema rules, `score.py` metrics, tool behaviour,
     dev data), or that the plan doesn't cover but scoring depends on, **citing file and field/line** for each;
   - list doubts/risks with my locked decisions (UI stack, real-runs-only data, Gemini free tier + rate limits,
     single-container deploy, the 1-LLM-call budget): the concern, why it matters for the score, and a suggested change.
     If it agreed with a decision, it had to say so in one line. **"Don't invent problems."**
   - ask the questions it needed answered before phase A, then stop.
2. **(Direction)** Asked for concrete solutions to every issue, risk and question, and told it to **stick to the
   instructions and must-haves in the starter repo and not ignore any of them**. Also asked what `S+MMDD+M/A/E` means.
3. Asked it to update `docs/02-architecture-plan.md` with the agreed solutions and tell me whether we're ready for phase A.
4. `/log-session 02-plan-review`.

## What the AI produced
- Review (in chat): 12 issues C1–C12, each with evidence. Key ones:
  - C1: "needs_human on unknown customer / injection" caps every field at 0.3; none of those dev threads is
    `acceptable_abstain`, and D045 expects `customer_id: null` and also `booked`.
  - C2: the prompt cache would report 0 LLM calls and understate `results.json`.
  - C3: urgency also depends on deadlines that aren't slots, plus DB insurance expiry.
  - C6: D006 must never book (`any_booking`).
  - C7: capped `create_ticket` retries can leave a thread without a ticket.
  - C8: a Node build inside the compose image could break the scored endpoint.
- It also covered the 5 locked decisions (it agreed with all of them, each with a concrete safeguard) and asked 6 questions.
- Solutions, mapped to the repo must-haves, plus the explanation of slot IDs: `S` + month/day + M/A/E window, e.g.
  `S0116A` = 16 Jan afternoon. This format is seen only in mock-tools data; README doesn't document it.
- Files: `docs/02-architecture-plan.md`:
  - added the per-thread deadline, two lookup rounds, the extra LLM fields, the rules-based urgency order, the narrowed
    `needs_human` policy, the booking guard and the ticket guarantee to §3;
  - added the no-LLM mode;
  - made the phase A "done when" stricter;
  - added locked decisions 6–9 and the new §7 review table;
  - fixed the folder root name.
- Commits: `a34dd88 docs: add Munshi architecture plan, revised after plan review`. Only the plan file was committed; my
  `.gitignore` edit and the hook-written `prompts.md` were left alone.

## Where I corrected or overrode the AI
- When the AI's first reply listed problems, risks and open questions but left most solutions implicit, I redirected it:
  give a concrete solution for every item, and check each against the starter repo's must-haves so nothing in README,
  BRIEF or CLAUDE.md gets dropped. The AI then gave a solution table for each item, naming the must-have it protects.
- I asked it to explain `S+MMDD+M/A/E` in plain words instead of shorthand.
- No AI output was rejected outright. I accepted its recommended answers to all 6 questions as written into the plan.

## Decisions made
- `needs_human` only when actually unsure: two cars and none named, a date without a window, a vague time, LLM failure with
  no rules intent, or conflicting identity. Never just for an unknown customer or a detected injection.
  Reason: `score.py` gives 0.3 per field on non-abstain threads.
- Intent and escalation are always filled with a best guess, even when abstaining. Reason: they are scored regardless.
- Prompt cache off by default (`LLM_CACHE=0`); final `results.json` run with no cache and default tool settings.
  Reason: honest `avg_llm_calls`.
- Urgency decided by rules from slot/deadline distance, time pressure, escalation and DB insurance expiry; 7–9 days = medium
  (a gap in the schema).
- Always use the `slot_id` returned by `slot_availability`; never build it from the pattern. Reason: the pattern isn't documented.
- Book only genuine customer slot requests (not from injected or forwarded text) and only when not abstaining.
- `create_ticket` retries 503s until the per-thread deadline (100 s) with the same key and body, and uses the server's reply.
  Reason: 0 threads without a ticket, 0 duplicates.
- Compose `agent/Dockerfile` is Python-only; the UI is built only in `Dockerfile.deploy`. Reason: graders' `docker compose up`
  must never depend on npm.
- Optional env vars get safe defaults; graders need only the 4 required ones.
- Gemini only for now, thinking at minimum and counted in `completion_tokens`.
- Hosting on HF Spaces first, Render as backup.
- Live cockpit seeded from a committed export of the real final eval run (`agent/seed/`).
- Relative dates resolve against the thread's `now`; a phase A test on D010/D022/D026/D033/D044 checks this against labels.

## Verification
- Labels checked by reading the files: D045 expects `customer_id: null` + `booked/S0115E`; D006 expects `other` + `not_needed`
  with `any_booking` forbidden; D008's note says "kal subah" is a deadline (urgency high).
- Environment check for phase A:
  - Docker engine **not running**;
  - Python 3.11.0;
  - `venv/` is missing `requests`, `jsonschema`, `fastapi`, `httpx`;
  - ports 8000 and 8081 free;
  - no `.env`.
- No code was written and no eval was run this session.

## Open issues / next session
- Start Docker Desktop, then phase A: skeleton, rules, tools client, act, no-LLM mode; baseline with `run_dev.py` + `score.py`.
- Install the agent and eval dependencies into `venv/` at the start of phase A.
- Create `.env` with the Gemini key myself before phase B (never in chat).
- Check the relative-date rule on the 5 multi-day threads in phase A.
- Model choice (§6.1: AI Studio limits, 10-thread comparison) before phase B.
