# What the reviewer checked itself

Dates are those of the machine (KST); times marked Z are UTC.

## The commit and CI

* 2884f2d: author and committer fixizer, no trailer, parent 696098a. On the remote, `main` is 903aef4.
* The implementer's trials ran on a local commit 8dcacd4, amended to 2884f2d: the two differ in
  `tests/mutation_records.py` only (5 lines), as reported.
* CI run 49290324963: ten jobs, 592 passed in each. Versions: lowest pytest 9.0.0 with pytest-xdist 3.8.0;
  lowest pytest-xdist: pytest 9.2.0 with 3.8.0; latest: pytest 9.2.0 with 3.9.0; development:
  3.9.1.dev1+g746b79934; execnet 2.1.2 and pluggy 1.7.0 everywhere. The new step ran in the latest job on
  Python 3.15 on Linux and printed "326 entries", "every entry applies exactly once", "the names are
  distinct".
* PyPI on 2026-12-14: pytest 9.2.0 and pytest-xdist 3.9.0 are still the latest, as in the reviewer's
  environment.

## `tests/mutation_list.py`

Read in full and tried in a scratch clone. No defect found.

* Against 696098a, e2d9689, 20eec5a, c5803b1 and 903aef4 it gives the same files, trees and entries (new,
  gone, changed) as the reviewer's own comparison.
* An entry whose text is gone and one whose text stands twice: both named, exit code 1.
* A renamed entry: named as renamed, exit code 0. An untracked file in `src/`: "only in the working tree",
  exit code 1. Files in `*.egg-info` and `__pycache__`: left out. A comment added: the same tree.
* A docstring changed inside the text of entry 39: the same trees, the entry applies 0 times, exit code 1
  for the entry and not for the trees.
* A commit that is no ancestor: named as such. A name that is no commit: exit code 2. The first commit of
  the history, which has no list: exit code 2.

## The plan's commands for the five tests against a copy

Run as written, in a clean clone, for one entry: the copy holds the change of the entry, the tests import
the package from the copy, the five tests run, and the clone stays clean.

## Findings of the lenses that the reviewer reproduced

* A script named `run_테스트실행기.sh` running on the machine: `tests/mutation_part.py RECORD --state x`
  ends with a UnicodeDecodeError and exit code 1, and the record holds only the command line. After the
  process ended, the same command wrote the state.
* `tail -f tests/mutation_check.py` running: the state lists it under "processes of a check, of its runs
  or of tests/mutation_part.py".
* In a record of a part, the state after reads "variables of the list that are set in the environment of
  this command", the wording that the block asked for a state alone.
* `tests/mutation_records.py` on the cases of `tools/records-reader/cases.py`: a line STALE and a later
  line "killed" give exit code 0; a line that the rule of the five tests sends back in a marked run, with
  a later line under a short control, gives exit code 0; two refused starts within one second in one
  record give "a record is given twice" and exit code 2; a `command:` line with an open quote and an
  output line that begins like "cut off by signal" give a traceback and exit code 1.
* pip 26.3, which a new environment of this Python gets, makes no check for a newer pip in a plain
  `pip list` (`pip/_internal/commands/list.py`, `pip_version_check`), and a new environment printed no
  notice: a state cannot differ from another by such a notice.

## One real entry through the new command of a part

Entry 119 by name, with pytest-xdist 3.9.0, at 2884f2d (`records-of-the-reviewer/a-byname-119.txt`,
2026-12-14T22:10:41Z to 22:22:46Z): the control reported 592 tests passed in 363 s, the entry was killed by
4 tests (the test of the channel and the three stop cases) in 362 s, no run was marked (load at most 1.82),
the exit code was 0 and the state after showed the same commit and a clean tree. The script had no child
in state Z at any of 687 looks, one a second, and nothing was left afterwards: no directory of a check,
no process. The record has 14 KB for two runs. `tests/mutation_records.py` and the reviewer's reader
read it alike: a run by name, the line counts, nothing to be dealt with, exit code 1 (one entry of 326).

## A correction to the reviewer's own block

Item 2.3 of `blocks/696098a-followup.txt` gave the endings that an audit got for a project of one module
in each of two waves, "of 28 runs with 3.8.0, 23 ended with the internal error, 3 had no end within 40 s,
and 2 passed", without saying how they were run. The times of that audit's logs show it: none of the 28
was made alone. The first, which had no end, ran in a batch of six small runs (five others ended within
2.5 s of its start); three ran beside one run with pytest-xdist 3.9.0 each (each pair ended within
0.04 s); and 24 ran in five batches of six runs at once (20 internal errors, 2 without an end, 2 passes).
The implementer ran one at a time and got the internal error in 90 of 90 runs, and the other endings only
with one worker held back at its start. The two sets do not contradict each other: which worker is ready
first decides, and runs side by side change that. The documents of 2884f2d give both sets with whose they
are; the audit's needs the words that its runs were made two or six at a time.

(The first version of this note said that 4 of the runs were made one at a time. The audit of the next
block corrected that from the same logs.)
