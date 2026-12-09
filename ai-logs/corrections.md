# Where I corrected the AI

Every place I rejected, fixed or redirected the AI's output, across all sessions. Newest last.

- **02-plan-review**: AI listed issues, risks and questions with solutions mostly implicit → I asked for a concrete solution for every item, each checked against the starter repo must-haves (README/BRIEF/CLAUDE.md), because nothing from the kit rules may be dropped.
- **02-plan-review**: AI used the shorthand `S+MMDD+M/A/E` → I asked for a plain explanation; it became decision 6 in the plan (always use the slot_id from slot_availability, never build it) because the format is undocumented.
- **05-phase-b-stage1-fresh-set**: AI labelled D090 mood neutral → I changed it to frustrated because "irritating hai" is annoyed-but-polite, same as dev D009.
- **05-phase-b-stage1-fresh-set**: AI's fresh-set README only said "pending review" → I had it state the labels are Claude-drafted and human-reviewed and may share the rules' blind spots, so the fresh score is read as an estimate.
- **06-phase-b-stage2-llm**: AI counted llm_calls only for answered requests → I made it count every request sent (429/5xx included, 0 tokens) because usage must be honest.
- **06-phase-b-stage2-llm**: AI set needs_human when the LLM failed → I removed it because rules-only scored 0.939 on fresh and needs_human caps fields at 0.3; logged as llm_fallback=rules_only instead.
- **06-phase-b-stage2-llm**: AI used gemini-3.5-flash + one fallback with a global limiter and same-model retries → after it surfaced Flash's 20 RPD, I set the chain 3.5 Flash Lite → 3.1 Flash Lite → Gemma 4 31B from my AI Studio limits, with per-model limiters, skip-to-next on a full minute budget, and per-day vs per-minute 429 handling, because ~200 hidden threads need ~240 requests.
- **06-phase-b-stage2-llm**: I required a Flash Lite vs Gemma bench before locking the order instead of trusting quota numbers; Gemma failed 5/10 and took 20–74 s, so it stays last.
- **06-phase-b-stage2-llm**: I banned prompt caching and casual full eval runs (shared daily quota) and set a 50/day live-site LLM cap.
- **07-phase-d-deploy**: AI offered to set LLM_API_KEY as a host secret from .env → I told it not to set the key at all and added it myself, because only I should enter the key in the host UI.
- **07-phase-d-deploy**: AI's plan was HF Spaces; when HF returned 402 (Docker Spaces need PRO) I chose Render free and did the web setup myself, instead of paying or trying other hosts.
- **07-phase-d-deploy**: I ordered deploy before the UI to surface hosting problems early (it caught the HF PRO requirement).
- **08-phase-c-ui**: The AI's stage-2 prompt quoted phrases from fresh threads. I had it replace them with generic examples, add a permanent leak test and re-measure, because a contaminated fresh score would overstate results.json.
- **08-phase-c-ui**: The AI could have labelled the held-back threads itself. I labelled them in a separate chat that never saw the code, and forbade using them for tuning, so there is one truly independent check.
- **08-phase-c-ui**: The AI recommended pooled n=40 for results.json. I took it only as a placeholder until after the UI.
- **08-phase-c-ui**: I kept the heldout urgency finding (D068/D100) as a note. It may be fixed only if dev shows the same pattern, so heldout stays clean.
