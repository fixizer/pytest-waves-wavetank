# State

Where the reviewer's work stands, for whoever takes it up next. Dates are those of the machine (KST).
Updated on 2026-12-26.

## pytest-waves

* `stage-8-whole-group-selection` is at 322bc21, `main` at 903aef4. The latest release is 0.2.1.
* The full mutation check of 322bc21 passed on 2026-12-23 (326 killed). Its verdicts end with the next change of
  `src/`, which is due (below).
* Since 2026-12-24 the work runs in WSL2 on a PC with 32 processors (before: a board with 8).

## The round in progress

* `reviews/2026-12-23-full-check/`: the check read; 55 gaps of the tests; four bugs of the unchanged code.
* `blocks/322bc21-after-check.txt` asks the implementer for one round: the bugs, tests and entries for all gaps, a
  mutation check that runs the suite with `-n 4` and looks at each kill a second time, the points of the review of
  322bc21, and the documents. Its section 7 has the user's decisions of 2026-12-23. No 0.2.2: the fixes come with 0.3.0.
* The implementer has four local commits (504b70f, 9bf4a23, aa11c70, 86f3cea) and is finishing a fifth. None is pushed.
* `blocks/322bc21-after-check-handover.txt` (2026-12-25) puts the review and the user's decisions before the long runs: the
  implementer hands over the fifth commit with the points to decide.
* `blocks/322bc21-after-check-handover-sybil.txt` (2026-12-26) adds to it: a fault that the reviewer found in the state that
  becomes the fifth commit (runs with sybil end with an internal error), to be put right before that commit.
* `reviews/2026-12-25-use-of-the-pc/`: how the mutation check can take less time. On the PC, one part with 8 workers in
  place of 4 takes two fifths of the time; several parts side by side need far more changes and weaken the second look.
  The user proposed three boards and the PC, one part on each machine (2026-12-25); the boards are set up and measured.
  GitHub's servers are on hold. Decided on 2026-12-26: one part at a time on each machine, the boards with `-n 4`, the PC
  with `-n 8` through an option of the script; for the block after the hand-over.

## Next

1. The hand-over; the review of the five commits in full depth: the bugs (more inputs than the block names), each new test
   against its change, the new ways of the mutation check, the documents, the record of the trials against its logs. Then a
   recommendation for each point, and the user's decisions. Then the long runs of the round on its last commit, its
   documents, the push and the report.
2. The full check on the commit after it, on the user's go; its records are committed (`docs/design/mutation-records/`).
   Reading it: both readers, and every entry that one test alone killed.
3. Then main on the user's go, and 0.3.0, whose upload only the user approves.
4. After 0.3.0: subwaves (0.4.0), decided by the user on 2026-12-22; the instruction is on the machine of the project.
