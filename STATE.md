# State

Where the reviewer's work stands, for whoever takes it up next. Dates are those of the machine (KST).
Updated on 2026-12-27.

## pytest-waves

* `stage-8-whole-group-selection` is at 88418b5 (pushed on 2026-12-27; CI 52034187247, 10 of 10 jobs), `main` at 903aef4. The latest
  release is 0.2.1.
* The full mutation check of 322bc21 passed on 2026-12-23 (326 killed). Its verdicts hold for that commit alone: `src/` has changed
  since.
* Since 2026-12-24 the work runs in WSL2 on a PC with 32 processors (before: a board with 8).

## The round in progress

* `reviews/2026-12-23-full-check/`: the check read; 55 gaps of the tests; four bugs of the unchanged code.
* `blocks/322bc21-after-check.txt` asks the implementer for one round: the bugs, tests and entries for all gaps, a
  mutation check that runs the suite with `-n 4` and looks at each kill a second time, the points of the review of
  322bc21, and the documents. Its section 7 has the user's decisions of 2026-12-23. No 0.2.2: the fixes come with 0.3.0.
* The implementer handed over five local commits on 2026-12-26 (504b70f, 9bf4a23, aa11c70, 86f3cea, bb9cd80; 1,775 tests, 928
  entries), as `blocks/322bc21-after-check-handover.txt` asks: `worker-reports/worker-report-handover-bb9cd80.md`.
  `blocks/322bc21-after-check-handover-sybil.txt` was never handed on; the implementer knew of the fault from the notes of the
  project and put it right in bb9cd80.
* `reviews/2026-12-26-handover/`: the review of the five commits (eleven findings), what was recommended for each point, and
  what the user decided the same day.
* The rest of the round is asked for in two parts. `blocks/bb9cd80-after-handover.txt`: a small commit and the push of the stage
  branch, so that CI runs on Windows early (done); then the decisions, the findings and the limits (done: 33203a9 and eee6aec, with
  a50797e and 88418b5 for two more points that the user decided in the evening of 2026-12-26 and for what the implementer's own
  review found).
  `blocks/bb9cd80-after-handover-2.txt` follows it: the code of points 7 to 9 (`reviews/2026-12-26-handover/point-7/`), what the
  full check on four machines needs (`reviews/2026-12-26-handover/machines/`; `reviews/2026-12-25-use-of-the-pc/` has how that was
  decided), and the hand-over to the review. The user decided what was open in it the same day (`points.md` there, at its end).
  The implementer is at it; its commit for points 7 to 9 is 3c9e676, not pushed yet (2645f3e before).
* The review reads the implementer's commits as they come, so that less is left for the hand-over. `reviews/2026-12-27-34b8bf6/` has the
  review of the first part (33203a9 and the form that eee6aec had in the evening of 2026-12-26), and `blocks/34b8bf6-early-review.txt`
  what comes of it: one internal error, thirteen rules without a test, some tests, entries and sentences.
  `reviews/2026-12-27-2645f3e/` has that of the commit for points 7 to 9, so far with its first finding (section 7 of that block); the
  rest comes as `blocks/2645f3e-early-review.txt`. The implementer looks for both files on its own. Not read yet: the scripts for the
  four machines. Only read, without trials: what eee6aec and 88418b5 brought after the form that was read.

## Next

1. The implementer's short hand-over after the second part; the review of what is new: each finding against its repair, the
   code of points 7 to 9 with more inputs than the block names, each new test and entry against its rule, CI on Windows, the
   script for the four machines. Then the trials, the documents and the report of the round.
2. The full check on the commit after it, on the user's go; its records are committed (`docs/design/mutation-records/`).
   Reading it: both readers, and every entry that one test alone killed.
3. Then main on the user's go, and 0.3.0, whose upload only the user approves.
4. After 0.3.0: subwaves (0.4.0), decided by the user on 2026-12-22; the instruction is on the machine of the project.
