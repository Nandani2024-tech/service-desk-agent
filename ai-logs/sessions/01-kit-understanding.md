# Session 01: kit-understanding

| | |
|---|---|
| **Date** | 2026-12-09 |
| **Tool** | Claude Code (model: Claude Opus 5.5, `claude-opus-5-5`) |
| **Transcript** | [transcripts/01-kit-understanding.txt](../transcripts/01-kit-understanding.txt) |

## Goal
Understand the starter kit completely before any agent code: verify how the mock tool server really behaves, turn the schema
into concrete rules with dev examples, understand exactly how scoring works, and profile the dev data. Output: one reference doc
to reread while building.

## What I asked the AI to do
1. **(Direction + constraints)** I first shared my own manual tool tests (phone/reg/name lookup, whole-day/window/Sunday/out-of-range
   slots, 409 on a full slot, a 503 after commit + idempotent replay, duplicates without a key). Then I asked the AI to verify and
   extend them, with **no agent code this session**, only understanding for planning:
   - Run `mock-tools/app.py` from the venv, repeat my experiments, then call each route ~30× with **default** settings. Measure
     the 503 rate and min/avg/p95 latency per route, and the create_ticket `failed_before_commit` vs `failed_after_commit` split.
     Call `/admin/reset` at the end and **leave no servers running**.
   - Turn every field description in `ticket.schema.json` / `thread.schema.json` into a rule, backed by a real dev example
     (thread id + message + label value).
   - Explain exactly how every metric in `eval/score.py` / `run_dev.py` is computed, and which keys `score.py --json` prints
     (results.json must use them).
   - Profile the dev data **with a script (real numbers, not estimates)**: label distributions, leads/injection/abstain/forbidden
     counts, tag counts, cross-channel / multi-phone / voice / forwarded counts.
   - Write `docs/01-kit-understanding.md` with fixed sections. State facts, not guesses, and put anything unclear under Open questions.
   - **Keep scripts in a scratch folder, not the repo.** End with a 5-line summary and stop.
2. `/log-session kit-understanding`.

## What the AI produced
- Files:
  - `docs/01-kit-understanding.md`: tool behaviour + measured metrics, field rules with dev examples, scoring formulas and their
    design implications, the dev data profile, traps & edge cases, and 11 open questions.
  - Scratch only (outside the repo, as asked): `experiments.py`, `bench.py`, `profile_dev.py`, and outputs, in the session scratchpad.
- Commits: none (doc not yet committed).

## Where I corrected or overrode the AI
- None this session. My prompt set the constraints up front (no agent code, default settings, scripts outside the repo, no
  servers left running), and the AI followed them.
- Things the AI caught that differed from my prompt or the kit docs, which I should know about:
  - I said the venv is `.venv`, but it is actually `venv/`. It also lacks `requests`/`jsonschema` (needed by `eval/`), so the AI used stdlib
    `urllib` instead of modifying the venv.
  - Port 8081 was still held by **my own** earlier server (started 12:07). The AI did not kill my process; it ran its
    own copy on port 8091 with known default settings, and told me the PIDs so I can stop mine.
  - Its first latency numbers were 3–5 s, above the server's 1–3 s range. It traced this to `localhost` resolution on Windows, switched to
    `127.0.0.1` and re-measured, instead of reporting the wrong numbers.

## Decisions made
- Measure tools with a fresh server and no env overrides (matches the CLAUDE.md rule that real numbers use the default failure rate).
- Benchmark create_ticket with unique Idempotency-Keys and `slot_id: null`, so slot capacity isn't consumed by testing.
- Use `127.0.0.1` (not `localhost`) for local tool calls on Windows; inside Docker, `MOCK_TOOLS_URL` decides.
- No architecture decisions yet. Planning is the next session, driven by the open questions in the doc.

## Verification
- Ran the manual experiments against the live mock server: all my observations reproduced. New: a same-key replay with a
  **different body** returns the original ticket (the body is ignored).
- Benchmark, 210 calls, default settings: 503 rate 16.2% overall (lookup 14.4%, slots 13.3%, create_ticket 21.7%); latency
  min 1041 / avg 2061 / p95 2904 ms. create_ticket failures: 10 before-commit, 3 after-commit. `/admin/tickets` = 50 = 47 OK + 3
  after-commit, which confirms after-commit 503s save the ticket.
- Ran `/admin/reset`, stopped the AI's server, and checked that no process of its own was still listening.
- Profiled `dev/labelled` (60) and `dev/unlabelled` (40) with a script. Checked that `now` is on the same day as the last message
  in 100/100 threads.
- No eval run (no agent exists yet).

## Open issues / next session
- Plan the architecture using the doc's Open questions. Key ones:
  - The needs_human policy: the dev scorer gives 0.3 per field for abstaining on non-acceptable threads.
  - The undefined urgency for slots 7–9 days out.
  - Whether to construct slot_ids directly or call slot_availability.
  - Free LLM provider/model and its rate limits.
- Known dev ceiling: S0118E has 1 place, but D052 and D055 both expect it booked, so booking accuracy maxes at 59/60.
- Inconsistent labels: D002/D060 expect `vehicle: null` for single-car customers.
- Stop my leftover 12:07 mock server (PIDs 5024, 24080). Install `eval/requirements.txt` into `venv`.
- Commit `docs/01-kit-understanding.md`.
