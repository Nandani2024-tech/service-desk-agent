# Session 08: phase-c-ui

| | |
|---|---|
| **Date** | 2026-12-09 |
| **Tool** | Claude Code (model: Claude Opus 5.5) |
| **Transcript** | [transcripts/08-phase-c-ui.txt](../transcripts/08-phase-c-ui.txt) |

## Goal
Find out whether the build was clean enough to ship (hardcode check), fix the prompt leak that check found, measure honestly on fresh and a new independent held-back set, then build and deploy the advisor UI (Phase C).

## What I asked the AI to do
1. **(direction)** "Do me a quick hardcode check and say if we are green to go."
2. **(constraints)** I added `dev/heldout/` (10 held-back threads, labelled in a separate chat that never saw the prompt or code). I told the AI: validate only, without reading the threads to shape anything or copying phrases from them; finish the prompt cleanup with generic examples plus a leak test over dev, fresh and heldout; run clean fresh and heldout once each with no cache; keep the old fresh report for disclosure; STOP with old fresh vs clean fresh vs heldout plus every heldout mismatch; make no rule or prompt changes based on heldout; and tell me before writing results.json if heldout is clearly lower.
3. **(decision)** Write a placeholder results.json from pooled fresh-clean + heldout (n=40) using score.py over the existing outputs (no new LLM calls), leave DECISIONS.md alone for now, commit and push.
4. **(deferred note)** Urgency came out high on D068 and D100. Later, check against the schema whether a reschedule's urgency should come from the new requested date, and fix it only if the same pattern appears in dev (disclosed).
5. **(direction)** Start Phase C: non-technical advisor, plain words, a red/amber/blue/green queue, chat with highlighted evidence, a plain "Why?", one big next-step button + undo, an English/हिंदी toggle, a System health tab and a bold landing page at /. Build, check locally, redeploy to Render, STOP with the live links.

## What the AI produced
- Files:
  - `agent/app/llm/extract.py`: prompt examples replaced with invented, generic wording.
  - `agent/tests/test_prompt_leak.py`: no 3-word sequence may be shared with dev/fresh/heldout/unlabelled threads, and no real registration plate may appear.
  - `eval/reports/phaseB-fresh-clean.md`, `eval/reports/phaseB-heldout.md`, `results.json` (placeholder).
  - UI: `agent/web/index.html` (landing), `agent/web/app/index.html`, `agent/web/assets/app.js`, `agent/web/assets/app.css` (cockpit).
  - `agent/app/pipeline/orchestrator.py`: the trace stores evidence quotes and the customer's name (display only).
  - `agent/app/store/traces.py`: seed rows reload on every start.
  - `agent/app/config.py`: `WEB_DIR`.
  - `agent/app/main.py`.
  - `agent/Dockerfile` and `Dockerfile.deploy` copy web.
  - `eval/export_seed.py`: offline display traces.
  - `agent/seed/dev-run-2026-12-09.jsonl` (100 records: phaseB-dev + fresh-clean + heldout).
  - `agent/tests/test_deploy.py`.
- Commits:
  - `d98808b` fix(llm): generic prompt examples + leak test; clean fresh and heldout runs
  - `508c412` chore: placeholder results.json from pooled fresh-clean + heldout (n=40)
  - `fe5c098` feat(ui): advisor cockpit at /app and landing page at /

## Where I corrected or overrode the AI
- **The hardcode check found the AI's own leak.** The AI's stage-2 prompt quoted phrases (and one registration plate, KA03MC4411) from dev/fresh threads, which broke my "don't tune on fresh" rule. The AI reported it as not green. I directed the fix: generic examples, a permanent leak test, and re-measurement on a set the AI had never seen.
- **I created an independent held-out set the AI could not influence.** I labelled the 10 held-back threads in a separate chat that never saw our code, instead of letting the AI label them, and forbade reading them to shape anything.
- **The AI recommended pooled n=40 for results.json.** I accepted it only as a placeholder and deferred the final choice until after the UI.
- **I kept the heldout urgency finding (D068, D100) as a note.** I did not let it drive an immediate fix: it may be fixed only if the same pattern shows up in dev, with disclosure.
- **The AI wrote a landing-page claim that the test set was "never used to build Munshi".** It corrected the claim itself, because fresh had shaped the D082 fix.

## Decisions made
- **The prompt uses only invented examples, enforced by a test** (3-gram overlap + real plate check). This stops silent contamination of eval sets.
- **dev/heldout (10) is a run-once cross-check**, labelled independently, and never used for tuning.
- **Placeholder results.json = pooled fresh-clean + heldout (n=40).** It is less likely to overstate than fresh alone.
- **The cockpit derives everything from real tickets.** Colours: red = escalation, amber = needs_human or awaiting customer, blue = lead or open question, green = booked, cancel or other. Advisor actions (done/undo) are stored in the browser.
- **AI and technical numbers appear only in the System health tab.** Advisor screens use static English/Hindi strings (no AI translation).
- **Evidence quotes are saved in the trace for display only**, so the ticket is unchanged. Seed tickets get evidence rebuilt offline from the rules, because their original traces were lost.

## Verification
- **Heldout labels:** validated against the schema enums, the dev label keys, and the customer, vehicle and slot data. 0 problems.
- **Leak test:** fails on the old prompt (dev: 4 shared 3-grams; fresh: 4, incl. "ka zero three", "monday tak bata"; plus KA03MC4411). Passes on the new one.
- **Tests:** 188 pass.

| run | intent_f1 | field_accuracy (95% CI) | esc. recall | calls | tokens |
|---|---|---|---|---|---|
| phaseB-fresh (leaked prompt) | 1.000 | 0.991 [0.979, 1.000] | 1.000 | 1.23 | 1,997 |
| phaseB-fresh-clean (n=30) | 1.000 | 0.985 [0.973, 0.997] | 1.000 | 1.47 | 1,883 |
| phaseB-heldout (n=10) | 1.000 | 0.927 [0.845, 1.000] | 1.000 | 1.50 | 2,053 |
| pooled placeholder (n=40) | 1.000 | 0.970 | 1.000 | 1.475 | 1,925 |

- All runs: 0 duplicates, 0 forbidden actions, 0 schema-invalid.
- One rules-only fallback (D064): 6 fast 5xx/timeouts, not 429.
- **UI:** checked locally with headless-Chromium screenshots of / and /app.
- **Deployed to Render:** /, /app, assets, /health and /api/status all return 200. 100 seed tickets, cap 50, chain ok.
- **Not verified automatically:** the Hindi view, undo and the health tab (no Playwright library). Left for manual review.

## Open issues / next session
- Review the UI on the live URL (Hindi, undo, health tab, "Try a live message").
- Urgency on reschedules (D068/D100 note): check dev first, fix only if the pattern is there, and disclose it.
- Finalise results.json and update the landing-page numbers to match.
- DECISIONS.md: disclose the prompt leak, the fix, the leak test and all three runs.
- Commit the session 07 and 08 ai-logs.
- Phase E: README and submission.
