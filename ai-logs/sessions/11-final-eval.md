# Session 11: final-eval

| | |
|---|---|
| **Date** | 2026-12-10 |
| **Tool** | Claude Code (model: Claude Opus 5.5) |
| **Transcript** | [transcripts/11-final-eval.txt](../transcripts/11-final-eval.txt) |

## Goal
Run the final evaluations (a new 200-thread gauntlet, challenge, fresh+heldout), fix only hard-rule failures, and
make results.json, DECISIONS.md and README.md submission-ready before the 11:59 IST deadline.

## What I asked the AI to do
1. **(direction)** A six-step plan: sanity call on a new key (stop on a per-day 429); full runs of dev/gauntlet (200), dev/challenge (40) and fresh+heldout (40), with score.py --json and error reports; fix only hard-rule failures, rerun the affected set in full, record before/after in eval/error-log.md; group accuracy misses and ask before any fix covering ≥5 threads; results.json from fresh+heldout, written by the harness; one-page DECISIONS.md; submission README; key scan, gitignore check, clean-clone docker check; small commits.
2. **(constraint)** First acknowledge, flag anything missing against the brief's scoring and submission rules, and confirm nothing was tuned on fresh/heldout.
3. **(constraints)** "Don't overwrite anything": every run writes to new folders; don't touch results.json, DECISIONS.md or README.md until I've seen the numbers; gauntlet first, then challenge, then fresh+heldout; pool with a simple copy only if they conflict on slots. Yes to error_report.py and to adding the gauntlet to the leak test.
4. **(direction)** Stop the shell (switching to another project's key) and report what was done and which files changed.
5. Asked again to confirm that no tuning was done on fresh/heldout.
6. **(constraints)** New key: recreate the agent, sanity call, then one clean "fresh-heldout-v2" run; write results.json only if every thread was served by the primary model with no freeze or rules-only fallback, otherwise ask first. No more gauntlet/challenge runs. Then the exact DECISIONS.md rows/sections and README contents, final checks, commit and push.
7. Two key problems (402, then 403 "free tier not available for this project"): replaced the key twice, then "try now".
8. **(decision)** Write results.json from v2 (39 primary + D071 via our limiter, disclosed); report the 0.986 vs 0.977 spread; expect 0.95–0.99 on the hidden set; explain why D062/D088 lost the slot and write it up, don't fix it.

## What the AI produced
- Files:
  - `eval/harness.py` (`--report-folder`: `eval/reports/<name>/report.md` + `score.json`, refuses to overwrite); `eval/error_report.py` (new); `eval/write_results.py` (new: results.json from a run's score.json)
  - `agent/app/pipeline/rules/dates.py` (date fix), `agent/tests/test_dates_month_weekday.py` (new), `agent/tests/test_prompt_leak.py` (covers the gauntlet; 6 pre-existing generic 3-grams allowlisted)
  - `scripts/gauntlet/` (moved from `dev/scripts/gauntlet/`), `dev/fresh-heldout/` (copy of fresh + heldout + README)
  - `eval/reports/gauntlet-final/`, `challenge-final/`, `fresh-heldout-final/`, `fresh-heldout-v2/`; `eval/error-log.md`
  - `results.json`, `DECISIONS.md` (rewritten, one page), `README.md` (new), `ai-logs/decisions-draft.md` (final-eval section)
- Commits:
  - `5a3bc96` test(eval): add dev/gauntlet (200 long multi-turn stress threads) and its generator/oracle scripts
  - `b867f92` test(eval): no-overwrite report folders, error_report.py, leak test covers gauntlet; pre-fix gauntlet + challenge runs
  - `433e750` fix(rules): explicit month names, weekday restating a date, 'day after tomorrow' = +2
  - `a8dd19a` test(eval): fresh+heldout combined set; mixed run (quota + VM freeze) and clean v2 run on the fixed code
  - `2ef506c` feat(eval): results.json from fresh-heldout-v2 via write_results.py; error log
  - `dd40d6e` docs: final DECISIONS (results table, fresh/heldout/challenge/gauntlet honesty, gauntlet findings, open failures)
  - `caee66d` docs: submission README (pitch, live URL, quick start, architecture, evaluation, reproduce, repo map)
  - `4e2bf60` docs(ai-logs): final-eval notes in the decisions draft; prompt log
  - `54d7613` docs(eval): error log: 4 of the 6 wrong-slot bookings came from the date bugs
  - all pushed to origin/main at 09:51 IST

## Where I corrected or overrode the AI
- The harness wrote flat `eval/reports/<name>.md` files that a rerun with the same name would overwrite. I set a strict no-overwrite rule (new folder per run), so the harness now refuses to reuse an output or report folder.
- The AI proposed a pooling option in the harness for fresh+heldout. I chose the simpler method (copy outputs/labels, score once) and only if the sets conflict; the AI's offline capacity check showed no conflict, so one combined run with one reset was used.
- I stopped the background run mid-gauntlet-rerun to switch keys and had the AI report exactly what was done, instead of letting it continue on the old key's fallback model.
- The AI recommended rerunning gauntlet and challenge on the fixed code; I ruled "no more runs" after the clean results run, to protect quota and the deadline. The gauntlet row is reported as pre-fix.
- I made results.json conditional on a clean primary-model run; the AI stopped twice on unusable keys (402, 403 "free tier not available") rather than proceeding, and asked before writing results.json when one thread (D071) went to the fallback via our limiter. I accepted it with full disclosure.
- I had the AI investigate D062/D088 (slot lost) and write up the cause without fixing it, since a change would need another run.

## Decisions made
- Treat "booked into a different slot than the customer asked for" as a hard-rule failure even though score.py only counts label-forbidden bookings: it breaks "never book a slot the customer didn't ask for".
- Fix the three date bugs as general rules with synthetic tests; don't rerun the gauntlet (quota), verify offline (12/14 wrong-date threads now resolve) and say so.
- fresh+heldout as one combined set with one reset, after checking that the combined labels never exceed slot capacity.
- results.json from fresh-heldout-v2 (39 on 3.5 Flash-Lite, D071 on 3.1 via our per-minute limiter: designed behaviour the graders will also see), written by `eval/write_results.py` from the harness's score.json; exactly the 5 keys, meta in DECISIONS.md.
- Allowlist 6 generic English 3-grams in the leak test for the gauntlet only, because the prompt predates the gauntlet; the prompt was not changed.
- No billing on any key: the brief requires free-tier models.

## Verification
- Sanity calls: first key served by gemini-3.5-flash-lite (1 call, 1,938 tokens); second key 402 on all models; third key 403 "free tier not available"; fourth key 200, served by 3.5 Flash-Lite.
- gauntlet-final (pre-fix): intent_f1 0.899, field 0.957, esc 0.950, 1.25 calls, 2,098 tokens; 0 duplicates, 0 missing, 0 schema errors, 2 forbidden bookings (G006, G054).
- challenge-final (before the date fix): 1.000 / 0.989 / 1.000, 1.30 calls, 2,015 tokens; all hard rules 0.
- fresh-heldout-final (fixed code, mixed): 0.982 / 0.986 / 1.000; per-day 429 at D085, ~5 min Docker VM freeze (D088 306 s wall, 12.9 s in the agent), 2 rules-only threads.
- fresh-heldout-v2 (fixed code, results.json): 1.000 / 0.977 / 1.000, 1.20 calls, 2,031 tokens; 0 × 429, 0 duplicates, 0 forbidden, max 15.2 s. Heldout slice: 0.955.
- Unit tests: 278 agent + 19 mock-tools pass. Key scan (AIza and the new 53-char format) over tracked files, working tree, ai-logs incl. raw/, and git history: 0 keys. .env, ai-logs/raw/, venv, eval/outputs gitignored.
- Clean clone of HEAD, `docker compose up --build` with no .env: both services up, /health, /, /app 200, /process booked D001 in rules-only mode.

## Open issues / next session
- Live site on Render still runs older code and the old results.json: redeploy and check / and /app.
- Submit the Google Form (SST email, repo link, live URL).
- Not fixed: merge doesn't fall back to the rules' slot when the LLM cites the dealer's confirmation or says no slot (D088, D062); payment_query vs complaint on bill disputes (5 gauntlet); cancel with a new fault leaves issue none (5); two-car vehicle (7); mood boundaries.
- The hooks' redaction regex only covers `AIza…` keys, not the 53-character key format.
