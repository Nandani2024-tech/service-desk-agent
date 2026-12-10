# 00: Planning chat (Claude, claude.ai)

**Full conversation:** https://claude.ai/share/f6a4cef3-686d-47ef-9d7d-edc743b4668b

This was a separate Claude chat used alongside Claude Code, from 9 Dec 10:42 to 10 Dec IST. It was for planning and
review: it never wrote agent code and never saw the agent's prompt. Below is what was decided here and where it
went in the repo.

## 1. Understanding the task (9 Dec)
- Read BRIEF.md and README.md from the starter kit. Clarified that a "thread" = one customer conversation (not OS
  threads), the "cockpit" = the advisor's dashboard at `/app`, and why WhatsApp/SMS matter (cross-channel threads,
  several phones, voice notes, forwarded text). This was checked against the dev data: 12 threads use both channels, 7 use more than one number, 78 have dealer replies.
- Fork vs new repo: a new public repo with the kit's files imported. Later we agreed to keep the kit's commit as the first commit, so graders can see what was given and what was built.

## 2. AI-logging system (built here, used in every session)
- `.claude/hooks/log_prompt.py` (every prompt → `ai-logs/prompts.md`, keys redacted).
- `.claude/hooks/archive_transcript.py` (raw transcript → `ai-logs/raw/` at the end of each session, gitignored).
- The `/log-session` skill, `ai-logs/sessions/_TEMPLATE.md`, `corrections.md`, `decisions-draft.md`, `CLAUDE.md`.
- Both hooks were tested with a fake key to confirm redaction.

## 3. Architecture and decisions → `docs/02-architecture-plan.md`
- One FastAPI service: `POST /process` (graded), `/` landing, `/app` cockpit, `/api/*` for the UI. `/process`
  returns only the schema (`additionalProperties: false`), and traces go to a separate store.
- Pipeline: preprocess → rules (dates against `now`, reg, injection, escalation) → identify ∥ one LLM call → reconcile
  (code decides date/urgency/priority) → evidence check → needs_human → act (one ticket, Idempotency-Key).
- Locked: Vite + React UI; real runs only (no fake data); product name **Munshi**; Gemini free tier; one-container
  live deploy that runs the mock tools inside it, while docker-compose stays two services for the graders.
- Model choice: the official docs no longer list free-tier numbers. The daily limit (RPD) is what decides it: the graders run about
  200 threads with their own key on our model, so full Flash models (about 20 RPD) were ruled out in favour of Flash-Lite.
  The final limits were checked in AI Studio by the user.

## 4. Evaluation design
- Honest-evaluation plan: never report numbers from sets that were tuned on; split dev vs held-out; error analysis
  (look at every wrong field, write a reason, group, count, fix the biggest general cause), with
  `eval/error_report.py` and the harness prompts drafted here.
- `results.json` = the untuned fresh + heldout runs, pooled per thread (not two percentages averaged). Pooling was needed because
  each set assumes its own slot reset.

## 5. Gauntlet stress set → `dev/gauntlet/`, `scripts/gauntlet/`
- 200 threads written here: 32 hand-written traps, then 168 long multi-turn conversations (up to 12 messages; dealer
  replies, follow-ups, phone switches, voice notes, injections, slot negotiations). The user asked for longer, more
  realistic threads after the first templated version.
- Labels are computed from `customers.json`/`slots.json` with slot capacity simulated in run order, then verified by
  replaying a perfect agent against the live mock tools and grading it with the official `score.py` (1.000 on every metric).
- The gauntlet found 3 date bugs (2 forbidden bookings), fixed in `433e750`.

## 6. Submission review
- Reviewed DECISIONS.md: flagged that the "nothing tuned on fresh" claim contradicted `dev/heldout/README.md`
  (the Stage 2 prompt leak), and added the heldout/challenge/gauntlet rows and the run-to-run spread.
- Accepted the one limiter-routed thread (D071 → 3.1 Flash-Lite) as designed behaviour in the `results.json` run.
- Final scoring self-check against the brief's 100-point table.
