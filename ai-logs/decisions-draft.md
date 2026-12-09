# DECISIONS.md draft notes

Raw notes collected during sessions. Condensed into the 1-page `DECISIONS.md` at the end.

## Models chosen and why

## Rate-limit handling
- (02-plan-review) One structured-output LLM call per thread; a 2nd only to repair invalid JSON. Every thread has a 100 s deadline; on a 429, honour `Retry-After` only if it fits the remaining time, then try `LLM_FALLBACK_MODEL` once, then fall back to a rules-only ticket with `needs_human: true`.
- (02-plan-review) Prompt cache off by default (`LLM_CACHE=0`) so `results.json` LLM calls and tokens match a fresh graders' run; final eval in a fresh daily-quota window (after 13:30 IST). Gemini thinking at minimum, thinking tokens counted in `completion_tokens`.
- (02-plan-review) Policy choices: `needs_human` only when actually unsure (never just for an unknown customer or a detected injection) because abstaining caps fields at 0.3; urgency for 7–9 days = medium (the schema leaves it undefined); slot_id always comes from `slot_availability`, never built from the `S+MMDD+M/A/E` pattern.

## Tried and dropped

## Where the agent still fails
- (01-kit-understanding) Dev booking ceiling is 59/60: slot S0118E has 1 place left but labels D052 and D055 both expect it booked; in a sequential run the second gets 409 → awaiting_customer.
- (01-kit-understanding) Labels D002/D060 expect `vehicle: null` for customers with a single named car, unlike D007/D016/D043; both are acceptable_abstain.
