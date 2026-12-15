# The review of 2884f2d (2026-12-15)

2884f2d, "Take in the review of 696098a before the full check", is the implementer's commit for the block
`blocks/696098a-followup.txt`. Its parent is 696098a. The implementer's report is
`worker-reports/worker-report-2884f2d.md`.

## Result

* No error in `src/` or in what the tests do. Every item of the block is carried out.
* `tests/mutation_list.py` (new): no defect found.
* `tests/mutation_part.py` and `tests/mutation_records.py`: defects outside the planned normal path, with
  reproductions (`reports/report-P.md`, `reports/report-R.md`). Both scripts are fixed in the clone of a
  full check for its 36 hours, and the second decides its result, so the reviewer recommends one more
  commit before the check.
* The documents: wording of who decided what, one sentence of `CLAUDE.md`, cross-references inside the
  plan's section 6 (`reports/report-D.md`).

## What is here

* `reports/report-D.md`: the documents against the block, item by item.
* `reports/report-P.md`: `tests/mutation_part.py`: the block's items, the trials of its item 1.8 done
  again, and what was tried beyond them. The tools are in `tools/part-script/for-2884f2d/`, the records
  of the trials in `records/` (113 files; a space in a file name is written `_`).
* `reports/report-R.md`: `tests/mutation_records.py` against a reader of the reviewer's own
  (`tools/records-reader/`): the implementer's real records, 230 generated cases and 1500 random
  combinations.
* `baseline.sh`, `baseline.log`: the document scripts, the list script and the suite with pytest-xdist
  3.9.0 and 3.8.0 at 2884f2d (592 passed, none skipped, 367.65 s and 367.64 s).
* `notes.md`: what the reviewer checked itself, and the corrections to its own block.
* `block-audit/`: the audits of `blocks/2884f2d-followup.txt`, the block for the next commit:
  `audit-1.md` and `audit-2.md` by one auditor, `audit-3.md` and `audit-4.md` by another, who took
  over when the first could not go on. The last changes of the block take over the wording that
  `audit-4.md` proposes.
