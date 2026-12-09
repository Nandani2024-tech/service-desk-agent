# Session 04: understanding-issues-in-phase-a

| | |
|---|---|
| **Date** | 2026-12-09 |
| **Tool** | Claude Code (model: Claude Opus 5.5) |
| **Transcript** | [transcripts/04-understanding-issues-in-phase-a.txt](../transcripts/04-understanding-issues-in-phase-a.txt) |

## Goal
After `/clear`, understand in plain terms what phase A built, get the commands to test it myself and
the files to read, and see exactly what phase B will add, before letting the AI write more code.

## What I asked the AI to do
1. **(direction)** Explain phase A simply: what was done, all the run commands, what to look for when
   testing it myself, which files to read, and exactly what will be edited or added in phase B.

## What the AI produced
- No code changes. The AI read the repo (git log, `docs/02-architecture-plan.md`,
  `eval/reports/phaseA-baseline.md`, `agent/Dockerfile`, `eval/harness.py`, `.env.example`) and wrote:
  - a plain-language summary of the phase A pipeline (preprocess → rules → identify → needs_human →
    act with one idempotent ticket → logs);
  - the test commands (pytest in `agent/`, `docker compose up --build`, `/health`, `eval/harness.py`,
    the official `run_dev.py` + `score.py`);
  - a checklist (duplicates / missing tickets / forbidden bookings / schema-invalid must be 0; numbers
    vary run to run because of random 503s; check unlabelled threads by hand for overfitting);
  - a reading order for the files and a table of phase B changes (`llm/client.py`, `llm/prompt.py`,
    orchestrator, reconcile, confidence, fake-LLM tests, `eval/reports/phaseB.md`).
- It warned again that the 0.997 rules-only dev score is overfit to the 60 labelled threads.
- Commits: none.

## Where I corrected or overrode the AI
- None this session.

## Decisions made
- Phase B waits until I check the Gemini free-tier limits in AI Studio and put `LLM_MODEL` /
  `LLM_API_KEY` in `.env` myself (key never pasted into chat).

## Verification
- I ran the eval harness myself: `python eval/harness.py --name my-check` (default tool failure rate)
  → `eval/reports/my-check.md`: intent_f1 1.000, field_accuracy 0.997, escalation_recall 1.000,
  0 duplicates, 0 threads without a ticket, 0 forbidden actions, 0 schema-invalid; latency p50 6.2 s,
  p95 10.4 s. The same 6 mismatches as the phase A baseline (D002, D055, D056, D060), so the baseline
  reproduces.

## Open issues / next session
- Pick the Gemini model (check RPM/RPD in AI Studio, RPD ≥ ~300), then start phase B (LLM extraction,
  reconcile, confidence).
- Report a held-out estimate (unlabelled threads) next to the dev numbers, because the rules overfit.
