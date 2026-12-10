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
- **09-challenge-fixes**: "Received" showed the eval run time and the desk didn't say the data was sample data. I had the AI switch to each thread's own date and add a demo banner, so reviewers aren't misled.
- **09-challenge-fixes**: The AI typed the landing-page numbers in by hand. I required them to be read from results.json, so the page and the report always match.
- **09-challenge-fixes**: The AI put "Try a live message" in the System health tab and car buyers as a badge in the blue group. I made the composer a visible button at the top of the queue and buyers a separate group with interest, evidence and "Pass to sales", because the brief's hidden-buyer handover is a core requirement.
- **09-challenge-fixes**: I ordered an evaluation with strictly no code changes first, then approved each fix with exact rules and false-positive cases, so the fixes stay general and every change is a decision I made.
- **09-challenge-fixes**: I kept the challenge set out of results.json and had the after-fix report marked as no longer independent, because the fixes were derived from it.
- **09-challenge-fixes**: I replaced the AI's two filter chips with a single "Show:" dropdown with counts plus a search box, which is simpler for a non-technical advisor.
- **10-safety-words-prompt-revert**: The AI compared before/after runs served by different models. I supplied a new key and required a same-model dev comparison, because a model change can hide or fake a regression.
- **10-safety-words-prompt-revert**: The AI's rules had no Hindi safety words, so the fallback LLM missed X38. I had general domain words added (not dataset phrases) with its own test wording, so the rules net catches safety risks in Hindi too.
- **10-safety-words-prompt-revert**: The AI's reworded mood and pickup prompt lines caused regressions. I ruled "fix generically or revert". An A/B showed both lines were at fault, so they were reverted (fix 9 stays in the rules).
- **11-final-eval**: The harness wrote flat report files that a same-name rerun would overwrite → I required a new folder per run and no overwrites, because every earlier report is evidence.
- **11-final-eval**: The AI proposed a harness pooling option for fresh+heldout → I chose a simple copy-and-score-once method, used only if the sets conflict on slots (they didn't), to keep the harness simple.
- **11-final-eval**: The AI kept the reruns going on the old key's fallback model → I stopped the shell and switched keys, because results.json had to come from the primary model.
- **11-final-eval**: The AI recommended rerunning gauntlet and challenge after the date fix → I ruled "no more runs", to protect quota and the deadline; the gauntlet row is reported as pre-fix.
- **11-final-eval**: I made results.json conditional on a clean primary-model run; when D071 went to the fallback via our own limiter, the AI asked first and I accepted it with disclosure.
- **11-final-eval**: I had the AI find why D062/D088 lost the slot and document it without fixing it, because a fix would need another full run.
