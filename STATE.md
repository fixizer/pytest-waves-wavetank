# State

Where the reviewer's work stands, for whoever takes it up next. Dates are those of the machine (KST).
Updated on 2026-12-14.

## pytest-waves

* `stage-8-whole-group-selection` is at 696098a, `main` at 903aef4. The latest release is 0.2.1.
* The full mutation check of stage 8 has not started.

## The round in progress

* The review of 32206b2 and 696098a (`reviews/2026-12-14-696098a/`) found no error in `src/` or in what
  the tests do. It found defects of `tests/mutation_part.py`, statements about what runs do that runs do
  not support, and gaps of the procedure of the full check.
* `blocks/696098a-followup.txt` asks the implementer for one more commit before the full check. Its
  section 4 holds the user's decisions of 2026-12-14, among them where things are kept: what the
  project's procedures rely on goes into the project's repository (a script for the list and the syntax
  trees, a script that reads the records of the parts, the records of the full check, and how the command
  of a part is tried); the reviewer's tools and records stay here.
* The block was audited by an independent reader before it was handed over: once in its first form
  (`reviews/2026-12-14-696098a/audit-block-696098a-followup.md`) and once after the additions of the
  same day, with follow-up checks of the corrections (`reviews/2026-12-14-696098a/block-audit-2/`).
  The points that the block adds beyond the user's decisions are marked in it as the review's (its
  item 3.7), and the user is asked to confirm them.
* The temporary branch `review-696098a-handoff` of the project's repository, which held this material
  for some hours on 2026-12-14, is deleted; everything that was on it is here.

## Next

1. The implementer's commit on top of 696098a.
2. Its review, at full depth: the trials of `tests/mutation_part.py` again (`tools/part-script/`), the two
   new scripts, the documents.
3. Before the full check, `tools/part-script/check_records.py` is brought up to the rules of the block
   (the last line that counts is an entry's verdict; the lines of the runs with pytest-xdist 3.8.0 are
   listed apart), so that the records can be read independently of the project's own script.
4. The full check, on the user's go: 326 entries in 29 parts with pytest-xdist 3.9.0, about 36 hours.
   While it runs, the reviewer runs nothing heavy on the machine.
5. The records read with both scripts; then main on the user's go, and 0.3.0, whose upload only the user
   approves.
