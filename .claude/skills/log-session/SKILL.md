---
name: log-session
description: Write the structured AI-log entry for the current Claude Code session into ai-logs/ (session summary, index row, corrections). Use when the user runs /log-session, says "log this session", or is wrapping up a chunk of work.
argument-hint: "[short-slug e.g. agent-core]"
disable-model-invocation: true
allowed-tools: Read Write Edit Bash(ls *) Bash(git log *) Bash(git diff *) Bash(git status *)
---

# Log this session into ai-logs/

You are writing the human-readable record of THIS session for the Trackaroo graders, who judge
"how well the candidate directed the AI". Be factual and specific. Never invent work that did
not happen in this conversation. Never include API keys or the contents of `.env`.

## Context gathered automatically

Existing session logs:
!`ls ai-logs/sessions 2>/dev/null || echo "(none yet)"`

Recent commits:
!`git log --oneline -15 2>/dev/null || echo "(no commits)"`

Uncommitted changes:
!`git status --short 2>/dev/null || echo "(not a git repo)"`

Slug given by the user: `$ARGUMENTS`

## Steps

1. **Pick the file name.** Next number = highest `NN` in `ai-logs/sessions/` + 1 (ignore
   `_TEMPLATE.md`; start at `01`). Slug = `$ARGUMENTS` if given, otherwise 2–3 kebab-case words
   describing this session's goal. File: `ai-logs/sessions/NN-slug.md`.

2. **Write the session file** by filling in `ai-logs/sessions/_TEMPLATE.md` exactly (same
   headings, same order). Rules per section:
   - *Goal*: one or two sentences: what the user set out to do in this session.
   - *What I asked the AI to do*: the user's key prompts, paraphrased tightly, in order. Mark
     prompts that set direction or constraints (not "continue", "ok").
   - *What the AI produced*: files created/changed (paths) and commits (hash + message).
   - *Where I corrected or overrode the AI*: every place the user rejected, fixed, or redirected
     the AI's output, and why. This is the most important section. If none, write "None this
     session".
   - *Decisions made*: technical choices with the one-line reason. Each one may later feed
     DECISIONS.md.
   - *Verification*: what was actually run/tested (commands, eval scores) and the result. If
     nothing was verified, say so plainly.
   - *Open issues / next session*: what is left.
   - *Transcript*: `ai-logs/transcripts/NN-slug.txt`.

3. **Update the index** `ai-logs/README.md`: append one row to the Sessions table:
   `| NN | YYYY-MM-DD | [slug](sessions/NN-slug.md) | one-line outcome |`.

4. **Update `ai-logs/corrections.md`**: append one bullet per correction from step 2
   (`- **NN-slug**: AI did X → I changed it to Y because Z`). Skip if none.

5. **If a decision belongs in DECISIONS.md** (model choice, rate-limit strategy, something tried
   and dropped, a known failure), append it under the matching heading in
   `ai-logs/decisions-draft.md`.

6. **Finish by telling the user exactly this**, filled in:

   > Logged as `NN-slug`. Now run:
   > `/export ai-logs/transcripts/NN-slug.txt`
   > then commit: `git add ai-logs && git commit -m "docs(ai-logs): session NN-slug"`

   (You cannot run /export yourself; it is a user command.)
