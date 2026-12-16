# State

Where the reviewer's work stands, for whoever takes it up next. Dates are those of the machine (KST).
Updated on 2026-12-16 (evening).

## pytest-waves

* `stage-8-whole-group-selection` is at 322bc21, `main` at 903aef4. The latest release is 0.2.1.
* The full mutation check of stage 8 starts on 322bc21 (the user's decision of 2026-12-16).

## The round in progress

* 322bc21 is the implementer's commit for `blocks/e8d91e0-followup.txt`. Its review
  (`reviews/2026-12-16-322bc21/`) found no error in `src/` or in what the tests do and nothing that changes what a
  full check records or concludes; what it found (the documents, missing trials, corners of the two scripts and
  of the helper) goes into the commit after the check.
* `blocks/322bc21-full-check.txt` carries the user's go for the full check on 322bc21.
* The reviewer's reader of the records (`tools/records-reader/`) applies the user's decisions of 2026-12-16, with
  483 cases (`notes/cases-322bc21.txt`); the tools for the command of a part are in
  `tools/part-script/for-322bc21/`.

## Next

1. The full check on 322bc21: 326 entries in 29 parts with pytest-xdist 3.9.0, about 36 hours. While it runs, the
   reviewer runs nothing heavy on the machine, and writes the block of the commit after the check.
2. The records read with both readers. In that reading the reviewer also looks at every entry that one test alone
   killed: does that test belong to the rule of the entry? A test that failed by chance would hide a survivor.
3. The commit after the check (corrections, the records of the trials of the round of e8d91e0 and of the check)
   and its review; then main on the user's go (the rule for a later commit, plan line 198), and 0.3.0, whose upload
   only the user approves.
