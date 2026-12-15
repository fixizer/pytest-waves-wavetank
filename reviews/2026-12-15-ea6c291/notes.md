# What the reviewer checked itself (review of ea6c291)

Dates are those of the machine (KST); times marked Z are UTC.

## The commit and CI

* ea6c291: author and committer fixizer, no trailer, parent 2884f2d. On the remote, `main` is 903aef4.
* CI run 49504161198: ten jobs, 592 passed in each. Versions: lowest pytest 9.0.0 with pytest-xdist 3.8.0;
  lowest pytest-xdist: pytest 9.2.0 with 3.8.0; latest: pytest 9.2.0 with 3.9.0; development:
  3.9.1.dev2+g3b61b5b2c. The list step ran in the latest job on Python 3.15 on Linux: "326 entries", exit code 0.
* pytest-xdist's master moved from 746b799 to 3b61b5b since the last review: one commit, documentation only
  ("docs: clarify worker stdout and stderr behavior"), no change below `src/`.
* PyPI: pytest 9.2.0 and pytest-xdist 3.9.0 are still the latest.
* The relay message of the block carried the user's confirmation of its 4.7 points (the user said so on
  2026-12-15): the implementer is right to record them as the user's decisions.

## The baseline (`baseline.log`)

The three document scripts pass (1350 references, 3 quotations). `tests/mutation_list.py`: exit code 0 on the
commit; against 2884f2d, the same syntax trees (`scheduler.py` differs in a docstring). `python -m pytest`: 592
passed, none skipped, with pytest-xdist 3.9.0 (365.94 s) and with 3.8.0 (365.12 s).

## One real entry through the new command of a part

Entry 117 by name, with pytest-xdist 3.9.0, at ea6c291 (`records-of-the-reviewer/a-byname-117.txt`,
2026-12-15T09:35:04Z to 09:47:03Z): the record is of "form 3"; the control reported 592 tests passed in 360 s;
the entry was killed by 4 tests (the test of the channel and the three stop cases) in 358 s; no run was marked
(load at most 2.27); exit code 0; the state after showed the same commit and a clean tree. The seven lines of
the check carry the mark `| `. The script had no child in state Z at any of 681 looks, one a second, and nothing
was left afterwards. `tests/mutation_records.py` of the same commit reads it as a run by name whose line counts,
with nothing to be dealt with, and exit code 1 (one entry of 326).

## The decision of the user on a part cut off before its control

The documents review found that ea6c291 names a part whose control is missing "find the cause and run the part
again", and names its entries without a line only when the control is `ok` (plan lines 223 and 224), against plan
line 199, the user's rule of 2026-12-12 (a part that is cut off keeps its lines, and its entries without a line run
by name) and line 201 (rejected: running a cut part again whole). The user decided on 2026-12-15 that the script
follows line 199 for a part cut off before the line of its control, and that "find the cause and run the part
again" stays for a control that failed or is `ok` with a test less (`blocks/ea6c291-followup.txt`, 4.1).
