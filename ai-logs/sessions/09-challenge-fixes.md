# Session 09: challenge-fixes

| | |
|---|---|
| **Date** | 2026-12-10 |
| **Tool** | Claude Code (model: Claude Opus 5.5) |
| **Transcript** | [transcripts/09-challenge-fixes.txt](../transcripts/09-challenge-fixes.txt) |

## Goal
Finish the advisor UI from my live review. Then stress-test the agent on an independent hard set (dev/challenge), compare it with fresh and heldout, and apply general fixes only after I approved each one.

## What I asked the AI to do
1. "Which data are you showing in the dashboard?"
2. **(direction)** Show each thread's own date instead of the run time. Add a "Sample data from test runs, Sharma Motors (demo)" banner. Loading text "Loading the Munshi desk…" (no developer wording). Landing numbers must come from results.json. Evidence: don't re-run anything; re-seed after the final run. Redeploy and stop.
3. **(direction, after reviewing the live site)** Five items:
   - "Try a live message": customer picker, examples, a fixed demo `now`, a real /process call, open the new ticket, friendly messages at the limits.
   - A "Possible car buyers" group with a filter, interest, quoted evidence and "Pass to sales" (decoys must not show).
   - "Send to manager" with undo.
   - Highlights behind intent, escalation, lead and injection.
   - Names stated in the chat for unknown customers (UI only, no extra LLM call).
4. **(constraints)** I added dev/challenge (40 hard threads, written independently). It is a test set: never copy its phrases, never put it in results.json. Validate the label format only. Run the 3 README tests (normal, FAILURE_RATE=0.4, X42 double-send), plus fresh and heldout. Compare everything in a detailed md in docs/. Check quota first. **STRICTLY no codebase changes.** Give me manual test commands for Docker and for plain files.
5. **(decision)** Approved all fixes 1–9 with exact specifications. Fix 4 had to include false-positive tests ("is this a bot?", "please ignore my previous message, I meant Thursday", a forwarded promo). Fix 8 had to use generic prompt wording with no copied examples. Unit tests for each fix, and the leak test must pass. Run dev (regression) and challenge into challenge-after-fixes.md, keep the pre-fix report and note that challenge is no longer independent. STOP with a before/after table. UI: one "Show:" dropdown with counts plus a search box. Commit after each step. No final results run until I say "final run". I supplied a second Gemini key in .env myself.
6. Asked for the wrap-up commands before pushing.

## What the AI produced
- Files:
  - **UI:**
    - `agent/web/assets/app.js`, `agent/web/assets/app.css`, `agent/web/app/index.html`: dates, banner, composer, buyer group, manager button, Show dropdown, search.
    - `agent/web/index.html`: landing numbers read from /api/results.
  - **API:**
    - `agent/app/api/cockpit.py`: /api/results.
    - `agent/app/api/process.py`: X-Munshi-Mode header.
    - `agent/app/config.py`: RESULTS_PATH, WEB_DIR.
    - `agent/app/main.py`: fallback text.
  - **Seed and evidence:**
    - `eval/export_seed.py`: `--traces-db` reuses real stored traces.
    - `agent/app/pipeline/rules/classify.py`: `intent_cue`.
    - `agent/seed/*.jsonl`: re-generated offline; evidence on 94/100.
  - **Fixes 1–9:**
    - `agent/app/pipeline/rules/dates.py`: refusal before a day, pickup time.
    - `agent/app/pipeline/merge.py`: safety+slot with request wording; injection-aware urgency.
    - `agent/app/pipeline/reconcile.py`: genuine text after a "turn back".
    - `agent/app/pipeline/rules/injection.py`: addressed imperatives, prompt extraction, bulk requests.
    - `agent/app/pipeline/identify.py`: name lookup as a last resort, single match narrowed by model; unknown-plate model.
    - `agent/app/pipeline/orchestrator.py`: car ambiguity doesn't block a clear booking; name round.
    - `agent/app/tools/client.py`: name param.
    - `agent/app/llm/extract.py`: sarcasm rule, pickup rule, customer_name field.
  - **Tests:** `agent/tests/test_general_fixes.py`. Updates to `agent/tests/test_dates.py`, `agent/tests/test_deploy.py`, and `agent/tests/test_prompt_leak.py` (now also covers challenge).
  - **Docs and reports:**
    - `docs/03-challenge-eval.md`.
    - `eval/reports/challenge-normal.md`, `challenge-fail40.md`, `phaseB-fresh-r2.md`, `phaseB-heldout-r2.md`, `phaseB-dev-after-fixes(-v1).md`, `challenge-after-fixes(-v1).md`.
- Commits:
  - `a35dff3` feat(ui): conversation dates, demo banner, landing numbers from results.json
  - `4392da3` feat(ui): live message composer, car-buyer queue, send to manager, fuller evidence
  - `680712d` test(eval): challenge set (40) with pre-fix runs, fresh/heldout repeats, comparison doc
  - `9fb3a5b` fix: nine general fixes from the challenge review
  - `f07f669` fix: safety+slot needs request wording; restore 'says they are happy' mood wording
  - `c2e0787` feat(ui): 'Show:' dropdown with counts and a name/phone/plate search; after-fix eval runs

## Where I corrected or overrode the AI
- **Dashboard data.** I asked what data the dashboard shows. The AI disclosed that "Received" showed the run time and that the seed evidence was rebuilt offline. I had the dates switched to each thread's own `now` and a demo banner added, so a reviewer isn't misled.
- **Landing numbers.** The AI had typed them into the landing page by hand. I required them to be read from results.json, so the page and the report can never disagree.
- **Evidence for seed tickets.** The AI proposed re-running for real evidence. I said no re-runs: re-seed only from the final run (a `--traces-db` option was prepared for that).
- **"Try a live message" placement.** The AI had placed it in the System health tab. From my live review I moved it to a visible button at the top of the queue and specified the full composer behaviour.
- **Hidden car buyers.** The AI had them as one badge inside the blue group. I required a separate buyer group and filter with interest, quoted evidence and "Pass to sales", because it is a core brief requirement.
- **Evaluation without code changes.** I ordered a strict no-code-changes evaluation first, then approved the fixes explicitly and wrote the exact rules for each one, including the false-positive cases the injection patterns must not flag.
- **Challenge set kept separate.** I stopped the challenge set from ever being used as a headline number. After the fixes, it is marked as no longer independent.
- **Chips replaced.** I replaced the AI's two chips with a single "Show:" dropdown with counts and added search.

## Decisions made
- **The challenge set (40) is a stress test only:** never in results.json, never a source of phrases. After fixes it is no longer independent.
- **Fix 1:** a refusal before a day ("not X", "instead of X", "X nahi") drops that day, mirroring the after-mention refusal rule from D082.
- **Fix 2:** car ambiguity alone doesn't block booking the exact free slot asked for; vehicle null and needs_human true.
- **Fix 3:** safety risk plus an explicit slot request keeps the booking and the escalation. It needs request wording in the slot's sentence, because a story that mentions "this morning" is not a request (the X13 regression).
- **Fix 4:** new injection families (addressed imperatives, prompt extraction, bulk book/approve/clear-all), with a guard for "I'll clear all dues". 0 false positives across every labelled set.
- **Fix 5:** after an injection, only genuine text drives slot, urgency and intent. Text after an explicit "turn back" (haha, just kidding, anyway) is trusted again; otherwise everything after the trick stays untrusted.
- **Fix 6:** name lookup only as the last resort, only for a self-stated name, and only a single match narrowed by the named car model.
- **Fixes 7–9:** keep the written model for unknown plates; prompt sarcasm rule; pickup time is the slot.
- **UI:** advisor actions stay in the browser. The /process body is still exactly the ticket; how it was made goes in a header.

## Verification
- **Label checks:** challenge labels validated with 0 problems (new tag names only).
- **Pre-fix runs (no code changes)**, all with 0 schema_invalid / errors / duplicates / missing / forbidden:

  | run | field_accuracy | notes |
  |---|---|---|
  | challenge-normal | 0.973 [0.950, 0.991] | |
  | challenge-fail40 | 0.966 [0.943, 0.986] | 72 tool retries absorbed |
  | fresh-r2 | 0.988 | |
  | heldout-r2 | 0.936 | |

  - The six must-not-book threads were not booked.
  - X42 double-send: exactly one ticket.
- **Fix tests:** 239 tests pass, including the false-positive tests and the prompt-leak test.
- **First after-fix runs exposed 2 of my own regressions:**
  - X13 booked without a request.
  - Mood wording loosened, giving 3 extra "positive" on dev.
  - Both were fixed, and the runs were repeated.
- **After fixes:**

  | run | field_accuracy | before |
  |---|---|---|
  | dev | 0.991 [0.983, 0.997] | 0.988 |
  | challenge | 0.989 [0.980, 0.998] | 0.973 |

  - Hard rules all 0.
  - **Caveat:** the primary model hit its daily limit after 13 dev threads, so most after-fix answers came from 3.1 Flash Lite.
- **UI checks:** the composer (one real send locally and one on the live site), buyer filter, manager + undo, Show dropdown, search and Hindi were driven in headless Chrome via CDP.

## Open issues / next session
- **Primary model quota.** It was exhausted, so the key in .env may still be the old project's. Check it, then `docker compose up -d --force-recreate`.
- **Watch new mismatches:**
  - X38 escalation (Hindi safety, fallback model).
  - X26 decoy lead and X39 intent (fallback model).
  - D005 slot and D012 mood (primary model, possibly the prompt change).
- **"Final run" (fresh + heldout once):** results.json, re-seed with `--traces-db`, redeploy.
- **DECISIONS.md:** disclose the prompt leak and fix, the fixes from challenge, and the model-mix caveat. Then README, and submit before 11:59 IST on 10 Dec.
- **Logs:** move `transcripts/08-phase-c-ui.txt` into `ai-logs/transcripts/`, commit ai-logs, push.
