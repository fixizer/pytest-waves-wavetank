# State

Where the reviewer's work stands, for whoever takes it up next. Dates are those of the machine (KST).
Updated on 2026-12-23.

## pytest-waves

* `stage-8-whole-group-selection` is at 322bc21, `main` at 903aef4. The latest release is 0.2.1.
* The full mutation check of 322bc21 passed on 2026-12-23 (326 killed). Its verdicts end with the next change of
  `src/`, which is due (below).

## The round in progress

* `reviews/2026-12-23-full-check/`: the check read; 55 gaps of the tests; four bugs of the unchanged code.
* `blocks/322bc21-after-check.txt` asks the implementer for one round: the bugs, tests and entries for all gaps, a
  mutation check that runs the suite with `-n 4` and looks at each kill a second time, the points of the review of
  322bc21, and the documents. Its section 7 has the user's decisions of 2026-12-23. No 0.2.2: the fixes come with 0.3.0.

## Next

1. The implementer's round; its review in full depth: the bugs (more inputs than the block names), each new test
   against its change, the new ways of the mutation check, the documents, the record of the trials against its logs.
2. The full check on the commit after it, on the user's go; its records are committed (`docs/design/mutation-records/`).
   Reading it: both readers, and every entry that one test alone killed.
3. Then main on the user's go, and 0.3.0, whose upload only the user approves.
4. After 0.3.0: subwaves (0.4.0), decided by the user on 2026-12-22; the instruction is on the machine of the project.
