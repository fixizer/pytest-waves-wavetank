# The review of ea6c291 (2026-12-15)

ea6c291, "Take in the review of 2884f2d before the full check", is the implementer's commit for the block
`blocks/2884f2d-followup.txt`. Its parent is 2884f2d. The implementer's report is
`worker-reports/worker-report-ea6c291.md`.

## Result

* No error in `src/` or in what the tests do. Every item of the block is carried out, a few in part.
* `tests/mutation_part.py`: the block's 1.1 to 1.10 done, every finding of the last review fixed; five new
  defects outside the planned path (`reports/report-P.md`).
* `tests/mutation_records.py`: it agrees with the reviewer's reader on every real record and on the
  implementer's 88 cases; three corners in the reviewer's 310 cases (`reports/report-R.md`).
* The documents: one rule of the implementer contradicted a rule of the user, which the user decided; the
  rest is attribution and wording (`reports/report-D.md`).

## What is here

* `reports/`: the three reports.
* `records/`: the records of the trials of `reports/report-P.md` (69 files), made with
  `tools/part-script/for-ea6c291/`.
* `records-of-the-reviewer/a-byname-117.txt`: one real entry through the new command of a part.
* `baseline.sh`, `baseline.log`: the document scripts, the list script and the suite with pytest-xdist 3.9.0
  and 3.8.0 at ea6c291.
* `notes.md`: what the reviewer checked itself, and the user's decision.
* `block-audit/`: the audits of `blocks/ea6c291-followup.txt`.
* The reviewer's reader of the records, brought to the form of ea6c291's records and to the rules of the block
  of 2884f2d, with 310 cases: `tools/records-reader/`.
* `points/`: the review of the points of the block's 4.2 from three sides, the reviewer's recommendations on
  them (`recommendations.md`), which the user followed on 2026-12-15, and the toys of the risk review.
