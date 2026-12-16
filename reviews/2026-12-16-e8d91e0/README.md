# The review of e8d91e0 (2026-12-16)

e8d91e0, "Take in the review of ea6c291 before the full check", is the implementer's commit for the block
`blocks/ea6c291-followup.txt`. Its parent is ea6c291. The implementer's report is
`worker-reports/worker-report-e8d91e0.md`.

## Result

* No error in `src/` or in what the tests do. Every item of the block is carried out, but in part its 2.7,
  third point, and the "later run" of its 2.1 in the documents; the two defects of the part script below are
  defects of its 1.5 and 1.3 that its cases did not reach.
* No defect on the path that a full check takes, but a signal in the moment between the first line of a run and
  its handler, or between the last line of a refusal or of a state alone and the giving back of the handlers.
  The rest needs a failure of the script brought about by the review (for the race, two at once, which a sample
  that keeps failing could also give), a command of the state that leaves a process behind, a record changed by
  hand, a trial (a directory chosen for one, with a `:` or, as the first audit of the block found, a `,` in its
  path; the helper's own commands), a list without an entry, or a command line that is not UTF-8.
* `tests/mutation_part.py`: two defects, a race of two failures that leaves the processes of the part running
  and a wait without a bound after the kill of a command of the state, five smaller points, and the refusal of a
  directory that holds only a `__pycache__/`, which the user decided to keep (`reports/report-P.md`).
* `tests/mutation_records.py`: no wrong exit code 0 from records that the part script writes; corners with
  records changed by hand, an empty list, and a temporary directory whose path holds `:`
  (`reports/report-R.md`).
* The documents: two facts of the record of the last round's trials, and two dated records that 2884f2d wrote
  changed in place, as the block asked against its own rule (`reports/report-D.md`).
* The user decided on 2026-12-16, as the reviewer recommended: the implementer's two questions (the first as
  its (b), the second as its (a) and wider), a list without an entry refused, and the check of a clean tree kept
  as it is with the rule worded after it. When the audits of the block found them, the user decided four more
  the same day: a failure of the part script before its `command:` line, which but for a failure to write the
  record leaves no line in it, writes one; a run without a state before is read, for its line STALE and the names
  that the list lacks, as one of the commit of the check; a run that selects no entry needs no control; and a run
  without a state before gets nothing more named after its report but its failure line and its line STALE (the
  last two narrow an approved sentence of the plan). `blocks/e8d91e0-followup.txt` carries them out.

## What is here

* `reports/`: the three reports.
* `records/`: the records of the trials of `reports/report-P.md` (66 records and the stacks of a watchdog),
  made with `tools/part-script/for-e8d91e0/`.
* `records-of-the-reviewer/a-byname-119.txt`: one real entry through the new command of a part.
* `reader-outputs/`: the outputs of the reviewer's reader and of the script on the reader's cases, on the real
  records and on the random combinations.
* `baseline.sh`, `baseline.log`: the document scripts, the list script and the suite with pytest-xdist 3.9.0
  and 3.8.0 at e8d91e0.
* `notes.md`: what the reviewer checked itself.
* `block-audit/`: the audits of `blocks/e8d91e0-followup.txt`.
* The reviewer's reader of the records, brought to the form 4 and to the rules of the block of ea6c291, with
  416 cases (`notes/cases-e8d91e0.txt` says what each expects by those rules, before the user's decisions of
  2026-12-16; the reader is brought to them at the review of the next commit): `tools/records-reader/`.

Paths: `$SP` stands for the reviewer's scratch directory, `$SP_BELOW_TMP` for the same below another
temporary root, and `$SP(cut)` for such a path that the record cut.
