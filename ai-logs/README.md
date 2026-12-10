# AI logs

How I used AI to build this project. Start here.

## Tools used
| Tool | Used for |
|---|---|
| Claude Code (CLI) | All implementation: agent, eval harness, cockpit, landing page |
| Claude (claude.ai) | Planning: reading the brief, repo setup, this logging system ([00-planning-chat.md](00-planning-chat.md)) |

## How to read this folder
| Path | What it is | How it's made |
|---|---|---|
| `sessions/NN-slug.md` | One structured summary per session: goal, prompts, output, **corrections**, verification | `/log-session` skill at the end of each session |
| `transcripts/NN-slug.txt` | Full readable transcript of that session | `/export` in Claude Code |
| `corrections.md` | Every place I rejected or fixed the AI's output, across all sessions | `/log-session` |
| `decisions-draft.md` | Running notes that became `DECISIONS.md` | `/log-session` |
| `prompts.md` | Every prompt I typed, timestamped | Automatic hook (`.claude/hooks/log_prompt.py`) |
| `raw/*.jsonl` | Raw Claude Code session files, API keys redacted. Safety net in case an export was missed | Automatic hook on session end (`.claude/hooks/archive_transcript.py`) |

## How I directed the AI
- Project rules live in [`CLAUDE.md`](../CLAUDE.md), so every session starts with the same constraints.
- One session per chunk of work, logged when it ends.
- I verified with the official `eval/score.py` before trusting any change.

## Sessions
| # | Date | Session | Outcome |
|---|---|---|---|
| 00 | 2026-12-09 | [planning-chat](00-planning-chat.md) | Read the brief, set up repo and this logging system |
| 01 | 2026-12-09 | [kit-understanding](sessions/01-kit-understanding.md) | Measured tool failures/latency, mapped schema rules + scoring, profiled dev data → docs/01-kit-understanding.md |
| 02 | 2026-12-09 | [plan-review](sessions/02-plan-review.md) | Reviewed the Munshi plan against kit facts: 12 issues resolved, plan revised and committed (a34dd88) |
| 03 | 2026-12-09 | [phase-a](sessions/03-phase-a.md) | Rules-only agent + tools client + act in Docker; 141 tests; baseline 0 duplicates / 0 missing tickets under default failures; dev score flagged as overfit |
| 04 | 2026-12-09 | [understanding-issues-in-phase-a](sessions/04-understanding-issues-in-phase-a.md) | Plain-language walkthrough of phase A, test commands and phase B plan; I re-ran the eval myself (my-check) and it matched the baseline |
| 05 | 2026-12-09 | [phase-b-stage1-fresh-set](sessions/05-phase-b-stage1-fresh-set.md) | 30-thread held-out set (AI-drafted, human-reviewed); phase A falls from 0.997 dev to 0.939 fresh field_accuracy, 0/2 injections; found a forbidden-style booking (D082) |
| 06 | 2026-12-09 | [phase-b-stage2-llm](sessions/06-phase-b-stage2-llm.md) | LLM layer on a Flash-Lite→Flash-Lite→Gemma chain (Flash dropped: 20 RPD); phaseB-fresh 0.991 field / 1.000 intent_f1, 1.23 calls, ~2K tokens; 0 duplicates/forbidden |
| 07 | 2026-12-09 | [phase-d-deploy](sessions/07-phase-d-deploy.md) | Phase B decisions in plan §8; one-container deploy with real seed, per-IP limit, 50/day LLM cap; HF needs PRO → live on Render (munshi-v1pi.onrender.com), all checks pass |
| 08 | 2026-12-09 | [phase-c-ui](sessions/08-phase-c-ui.md) | Hardcode check found prompt leak from fresh → generic prompt + leak test; clean fresh 0.985, independent heldout 0.927; placeholder results.json (n=40, 0.970); advisor UI + landing page live on Render |
| 09 | 2026-12-10 | [challenge-fixes](sessions/09-challenge-fixes.md) | UI review items (composer, car-buyer queue, manager handover, Show dropdown, search); challenge set passes all hard rules (0.973, 0.966 at 40% failures); 9 approved general fixes -> dev 0.991, challenge 0.989 (fallback model, not independent) |
| 10 | 2026-12-10 | [safety-words-prompt-revert](sessions/10-safety-words-prompt-revert.md) | New key restores primary model; Hindi/Hinglish safety words in rules; mood/pickup prompt lines reverted after a same-model A/B; dev back to 0.988 |
| 11 | 2026-12-10 | [final-eval](sessions/11-final-eval.md) | Gauntlet (200) found 3 date bugs → 2 forbidden bookings, fixed with tests; results.json = fresh+heldout v2 (1.000 / 0.977 / 1.000, 1.20 calls, 2,031 tokens); one-page DECISIONS, submission README, key scan + clean-clone check, pushed |
| 12 | 2026-12-10 | [ui-redesign](sessions/12-ui-redesign.md) | Cockpit redesign on branch ui-redesign (sidebar, grouped rows, drawer, demo mark-as-handled, J/K/Enter/Esc, Hindi); screenshots + click-through at 1440/1024 px; not merged |
