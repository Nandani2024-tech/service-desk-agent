# dev/fresh: held-out test set (30 threads)

- **Source:** 30 of the 40 threads in `dev/unlabelled/threads`, drawn with `random.seed(2027); random.sample(ids, 30)`.
  Held back (not labelled): D062 D065 D068 D073 D075 D076 D083 D085 D097 D100.
- **Labels:** drafted by Claude from the thread text, `mock-tools/data/customers.json` and `slots.json`
  (initial slot state), following the conventions of `dev/labelled` labels. The agent was **not** run on these
  threads while labelling. Each label carries `label_source`; it changes to "human-reviewed" after review.
- **Review:** labels were drafted by Claude and then human-reviewed (one correction: D090 mood
  neutral → frustrated). Because the same AI that wrote the phase A rules drafted these labels, the labels
  may share the rules' blind spots; the fresh score is an estimate, not ground truth.
- **Caveat:** in phase A, all 40 unlabelled threads were read once (no scoring). Two general bugs found
  there were fixed (addresses like "15th cross" read as dates; a broken `pick-?up nahi` pattern). No lexicon was tuned on them.
- **Rule:** never tune prompts or rules on these threads after the phase A fresh baseline. If tuning is
  needed, split 15/15 and report only the untouched 15.
