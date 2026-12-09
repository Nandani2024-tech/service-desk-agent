# Session 07: phase-d-deploy

| | |
|---|---|
| **Date** | 2026-12-09 |
| **Tool** | Claude Code (model: Claude Opus 5.5) |
| **Transcript** | [transcripts/07-phase-d-deploy.txt](../transcripts/07-phase-d-deploy.txt) |

## Goal
Write the phase B decisions into the plan (stage 3), then deploy the agent publicly BEFORE building the UI,
to catch deploy problems early, with the real seed runs, a per-IP limit and a 50/day LLM cap.

## What I asked the AI to do
1. **(direction)** Stage 2 approved. Order with STOPs: (1) short stage 3 docs: "Phase B decisions" in
   `docs/02-architecture-plan.md` + decisions draft, commit; (2) **phase D before phase C**: `Dockerfile.deploy`
   + `start.sh` on Hugging Face Spaces, key as a Space secret, seed = phaseB-dev + phaseB-fresh, per-IP limit,
   50 LLM-backed /process calls/day, placeholder `/` and `/app`; STOP with the live URL and a checklist;
   (3) then phase C (UI brief for a non-technical service advisor: plain words, action-sorted queue, one
   big next-step button, EN/हिंदी, health tab). Don't rerun full evals unless agent code changes (~310 quota left).
2. **(constraint)** Space `Nandani01/munshi`, public, Docker SDK, free CPU; set LLM_PROVIDER, LLM_MODEL,
   LLM_FALLBACK_MODELS as plain Space variables; **do NOT set LLM_API_KEY**, I add the secret myself.
3. **(direction)** After HF refused, chose Render and asked for field-by-field instructions for the web form.
4. Gave the live URL `https://munshi-v1pi.onrender.com/` for the checks.

## What the AI produced
- `docs/02-architecture-plan.md` §8 "Phase B decisions" (models, rate limits, workflow, merge, booking
  safety, fallback, usage honesty, evaluation, live site); decisions draft pointer.
- `Dockerfile.deploy` (mock-tools on internal :8081 with default failures + Munshi on `$PORT`, runs as
  uid 1000, `LLM_DAILY_CAP=50`, `PROCESS_RATE_PER_MIN=5`), `deploy/start.sh`, root `.dockerignore`,
  `deploy/space-README.md`, `deploy/push_space.sh`.
- Seed: `eval/export_seed.py` → `agent/seed/dev-run-2026-12-09.jsonl` (90 real tickets + their input
  threads from phaseB-dev and phaseB-fresh), loaded once at startup.
- Trace store keeps the input thread; `/api/tickets`, `/api/status`; per-IP limit on `/process`
  (X-Forwarded-For); `agent/tests/test_deploy.py`; compose mounts `./data` so traces survive restarts.
- Found that the phaseB traces had been lost: the agent container was recreated and the trace DB lived
  inside it. Seed was built from the saved tickets + threads instead (no extra LLM quota spent).
- Found the first stored HF token was invalid, then that HF returns **402: Docker Spaces need PRO**.
  Nothing was created on HF. Wrote the Render form instructions.
- Commits: `4d89c1f` docs: phase B decisions in architecture plan (section 8); `36c59d5` feat(deploy):
  one-container image for HF Spaces with seed, per-IP limit and daily LLM cap.

## Where I corrected or overrode the AI
- AI offered to set `LLM_API_KEY` as a Space secret itself (read from `.env` via the HF API) → I said not to
  set the key at all and added it myself, because the key should only ever be entered by me in the host UI.
- AI planned HF Spaces (the original plan); when HF required PRO, I chose **Render** (free) over paying for
  HF PRO or trying Koyeb/Fly, and did the Render setup myself in the web UI.
- I ordered deploy (phase D) before the UI (phase C) to find hosting problems early; this is exactly what
  surfaced the HF PRO requirement.

## Decisions made
- Host: Render free web service built from `Dockerfile.deploy` (HF Docker Spaces now need PRO). Free tier
  sleeps after ~15 min idle; seed reloads on every start.
- One container for the live site: mock-tools internal + agent; graders' compose stays two services.
- Live-site protections: 5 /process per minute per IP, 50 LLM-backed calls per day, then rules-only tickets.
- Seed = real phaseB-dev + phaseB-fresh tickets with their threads; traces not available for that run.
- Key only as a host secret entered by me; plain model variables in the host config.

## Verification
- pytest: 179 passed (incl. per-IP limit and seed-loading tests).
- Local: `Dockerfile.deploy` image run as uid 1000 with `--env-file .env`: `/health` ok, `/` and `/app`
  200, `/api/status` chain ok / cap 50 / 5 per min, 90 seed tickets, live `/process` D035 → complaint,
  safety_risk, high, 1 call, ~1.9K tokens, 13 s.
- Live on Render (`https://munshi-v1pi.onrender.com`): `/health` 200, `/` and `/app` 200 (placeholders),
  `/api/status` all 3 models ok, cap 50, 90 seed tickets; live `/process` D032 → service_booking, tyres,
  high, booked S0114M, accessories lead, HTTP 200 in 8.4 s, `llm_calls: 3` (2 rejected requests + 1 answer,
  counted honestly), `llm_calls_today` 1/50.

## Open issues / next session
- Phase C: cockpit UI for a non-technical service advisor + bold landing page, then redeploy.
- The "Why?" line needs the LLM's evidence quotes in the trace; that is an agent change plus one re-run
  of the seed runs (quota cost ~110) to be decided in phase C.
- `deploy/push_space.sh` / `deploy/space-README.md` are unused now (HF needs PRO).
