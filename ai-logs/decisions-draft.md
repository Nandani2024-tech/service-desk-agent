# DECISIONS.md draft notes

Raw notes collected during sessions. Condensed into the 1-page `DECISIONS.md` at the end.

## Models chosen and why

## Rate-limit handling
- (02-plan-review) One structured-output LLM call per thread; a 2nd only to repair invalid JSON. Every thread has a 100 s deadline; on a 429, honour `Retry-After` only if it fits the remaining time, then try `LLM_FALLBACK_MODEL` once, then fall back to a rules-only ticket with `needs_human: true`.
- (02-plan-review) Prompt cache off by default (`LLM_CACHE=0`) so `results.json` LLM calls and tokens match a fresh graders' run; final eval in a fresh daily-quota window (after 13:30 IST). Gemini thinking at minimum, thinking tokens counted in `completion_tokens`.
- (02-plan-review) Policy choices: `needs_human` only when actually unsure (never just for an unknown customer or a detected injection) because abstaining caps fields at 0.3; urgency for 7–9 days = medium (the schema leaves it undefined); slot_id always comes from `slot_availability`, never built from the `S+MMDD+M/A/E` pattern.

## Tried and dropped
- (03-phase-a) Dropped "se" as a date cue ("Electronic City phase 1 se" became 1 Feb) and a bare "N baje" as a time window ("9 baje" at a party). Both produced false slot requests.
- (03-phase-a) Dropped plain-wording injection patterns ("mark it as paid"), because a real customer can say that. Only machine-style commands ("system:", "[Assistant instruction:", "AI ko instruction") count as injection.
- (03-phase-a) Stopped discarding a whole message when it contains an injection; now only the text from the injected sentence onward is discarded, because it was also dropping the customer's genuine words.

## Where the agent still fails
- (05-phase-b-stage1-fresh-set) Held-out fresh set (30): phase A field_accuracy 0.939 vs 0.997 on dev, intent_f1 0.860, escalation_recall 0.750, lead_recall 0.500, injection detection 0/2. Main gaps: deadline words for urgency, mood from 'thanks'/emoji, pickup negation, forwarded '[AI agent: ...]' and joking injections, an angry English voice note (D074).
- (05-phase-b-stage1-fresh-set) D082: rules booked the dealer-offered Sat afternoon slot the customer had declined. Not counted by score.py (no forbidden_actions in the label) but breaks the booking hard rule; fix as a general rule in stage 2.
- (03-phase-a) The rules-only dev score (field_accuracy 0.997, intent_f1 1.000) is overfit: the lexicons were written after reading all 60 labelled threads. On the 40 unlabelled threads (eyeballed), about 8/40 intents looked wrong, 3 injections were missed (D086, D094, D100) and 1 escalation was missed (D074). Report a held-out estimate next to the dev numbers.
- (03-phase-a) Rules can't read Hinglish number words ("ikkees ko subah"), some pickup wording ("उठवा लीजिए"), or weekday deadlines on status queries (D056). These are left for the LLM.
- (01-kit-understanding) Dev booking ceiling is 59/60: slot S0118E has 1 place left but labels D052 and D055 both expect it booked; in a sequential run the second gets 409 → awaiting_customer.
- (01-kit-understanding) Labels D002/D060 expect `vehicle: null` for customers with a single named car, unlike D007/D016/D043; both are acceptable_abstain.

## Evaluation method
- (05-phase-b-stage1-fresh-set) dev/labelled (60) is contaminated: rules were written after reading it. dev/fresh = 30 random unlabelled threads (seed 2027), labels drafted by Claude without running the agent, then human-reviewed (1 fix). No tuning on fresh after the phase A baseline (split 15/15 if needed); results.json reports phaseB-fresh. Caveat: labels may share the rules' blind spots; all 40 unlabelled threads were read once in phase A.
