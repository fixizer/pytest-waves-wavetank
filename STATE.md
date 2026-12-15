# State

Where the reviewer's work stands, for whoever takes it up next. Dates are those of the machine (KST).
Updated on 2026-12-15.

## pytest-waves

* `stage-8-whole-group-selection` is at 2884f2d, `main` at 903aef4. The latest release is 0.2.1.
* The full mutation check of stage 8 has not started.

## The round in progress

* 2884f2d is the implementer's commit for `blocks/696098a-followup.txt` (the corrections of the command
  of a part, two new scripts beside the check, the procedure of the full check in the plan's section 6).
* Its review (`reviews/2026-12-15-2884f2d/`) found no error in `src/` or in what the tests do, and every
  item of the block carried out. It found defects in `tests/mutation_part.py` and
  `tests/mutation_records.py` outside the planned normal path, and wording in the documents. Both scripts
  are fixed in the clone of a full check for as long as it runs, and the second decides its result: the
  reviewer recommends one more commit before the check, and has put five choices of rule to the user.
* The reviewer's own reader of the records exists now (`tools/records-reader/`), with 230 cases and a
  comparison with the project's script; the tools for the command of a part are in
  `tools/part-script/for-2884f2d/`.

## Next

1. `blocks/2884f2d-followup.txt` asks for one more commit before the full check: the corrections of the
   two scripts and of the documents, and a mark for the lines of the check in a record (its 1.10). Its
   section 4 holds the user's decisions of 2026-12-15 (4.1 to 4.6); its 4.7 lists what the review settles
   beyond them, which the user is asked to confirm.
2. The implementer's commit; its review with the two sets of tools: `tools/records-reader/` has to learn
   the new format of the record first (the mark of 1.10, the wording of 1.6, the lines of 1.4, 1.7 and
   1.8), and its cases have to be written in that format; then the cases and the random combinations run
   again, and the trials of `tools/part-script/for-2884f2d/`.
3. The full check, on the user's go: 326 entries in 29 parts with pytest-xdist 3.9.0, about 36 hours.
   While it runs, the reviewer runs nothing heavy on the machine.
4. The records read with both readers. In that reading the reviewer also looks at every entry that one
   test alone killed: does that test belong to the rule of the entry? A test that failed by chance
   would hide a survivor.
5. Then main on the user's go, and 0.3.0, whose upload only the user approves.
