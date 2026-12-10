# Session 10: safety-words-prompt-revert

| | |
|---|---|
| **Date** | 2026-12-10 |
| **Tool** | Claude Code (model: Claude Opus 5.5) |
| **Transcript** | [transcripts/10-safety-words-prompt-revert.txt](../transcripts/10-safety-words-prompt-revert.txt) |

## Goal
Get the primary model (gemini-3.5-flash-lite) back with a new key and close the Hindi safety-risk gap found on challenge. Then check whether the after-fix dev regressions (D005, D012) came from the prompt changes, comparing both runs on the same model.

## What I asked the AI to do
1. **(constraint)** I put a new key from a different Google project into .env myself. Recreate the container, make ONE test call and confirm from the logs that gemini-3.5-flash-lite answered. If it falls back, stop and tell me.
2. **(direction)** Add general Hindi/Devanagari/Hinglish safety words to the escalation net (brakes not working / car not stopping, smoke, fire, steering locked, unsafe to drive) as domain words, not dataset phrases. Unit tests in your own wording. Note in the decisions draft that the gap was found on challenge.
3. **(direction)** Re-run dev (60) on the primary model and check D005 and D012. If the prompt change caused them, fix generically or revert that wording. Show dev before/after on the same model. Commit, push, STOP and wait for "final run".
4. Asked for the wrap-up commands.

## What the AI produced
- Files:
  - `agent/app/pipeline/rules/lexicon.py`: multilingual safety domain words. The Devanagari fire word no longer matches "आगे" (ahead).
  - `agent/tests/test_general_fixes.py`: 12 positive and 4 negative safety tests in our own wording.
  - `agent/app/llm/extract.py`: the mood and final_slot prompt lines were reverted to the pre-fix wording; the customer_name field was kept.
  - `eval/reports/phaseB-dev-primary-after.md` and `eval/reports/phaseB-dev-primary-final.md`.
  - `docs/03-challenge-eval.md` section 8.
  - `ai-logs/decisions-draft.md`.
- Commits:
  - `88581ed` fix(rules): Hindi/Devanagari/Hinglish safety words in the escalation net
  - `affdd63` fix(llm): revert the new mood and pickup prompt lines; same-model dev check

## Where I corrected or overrode the AI
- **Model confound.** The AI's after-fix comparison mixed models (most threads were served by the fallback after a daily quota hit). I supplied a new key and required the dev before/after on the same model before trusting any conclusion.
- **Safety-word gap.** The AI's rules had no Hindi words for brake failure, smoke or fire, so a Hindi safety risk relied on the LLM alone. I ordered general domain words (not phrases from the dataset) with tests in its own wording.
- **Prompt rewording.** I set the rule: if the AI's prompt rewording caused the regressions, fix it generically or revert it. The test showed it did cause them, so the AI reverted both lines rather than tuning them further.

## Decisions made
- **Safety domain words in English, Hinglish and Devanagari in the rules net:** the rules are the floor when the LLM (especially the fallback model) misses a safety risk.
- **Fire word bounded:** "आग" must not be followed by another Devanagari letter, so "आगे" (ahead) is not fire.
- **Mood (fix 8) and pickup (fix 9) prompt lines reverted:** they hurt D012 and D048 on the primary model, and fix 8 didn't fix X15 either way. Fix 9 stays in the date rules (`keep_requested`).
- **No tuning on single-run misses** (D005, D013, D030, D032): they look like run-to-run variance.

## Verification
- **Test call:** the logs showed llm_model = gemini-3.5-flash-lite, 1 call, 0 429s, no fallback.
- **Tests:** `pytest` 255 passed, including the prompt-leak test.
- **Safety-word coverage:** the rules catch 4/5 labelled safety threads (X13 is left to the LLM), with 0 new false positives on dev, fresh or heldout. Two existing overlaps are on legal_threat threads, where legal has priority.
- **Prompt A/B on a 10-thread subset, 2 runs per variant, primary model:**

  | thread | new lines wrong | old lines wrong |
  |---|---|---|
  | D012 mood | 2/2 | 0/2 |
  | D048 slot | 2/2 | 0/2 |
  | X15 mood | 2/2 | 2/2 |

- **Pickup/drop challenge threads (X07, X28, X29, X39)** after the revert: field_accuracy 1.000.
- **Dev on the primary model:**

  | run | field_accuracy |
  |---|---|
  | before the fixes | 0.988 [0.977, 0.995] |
  | with the new lines | 0.983 [0.971, 0.992] |
  | after the revert | **0.988** [0.979, 0.995] |

  - Hard rules all 0.
  - Lead precision 0.917 → 1.000; calls 1.25 → 1.15.

## Open issues / next session
- **"Final run":** fresh + heldout once on the primary model, then results.json, re-seed with `--traces-db`, redeploy.
- **DECISIONS.md:** the prompt leak and fix, the challenge-derived fixes (challenge no longer independent), the model-mix caveat, the withdrawn fix 8, and the safety words.
- **README:** `README.md` shows as deleted and `README_Trackaroo.md` is untracked (my rename). A README.md must exist for submission.
- **Submission** before 11:59 IST, 10 Dec.
