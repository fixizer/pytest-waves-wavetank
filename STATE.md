# State

Where the reviewer's work stands, for whoever takes it up next. Dates are those of the machine (KST).
Updated on 2026-12-16.

## pytest-waves

* `stage-8-whole-group-selection` is at e8d91e0, `main` at 903aef4. The latest release is 0.2.1.
* The full mutation check of stage 8 has not started.

## The round in progress

* e8d91e0 is the implementer's commit for `blocks/ea6c291-followup.txt`. Its review
  (`reviews/2026-12-16-e8d91e0/`) found no error in `src/` or in what the tests do, every item of the block
  carried out, and no defect on the path that a full check takes; the scripts of the check have defects that
  need a fault brought about, a command that leaves a process behind, a record changed by hand or a directory
  chosen for a trial, and the documents two wrong facts in the record of the last round.
* `blocks/e8d91e0-followup.txt` asks for one more commit before the full check. Its section 4 holds the user's
  decisions of 2026-12-16 (4.1 to 4.8: the implementer's two questions, a list without an entry refused, the
  check of a clean tree kept with its rule worded after it, and four points that the audits of the block found);
  its 4.9 lists the plain corrections. The record stays form 4. The reader's expectations are still those of the
  rules before these decisions; it is brought to them at the review of the next commit.
* The reviewer's reader of the records (`tools/records-reader/`) reads the form 4 and applies the rules of the
  block of ea6c291, with 416 cases (`notes/cases-e8d91e0.txt`); the tools for the command of a part are in
  `tools/part-script/for-e8d91e0/`.

## Next

1. The implementer's commit; its review with the reader's cases and random combinations and with the part-script
   tools (the cases of the block's sections 1 and 2 first).
2. The full check, on the user's go: 326 entries in 29 parts with pytest-xdist 3.9.0, about 36 hours. While it
   runs, the reviewer runs nothing heavy on the machine.
3. The records read with both readers. In that reading the reviewer also looks at every entry that one test alone
   killed: does that test belong to the rule of the entry? A test that failed by chance would hide a survivor.
4. Then main on the user's go, and 0.3.0, whose upload only the user approves.
