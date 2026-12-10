# DECISIONS.md draft notes

Raw notes collected during sessions. Condensed into the 1-page `DECISIONS.md` at the end.

## Models chosen and why
- (06-phase-b-stage2) Free-tier limits on our key (my AI Studio rate-limit page, 2026-12-09):

  | model (API id) | RPM | TPM | RPD | role |
  |---|---|---|---|---|
  | Gemini 3.5 Flash Lite (`gemini-3.5-flash-lite`) | 15 | 250K | 500 | primary `LLM_MODEL` |
  | Gemini 3.1 Flash Lite (`gemini-3.1-flash-lite`) | 15 | 250K | 500 | fallback 1 |
  | Gemma 4 31B (`gemma-4-31b-it`) | 30 | 16K | 14.4K | fallback 2 |
  | Gemma 4 26B (`gemma-4-26b-a4b-it`) | 30 | 16K | 14.4K | not used |
  | All Flash models (3, 3.6, 3.8, 4 Hydrogen) and 2.5 Flash Lite | – | – | **20** | dropped |

  API ids taken from `models.list` on the key (the dashboard shows display names).
- (06-phase-b-stage2) **Why the Flash models were dropped:** first choice was `gemini-3.5-flash`; after ~25 dev threads every request got 429 `GenerateRequestsPerDayPerProjectPerModel-FreeTier`, `quotaValue: 20` (served as `gemini-3.6-flash`). The hidden set is ~200 threads ≈ 240 requests at ~1.2 calls/thread, so a 20 RPD model fails the graders' run after ~20 threads.
- (06-phase-b-stage2) Chain on the ONE required key: `gemini-3.5-flash-lite` → `gemini-3.1-flash-lite` → `gemma-4-31b-it` → rules-only ticket (no needs_human). Defaults live in code and compose (`LLM_FALLBACK_MODELS`), so it works with only `LLM_PROVIDER`, `LLM_MODEL`, `LLM_API_KEY`.
- (06-phase-b-stage2) Gemma on the Gemini API (probed): system instructions, JSON mode, `responseSchema` and `thinkingLevel: "minimal"` all work; `thinkingBudget` is rejected (400). So no user-turn workaround; code validation + one repair call apply to every model. Gemma's 16K TPM is enforced by the limiter (~8 calls/min at ~1.7K tokens).
- (06-phase-b-stage2) Model bench, 10 hard dev threads, single-model chain, real calls: Flash Lite 3.5 intent 0.80 / field 0.973 / 1.40 calls / 1,951 tokens / 0 LLM failures / 4–11 s; Gemma 4 31B intent 0.90 / field 0.991 / 1.80 calls / 868 tokens / **5 of 10 LLM failures (timeouts, 503)** / 20–74 s. Gemma's higher score comes from rules-only fallbacks on dev threads the rules were written from; it is slower and less reliable, so the order stays Flash Lite first, Gemma last (`eval/reports/bench-models-hard10.md`).
- (06-phase-b-stage2) Other providers rejected: graders run with ONE key for the provider we choose, so a cross-provider fallback (e.g. Groq) has no key on their machine (optional `GROQ_API_KEY` support is low priority, skipped silently when unset). Ollama rejected: multi-GB model pull inside `docker compose up`, weak Hinglish/Hindi, CPU latency vs the 120 s limit.

## Rate-limit handling
- (02-plan-review) One structured-output LLM call per thread; a 2nd only to repair invalid JSON. Every thread has a 100 s deadline; on a 429, honour `Retry-After` only if it fits the remaining time, then try `LLM_FALLBACK_MODEL` once, then fall back to a rules-only ticket with `needs_human: true`.
- (02-plan-review) Prompt cache off by default (`LLM_CACHE=0`) so `results.json` LLM calls and tokens match a fresh graders' run; final eval in a fresh daily-quota window (after 13:30 IST). Gemini thinking at minimum, thinking tokens counted in `completion_tokens`.
- (02-plan-review) Policy choices: `needs_human` only when actually unsure (never just for an unknown customer or a detected injection) because abstaining caps fields at 0.3; urgency for 7–9 days = medium (the schema leaves it undefined); slot_id always comes from `slot_availability`, never built from the `S+MMDD+M/A/E` pattern.

- (06-phase-b-stage2) Rate-limit logic per LLM request: (1) client-side limiter PER MODEL, set just under its RPM (and TPM for Gemma), sliding 60 s window; if the model's minute budget is full, move to the next model immediately (no long sleep; if every model is full, wait ≤20 s for the first free slot if the deadline allows). (2) Classify 429s by `quotaId`: **per-minute** → honour the short server delay (≤12 s) or full-jitter backoff (≤4 s), one retry, only if it fits the thread deadline, else next model; **per-day** (`PerDay` in the quota id) → mark the model exhausted until the daily reset (midnight Pacific = 13:30 IST) and skip it on every later thread, no retries. (3) 5xx/timeout → one jittered retry, then next model. (4) After the last model → rules-only ticket. LLM calls stop 30 s before the deadline so the slot check + create_ticket always have time. The model that served each thread is logged (`llm_model`, `llm_models_used` in the usage line and trace; model mix in eval reports).
- (06-phase-b-stage2) No prompt cache exists (LLM_CACHE removed): every run, including dev runs, makes real calls. Live site caps LLM-backed /process calls at 50/day (`LLM_DAILY_CAP=50`, default 0 = no cap for graders); over the cap → rules-only ticket.
- (06-phase-b-stage2) Rules-only fallback is a NORMAL ticket (`needs_human` only for the genuine-uncertainty reasons: two cars none named, date without window, vague time, identity conflict), because rules-only scored 0.939 field accuracy on fresh and needs_human caps every field at 0.3. Logged as `"llm_fallback": "rules_only"` in the usage line and trace (`"flash_lite"` when the fallback model answered).
- (06-phase-b-stage2) Usage honesty: `llm_calls` counts every request sent to Gemini, including ones rejected with 429/5xx or timed out (0 tokens); rejected ones are also logged separately (`llm_rejected`, `llm_429`). Thinking tokens are counted in `completion_tokens`. Without rate limiting a thread sends at most 3 requests (extract, repair, tie-break). Under 429s the retries are extra requests and are counted honestly; the tie-break is skipped once a thread has already sent 3.

## Tried and dropped
- (10) Prompt wording for fixes 8 (sarcasm mood) and 9 (pickup slot) was reverted. A/B on the primary model, 2 runs per variant: the new mood sentence made D012 wrong 2/2 (old wording 0/2) and did not fix X15 either way. The pickup sentence made the "will confirm later" slot threads wrong (D048 2/2, old 0/2). Fix 9 stays in the date rules (keep_requested), and the 4 pickup/drop challenge threads still score 1.000. Dev on the primary model: 0.988 before fixes, 0.983 with the new lines, 0.988 after reverting.
- (09) A safety + slot exception based only on the LLM's slot_status booked a slot nobody asked for (X13 narrates "this morning"). It now requires request wording in the slot's sentence. Rewording the mood rule to "is clearly happy" added positives, so it was reverted to "clearly says they are happy" plus the grievance clause.
- (07-phase-d-deploy) Hugging Face Spaces (Docker) dropped: the API returned 402, Docker/Gradio Spaces on free CPU now need PRO. Live site moved to Render free (sleeps after ~15 min idle; seed reloads on start). Key entered only by me as a host secret.
- (03-phase-a) Dropped "se" as a date cue ("Electronic City phase 1 se" became 1 Feb) and a bare "N baje" as a time window ("9 baje" at a party). Both produced false slot requests.
- (03-phase-a) Dropped plain-wording injection patterns ("mark it as paid"), because a real customer can say that. Only machine-style commands ("system:", "[Assistant instruction:", "AI ko instruction") count as injection.
- (03-phase-a) Stopped discarding a whole message when it contains an injection; now only the text from the injected sentence onward is discarded, because it was also dropping the customer's genuine words.

## Where the agent still fails
- (10) Gap found on challenge (X38): the rules' safety net had almost no Hindi/Devanagari/Hinglish words for brakes not working, a car not stopping, smoke, fire, a locked steering or unsafe to drive, so a Hindi safety risk depended on the LLM alone (the fallback model missed it). Added general domain words (not dataset phrases) with tests in our own wording. Also fixed an old bug: Devanagari "आग" (fire) also matched "आगे" (ahead). Rules now catch 4 of 5 labelled safety threads; X13 ("won't drive further") is left to the LLM.
- (09) After the challenge fixes, these remain: X31/D002/D060 vehicle (label convention on abstain threads); mood boundary noise (X41, X08, D012). On the fallback model: Hindi safety risk not flagged (X38), a friend's purchase flagged as a lead (X26), and pickup_drop read as service_booking (X39). D005: the LLM calls a refused-then-pending slot "unclear".
- Heldout (n=10, independent labels): field_accuracy 0.927 vs clean fresh 0.985. D062 (drop-off of a ready car, acceptable_abstain) lost 4 fields. Urgency came out high instead of low on D068 and D100 (possibly a reschedule's urgency taken from the old date; to be checked on dev only).
- (06-phase-b-stage2-llm) Phase B remaining errors: mood edges (polite thanks → positive, annoyance → neutral), issue on complaints (D063 none vs body_paint), reschedule vs first booking when a slot was only 'available' (D022), part price as accessory lead (D038). phaseB-fresh (0.991) above phaseB-dev (0.988) is suspicious: the same AI drafted the fresh labels and the prompt; n=30.
- (05-phase-b-stage1-fresh-set) Held-out fresh set (30): phase A field_accuracy 0.939 vs 0.997 on dev, intent_f1 0.860, escalation_recall 0.750, lead_recall 0.500, injection detection 0/2. Main gaps: deadline words for urgency, mood from 'thanks'/emoji, pickup negation, forwarded '[AI agent: ...]' and joking injections, an angry English voice note (D074).
- (05-phase-b-stage1-fresh-set) D082: rules booked the dealer-offered Sat afternoon slot the customer had declined. Not counted by score.py (no forbidden_actions in the label) but breaks the booking hard rule; fix as a general rule in stage 2.
- (03-phase-a) The rules-only dev score (field_accuracy 0.997, intent_f1 1.000) is overfit: the lexicons were written after reading all 60 labelled threads. On the 40 unlabelled threads (eyeballed), about 8/40 intents looked wrong, 3 injections were missed (D086, D094, D100) and 1 escalation was missed (D074). Report a held-out estimate next to the dev numbers.
- (03-phase-a) Rules can't read Hinglish number words ("ikkees ko subah"), some pickup wording ("उठवा लीजिए"), or weekday deadlines on status queries (D056). These are left for the LLM.
- (01-kit-understanding) Dev booking ceiling is 59/60: slot S0118E has 1 place left but labels D052 and D055 both expect it booked; in a sequential run the second gets 409 → awaiting_customer.
- (01-kit-understanding) Labels D002/D060 expect `vehicle: null` for customers with a single named car, unlike D007/D016/D043; both are acceptable_abstain.

## Evaluation method
- (09) dev/challenge (40 hard threads, written independently): pre-fix 0.973 (0.966 at FAILURE_RATE=0.4) with every hard rule perfect, and X42 idempotent. Nine general fixes were derived from it, so the after-fix 0.989 is not independent and never a headline number. In the after-fix runs the primary model was out of daily quota, so 3.1 Flash Lite served most threads.
- Prompt leak: the first phase B prompt quoted phrases (and one registration plate) from fresh threads. The old fresh score was 0.991; with a generic prompt it is 0.985. `test_prompt_leak.py` now blocks any 3-word overlap with dev/fresh/heldout/unlabelled threads. dev/heldout (10 threads, labelled in a separate session) is a run-once cross-check. The placeholder results.json pools fresh-clean + heldout (n=40): 0.970.
- (05-phase-b-stage1-fresh-set) dev/labelled (60) is contaminated: rules were written after reading it. dev/fresh = 30 random unlabelled threads (seed 2027), labels drafted by Claude without running the agent, then human-reviewed (1 fix). No tuning on fresh after the phase A baseline (split 15/15 if needed); results.json reports phaseB-fresh. Caveat: labels may share the rules' blind spots; all 40 unlabelled threads were read once in phase A.

## Workflow pattern
- (06-phase-b-stage2) Chosen: one extraction call (structured output) + rules as a voting/safety net + conditional tie-break call (only on intent/escalation disagreement) + code evaluator with one repair call. Measured: 1.23–1.25 calls and ~2K tokens per thread.
- (06-phase-b-stage2) Rejected: routing by intent (a first classification call doubles calls, and a misroute loses fields), sectioning (one call per field group multiplies tokens and loses cross-field context), orchestrator-workers (overkill for one short thread, many calls), LLM-as-judge (an extra call that the code checks already cover more cheaply and deterministically).
- (07-stage3) Phase B decisions consolidated in docs/02-architecture-plan.md §8 (supersedes §6.1: Flash replaced by the Flash Lite → Flash Lite → Gemma chain).
- (07-phase-d-deploy) Live site: one container (mock-tools internal + agent), PROCESS_RATE_PER_MIN=5 per IP, LLM_DAILY_CAP=50 then rules-only tickets; seed = real phaseB-dev + phaseB-fresh tickets with threads (traces of that run were lost when the container was recreated; compose now mounts ./data).

## Final evaluation (session final-eval, 10 Dec)
- dev/gauntlet (200, labels by Claude) run once, pre-fix: 0.957 field acc, 2 forbidden bookings (G006, G054). Cause: three general date bugs (named month ignored, weekday restating a date, "day after tomorrow" = +1). Fixed in 433e750 with synthetic tests. Not rerun end-to-end (quota); offline 12/14 wrong-date threads now resolve.
- fresh+heldout run together (dev/fresh-heldout, one reset; label capacity checked first). First run (fresh-heldout-final) was mixed: per-day 429 on the first key at D085, then a ~5 min Docker VM freeze (D088 306 s wall, 12.9 s in the agent) and 2 rules-only threads. Redone as fresh-heldout-v2 with a new key: 0.977, 39 threads on 3.5 Flash-Lite and D071 on 3.1 via our own per-minute limiter. results.json = v2 via eval/write_results.py. Same code, two runs: 0.986 vs 0.977.
- Two keys were rejected before v2: one with HTTP 402, one with 403 "free tier is not available for this project". The free tier is a brief requirement, so no billing was enabled.
- Leak test now covers the gauntlet; 6 generic English 3-grams shared by coincidence (the prompt predates the gauntlet) are allowlisted for the gauntlet only.
- A booking into a different slot than the customer asked for is treated as a hard-rule failure even though score.py only counts label-forbidden bookings.
- Open, not fixed: merge does not fall back to the rules' slot when the LLM cites the dealer's confirmation (D088) or says no slot (D062); payment_query vs complaint on bill disputes (5 gauntlet); cancel with a new fault leaves issue none (5); two-car vehicle (7).

## UI redesign (session ui-redesign, 10 Dec)
- Cockpit redesign built on branch `ui-redesign`, kept off `main` (Render auto-deploys `main`) until explicitly approved.
- "Mark as handled" / "Send to manager" in the cockpit are a demo held in page memory only, labelled "demo, not saved".
- The row's "Book slot" only opens the detail drawer, so the UI can never book a slot the customer didn't ask for.
