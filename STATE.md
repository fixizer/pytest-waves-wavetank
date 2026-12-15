# State

Where the reviewer's work stands, for whoever takes it up next. Dates are those of the machine (KST).
Updated on 2026-12-15 (evening).

## pytest-waves

* `stage-8-whole-group-selection` is at ea6c291, `main` at 903aef4. The latest release is 0.2.1.
* The full mutation check of stage 8 has not started.

## The round in progress

* ea6c291 is the implementer's commit for `blocks/2884f2d-followup.txt`. Its review
  (`reviews/2026-12-15-ea6c291/`) found no error in `src/` or in what the tests do; every item of the block is
  carried out, a few in part. The two scripts of the check have defects outside the planned path; one rule of
  the implementer contradicted a rule of the user, which the user decided on 2026-12-15.
* `blocks/ea6c291-followup.txt` asks for one more commit before the full check. Its 4.1 and 4.2 are the user's
  decisions of 2026-12-15 (4.2 after a review of each point from three sides: `reviews/2026-12-15-ea6c291/points/`);
  its 4.3 lists the plain corrections. The record becomes form 4.
* The reviewer's reader of the records (`tools/records-reader/`) reads the records of ea6c291 ("form 3") and
  applies the rules of the block of 2884f2d, with 310 cases; the tools for the command of a part are in
  `tools/part-script/for-ea6c291/`.

## Next

1. The implementer's commit; its review with the reader's cases and random combinations and with the part-script
   tools (the cases of the block's sections 1 and 2 first).
2. The full check, on the user's go: 326 entries in 29 parts with pytest-xdist 3.9.0, about 36 hours. While it
   runs, the reviewer runs nothing heavy on the machine.
3. The records read with both readers. In that reading the reviewer also looks at every entry that one test alone
   killed: does that test belong to the rule of the entry? A test that failed by chance would hide a survivor.
4. Then main on the user's go, and 0.3.0, whose upload only the user approves.
