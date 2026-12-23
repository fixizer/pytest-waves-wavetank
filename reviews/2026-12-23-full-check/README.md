# The full mutation check of 322bc21 and what the review of it found (2026-12-23)

## The check

It passed. 326 entries, all "killed", in 29 parts with pytest-xdist 3.9.0, and the two entries of the versions once
more with 3.8.0; from 2026-12-21T04:12:37Z to 2026-12-22T21:14:51Z, 41 h 02 min, 358 runs of the 592 tests.
`tests/mutation_records.py`, the reviewer's reader (`tools/records-reader/`) and a third parse (`tools/rawparse.py`)
agree. No run was marked, cut off or made again. `records/` holds the 30 records and the last output of the script,
as they were written; they hold nothing private.

The recorded failing tests of the 195 entries with at most six ran again alone (`replay.txt`): the 40 entries that
one test alone killed five times, the others twice. Every one failed again but one test of entry 176, which notices
the change only sometimes, beside three that always do; without a change all passed five times.

## The gaps

A look at the 40 single kills (`judgements.json`) showed that entry 144 dies through a crash and not for its rule. The
review then looked for changes that break a documented rule without a crash, and ran them on the whole suite
(`variants.txt`, `candidates.txt`): 55 survive. `gaps.md` has each with its rule, `gaps.json` the exact text, and
`gap-tests/` a test that passes on the unchanged code and fails with the change.

## The bugs

Writing those tests showed four bugs of the unchanged code: `bugs.md`, with tests in `bug-tests/` that fail on
322bc21. One of them (B1) hides a failing test behind exit code 0 in 0.2.0 and 0.2.1 as well.

## The user's decisions (2026-12-23)

All four bugs are fixed for 0.3.0, without a 0.2.2 before it; all 55 gaps get tests; the next full check runs the
suite with `-n 4` and looks at each kill a second time; the records of this check stay here and out of the project's
repository. `blocks/322bc21-after-check.txt`, section 7, has them with the rejected alternatives.

## What else is here

* `notes.md`: what the reviewer ran and measured itself.
* `block-audit/`: the audits of `blocks/322bc21-after-check.txt`.
* `tools/`: the scripts of this review; they name the reviewer's directories (`$SP`).
