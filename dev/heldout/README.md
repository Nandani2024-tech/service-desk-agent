# dev/heldout: independent check set (10 threads)

**What it is:** the 10 threads from `dev/unlabelled/threads` that were held back when `dev/fresh` was drawn
(seed 2027): D062 D065 D068 D073 D075 D076 D083 D085 D097 D100. The thread files are unchanged copies of the kit's files.

**Why it exists:** in Stage 2 the extraction prompt was found to contain example phrases taken from `dev/fresh`,
which inflated the first phaseB-fresh score. These 10 threads never shaped the prompt, the rules or any example,
so they are the cleanest check available.

**How they were labelled:** in a separate Claude chat session that never saw the agent's prompt or code. That
session followed the dev label conventions (cited in each label's `notes`) and used `mock-tools/data/customers.json`
and `slots.json` (the initial slot state). Each label has `label_source`, which changes to "human-reviewed" after the
human spot-check.

**Borderline calls (check these first):**
- D062: drop delivery of a ready car today evening, labelled pickup_drop + booked S0115E, `acceptable_abstain: true`.
- D073 and D100: mood neutral vs frustrated (chose neutral).

**Rules:**
- Run the agent on this set **once** per prompt version. Never tune prompts, rules or examples on it.
- Never copy any phrase from these threads into the prompt or the lexicon.
- n = 10 is small: report it as a cross-check next to phaseB-fresh, with its confidence interval.

**How to run (from the repo root, with the stack up):**
```
python eval/run_dev.py --agent http://localhost:8000/process --tools http://localhost:8081 --threads dev/heldout/threads --out eval/outputs-heldout
python eval/score.py --outputs eval/outputs-heldout --labels dev/heldout/labels --tools http://localhost:8081
```
