# dev/fresh-heldout: the results.json set (40 threads)

A plain copy of `dev/fresh` (30) + `dev/heldout` (10), so both run in one `/admin/reset`, in thread-id order
(D061–D100, the order of `dev/unlabelled`). Checked before the run: the combined labels never book a slot past
its capacity, so one reset gives every label the slot state it assumes. Don't edit these files; edit the originals.

```
python eval/harness.py --threads dev/fresh-heldout/threads --labels dev/fresh-heldout/labels --name fresh-heldout-final --report-folder
```
