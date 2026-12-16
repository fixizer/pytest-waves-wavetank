# The review of 322bc21 (2026-12-16)

322bc21, "Take in the review of e8d91e0 before the full check", is the implementer's commit for the block
`blocks/e8d91e0-followup.txt`. Its parent is e8d91e0. The implementer's report is
`worker-reports/worker-report-322bc21.md`.

## Result

* No error in `src/` or in what the tests do, and nothing that changes what a full check records or concludes.
  Every point of the block is carried out in the code.
* `tests/mutation_part.py`: every case of the block's section 1 and 1.4 shows the defect at e8d91e0 and what the
  block asks at 322bc21; beyond them no defect on the path of a full check and no new one off it; two points of
  its documents, a trial missing for a change of `cut_off`, and two points of the helper (`reports/report-P.md`).
* `tests/mutation_records.py`: 483 cases, 162 readings of real records and 2,400 random combinations without a
  wrong exit code or a traceback; corners that only a record changed by hand reaches (`reports/report-R.md`).
* The documents: errors of fact in the record of the trials of the round of e8d91e0, the review's reasons of three
  decisions not marked as the review's, a moment of the signals described the wrong way round, a bound of 195 s
  where about 196 s was measured, and smaller points (`reports/report-D.md`).
* The user decided the same day that the full check starts on 322bc21, and that what the review found goes into
  the commit after the check (`blocks/322bc21-full-check.txt`).

## What is here

* `reports/`: the three reports.
* `records/`: the records of the trials of `reports/report-P.md` (103 files; one whose name held the byte 0xff
  holds `xff` instead).
* `records-of-the-reviewer/a-byname-251.txt`: one real entry through the command of a part of 322bc21.
* `reader-outputs/`, `reader-notes/`: the outputs and notes of the reviewer's reader on its cases, on the real
  records and on the random combinations.
* `baseline.sh`, `baseline.log`: the document scripts, the list script and the suite with pytest-xdist 3.9.0
  and 3.8.0 at 322bc21.
* `notes.md`: what the reviewer checked itself, and the user's decision.
* The reviewer's reader of the records, brought to the user's decisions of 2026-12-16, with 483 cases
  (`notes/cases-322bc21.txt` says what each expects): `tools/records-reader/`. The tools of the part lens:
  `tools/part-script/for-322bc21/`.

Paths: `$SP` stands for the reviewer's scratch directory, `$SP_BELOW_TMP` for the same below another temporary
root, and `$SP(cut)` for such a path that a record cut.
