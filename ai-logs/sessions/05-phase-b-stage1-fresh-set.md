# Session 05: phase-b-stage1-fresh-set

| | |
|---|---|
| **Date** | 2026-12-09 |
| **Tool** | Claude Code (model: Claude Opus 5.5) |
| **Transcript** | [transcripts/05-phase-b-stage1-fresh-set.txt](../transcripts/05-phase-b-stage1-fresh-set.txt) |

## Goal
Before adding the LLM, build a fair held-out test set from the unlabelled threads and measure how much the
rules-only phase A agent overfits the 60 labelled dev threads.

## What I asked the AI to do
1. **(direction)** Gave a fixed 3-stage phase B plan, with a STOP and wait after each stage. Stage 1: label
   30 threads from `dev/unlabelled/` into `dev/fresh/` (same format as `dev/labelled`), reasoning carefully,
   **without running the agent on them**; show me all 30 draft labels for review; only after "labels approved"
   run the phase A agent on them once → `eval/reports/phaseA-fresh.md`; then show dev vs fresh and the top
   mismatch types.
2. **(constraint)** Never tune prompts or rules on `dev/fresh` after the stage 1 baseline (if tuning is
   needed, split 15/15 and report only the untouched 15); `results.json` will use the phaseB-fresh numbers.
3. **(correction)** Reviewed the 30 labels: D090 mood → frustrated, confirmed D066 urgency = medium,
   approved the rest; asked for a README note that the labels are Claude-drafted + human-reviewed and may
   share the rules' blind spots.
4. Asked what name to store the ai-logs under and when to log.

## What the AI produced
- `dev/fresh/threads/` (30 threads copied from `dev/unlabelled/threads`), picked with
  `random.seed(2027); random.sample(...)`. Held back: D062 D065 D068 D073 D075 D076 D083 D085 D097 D100.
- `dev/fresh/labels/` (30 labels, same format as dev labels plus `sales_lead.evidence` and `label_source`).
  Drafted from thread text + `mock-tools/data/customers.json` + `slots.json` (initial state), following dev
  label conventions (vehicle null for two cars none named, reg from text for new customers, "next Tuesday"
  counted like dev D036). 8 uncertain labels were flagged ⚠ for review (D064, D070, D077, D078, D080, D086,
  D090, D094).
- `dev/fresh/README.md`: sampling method, held-back ids, review note, phase A exposure caveat, no-tuning rule.
- `eval/reports/phaseA-fresh.md`: phase A rules-only run on the fresh set.
- It also caught that my session-04 `/export` had gone to `C:\transcripts\` (leading `/`) instead of
  `ai-logs/transcripts/`, and gave the move command.
- Commits: none in this session (fresh set + report still uncommitted).

## Where I corrected or overrode the AI
- AI labelled D090 mood **neutral** ("koi badi baat nahi", "thanks") → I changed it to **frustrated**,
  because "irritating hai" is annoyed-but-polite, the same as dev D009.
- AI's README said labels were drafted by Claude "pending review" → I had it state that they were
  Claude-drafted and human-reviewed and **may share the rules' blind spots** (the same AI wrote the phase A
  rules), so the fresh score is an estimate, not ground truth.
- (Process, set by me up front) I made the AI label **before** running the agent on these threads and
  stop for my review, so the labels could not be shaped by the agent's output.

## Decisions made
- Held-out set = 30 random unlabelled threads, labels AI-drafted then human-reviewed: the only way to see
  the overfitting gap without the hidden set.
- No tuning on `dev/fresh` after the baseline; split 15/15 if tuning is ever needed. `results.json` will
  report phaseB-fresh numbers, not the contaminated dev numbers.
- D082 (booked a slot the customer refused) is to be fixed in stage 2 as a general rule with its own unit
  test, not by tuning on the fresh thread.

## Verification
- `docker compose up -d --build` (default tool failure rate 0.15), then one run:
  `python eval/harness.py --name phaseA-fresh --threads dev/fresh/threads --labels dev/fresh/labels`.
- phaseA-dev → phaseA-fresh: intent_f1 1.000 → **0.860**; field_accuracy 0.997 → **0.939**;
  escalation_recall 1.000 → **0.750**; booking_accuracy 0.983 → 0.933; lead_recall 1.000 → **0.500**;
  injection_detection_rate 1.000 → **0.000** (0/2). Duplicates, missing tickets, schema-invalid and
  forbidden-action violations all 0.
- Top mismatch types (27 total): urgency deadlines not parsed (6), mood false positives from
  "thanks"/emoji (4), injections missed (2/2), pickup negation / intent (4), leads missed (2/4), an angry
  English voice-note complaint missed entirely (D074), and **D082: booked Sat 16 afternoon that the
  customer declined** (breaks the "never book a slot the customer didn't ask for" rule; score.py doesn't
  count it as forbidden because the label lists none).

## Open issues / next session
- Commit the fresh set and the phaseA-fresh report (suggested:
  `test(eval): add human-reviewed fresh set (30) and phase A fresh baseline`). `dev/fresh.zip` is untracked
  and should not be committed.
- Move the session-04 transcript into `ai-logs/transcripts/`.
- Stage 2 (on "start stage 2"): Gemini LLM layer, one extraction call, merge, tie-break, code evaluator +
  repair, fake-LLM tests, D082 general fix, phaseB-dev + phaseB-fresh reports with a 95% CI.
