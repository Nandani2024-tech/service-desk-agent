# Session 06: phase-b-stage2-llm

| | |
|---|---|
| **Date** | 2026-12-09 |
| **Tool** | Claude Code (model: Claude Opus 5.5) |
| **Transcript** | [transcripts/06-phase-b-stage2-llm.txt](../transcripts/06-phase-b-stage2-llm.txt) |

## Goal
Add the LLM to the agent (phase B, stage 2): Gemini extraction + code checks + tie-break + merge with the
rules, keep every hard rule, and measure it honestly on dev (contaminated) and fresh (held-out).

## What I asked the AI to do
1. **(direction)** Commit the fresh set + phaseA-fresh report, then start stage 2; fix the D082 booking bug
   as a **general rule with its own unit test** (not by tuning on fresh) and record that it was found on fresh.
2. **(direction, from my stage plan)** Gemini only; one extraction call with schema enums and datamarked
   text; LLM extracts facts, code decides dates/urgency/slots/booking/escalation priority; LLM wins
   intent/issue/mood/lead, escalation and injection = rules OR LLM; tie-break call on disagreement (no
   needs_human for disagreement); code evaluator + one repair call; fake-LLM tests; eval on both sets with a
   95% CI; comparison table; commit; stop.
3. **(correction)** `llm_calls` must count every request sent, including 429/5xx (0 tokens); the
   rules-only fallback must NOT set needs_human; log `"llm_fallback": "rules_only"`; no Groq/Ollama;
   record the 429 chain and why other providers were rejected.
4. **(direction, after the AI found Flash's 20 RPD limit)** Gave my AI Studio limits table and the model
   decision: primary `gemini-3.5-flash-lite` → `gemini-3.1-flash-lite` → `gemma-4-31b-it` → rules-only;
   drop all Flash models; get exact ids with `models.list`; check Gemma's JSON/system-instruction support;
   bench 3.5 Flash Lite vs Gemma 4 31B on the 10 hardest dev threads **before locking the order**.
5. **(constraint)** Per-model limiter; when a model's minute budget is full move to the next model
   instead of sleeping; classify 429 per-minute vs per-day (per-day → exhausted until 13:30 IST, skipped,
   no retries); log the serving model; no cache in any run; protect the shared daily quota (10-thread
   subsets while fixing, full runs only for phaseB-dev/phaseB-fresh/final); live-site cap 50 LLM calls/day.
6. Put the required decisions into `DECISIONS.md`.

## What the AI produced
- Files: `agent/app/llm/client.py` (model chain, per-model RPM/TPM limiter, 429 classification, daily
  exhaustion, usage counting), `agent/app/llm/extract.py` (prompt, response schema, evaluator, repair,
  tie-break), `agent/app/pipeline/merge.py` (merge policy, slot decision, urgency), changes to
  `orchestrator.py`, `confidence.py`, `identify.py`, `rules/dates.py` (refused-slot rule), `config.py`,
  `main.py`, `api/process.py` (daily cap), `runlog.py`; `agent/tests/test_llm.py` (28 fake-LLM tests) and
  new refusal tests in `test_dates.py`; `eval/harness.py` (bootstrap CI, LLM stats, model mix);
  `eval/bench_models.py`; reports `eval/reports/{phaseB-dev,phaseB-fresh,bench-models-hard10,subset-fixes-1,subset-fixes-2}.md`;
  `results.json`; `DECISIONS.md`; `docker-compose.yml` / `.env.example` defaults; decisions draft.
- It changed two non-secret lines in my `.env` (`LLM_MODEL`, `LLM_FALLBACK_MODELS`) to the decided chain
  without printing the file.
- Commits: `e8b6b76` fix(rules): never take a refused date/window as the requested slot;
  `d1c17c5` feat(llm): Gemini model chain, one extraction call, evaluator+repair, tie-break, merge;
  `595e2fa` feat(eval): phase B dev+fresh runs with CI and model mix; results.json from phaseB-fresh.
  Earlier in the session: `2f4fc65` fresh set + phaseA-fresh report, `abd3413` ai-logs 04/05.

## Where I corrected or overrode the AI
- AI counted `llm_calls` only for answered (HTTP 200) requests → I required every request sent to count,
  429/5xx included, because usage must be honest and match what graders measure.
- AI added `needs_human` when the LLM failed and the rules gave intent "other" → I removed LLM failure as
  an abstain reason, because rules-only scored 0.939 on fresh and needs_human caps every field at 0.3.
- AI built a Flash primary + Flash-Lite fallback (one global RPM limiter, retries with sleeps on the same
  model). After it showed Flash's 20 RPD limit, I chose the chain from my AI Studio limits (3.5 Flash Lite →
  3.1 Flash Lite → Gemma 4 31B), dropped all Flash models, and required per-model limiters, skip-to-next
  when a minute budget is full, and per-day vs per-minute 429 handling.
- I made the AI benchmark Gemma vs Flash Lite before fixing the order, instead of trusting the AI
  Studio limits alone (Gemma's huge RPD looked attractive; the bench showed 5/10 failures and 20–74 s).
- I banned caching and casual full eval runs (shared daily quota) and set the live-site cap to 50/day.

## Decisions made
- Model chain on one key: `gemini-3.5-flash-lite` → `gemini-3.1-flash-lite` → `gemma-4-31b-it` →
  rules-only ticket: Flash models have 20 RPD vs ~240 needed for the hidden set.
- Order kept after the bench: Gemma was slower and failed 5/10; its higher score came from rules-only
  fallbacks on dev threads the rules were written from.
- 429 per-day → model exhausted until 13:30 IST; per-minute → short wait or next model.
- Rules-only fallback is a normal ticket; `llm_calls` counts every request sent; no prompt cache.
- Refused/dealer-only/injected slots are never booked (general rule + code check on the LLM's slot).
- Escalated thread → intent complaint (same as the rules path); reschedule only if a booking already existed.
- Tie-break uses the first available model in the chain (primary may be exhausted).
- `results.json` = phaseB-fresh numbers.

## Verification
- pytest: 177 passed (incl. 28 fake-LLM tests: bad JSON + repair, 429 per-minute/per-day, budgets, Gemma
  TPM, 5xx, timeouts, thinking-400 retry, injection in a message, dealer-only slot, rules-only fallback,
  ≤3 calls, daily cap).
- Live probes: model ids via `models.list`; Gemma supports system instructions, JSON mode, response schema,
  `thinkingLevel: minimal` (not `thinkingBudget`); Flash 429 `quotaValue: 20` per day.
- Model bench (10 hard dev threads): 3.5 Flash Lite intent 0.80 / field 0.973 / 1.40 calls / 1,951 tokens /
  0 failures; Gemma 4 31B 0.90 / 0.991 / 1.80 / 868 / 5 failures, 20–74 s.
- Full runs (default tool failures, no cache): phaseB-dev intent_f1 0.975, field 0.988 [0.977, 0.995],
  1.25 calls, 1,956 tokens, 0 × 429, 3.5 FL 59 / 3.1 FL 1; phaseB-fresh intent_f1 1.000, field 0.991
  [0.979, 1.000], escalation_recall 1.000, 1.23 calls, 1,997 tokens, 3.5 FL 30/30. All runs: 0 duplicates,
  0 missing tickets, 0 forbidden actions, 0 schema-invalid. D082 now correct.
- An earlier phaseB-dev run on the old Flash chain (mixed models) was discarded and re-run.

## Open issues / next session
- Fresh > dev is suspicious: the same AI drafted the fresh labels and the prompt; n=30. Expect the hidden
  set lower than 0.991.
- Remaining errors: mood edges, issue on complaints (D063), reschedule vs first booking (D022), part price
  as accessory lead (D038), D055 label ceiling.
- Stage 3: "Phase B decisions" in `docs/02-architecture-plan.md`; optional Groq (low priority).
- Daily quota used: ~190/500 on 3.5 Flash Lite; resets 13:30 IST (after the deadline).
