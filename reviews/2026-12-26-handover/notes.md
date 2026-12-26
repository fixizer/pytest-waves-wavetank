# What the reviewer ran on bb9cd80 (2026-12-26)

Times are those of the machine (KST). The commits are local ones of the implementer (504b70f, 9bf4a23, aa11c70, 86f3cea,
bb9cd80), read from the implementer's checkout; the runs were made in a clone of the reviewer. Unless something else is said:
Python 3.15.2, pytest 9.2.0, pytest-xdist 3.9.0, on the PC.

## The commits

Author and committer fixizer, no trailer, one line of commits on 322bc21, not pushed. 1,775 tests, 928 entries in the list of
the mutation check (against 86f3cea 392 new, 120 changed, 22 gone, 1 with another name).

## The suite

| Where | With | Result |
| --- | --- | --- |
| PC, beside other work | `-n 8` | 1,775 passed, 152 s |
| PC | Python 3.11.15, pytest 9.0.0, pytest-xdist 3.8.0 | 1,775 passed |
| PC | Python 3.12.16, 3.13.5 and 3.14.11 | 1,775 passed each |
| PC | pytest-xdist 3.8.0 | 1,775 passed |
| PC | pytest-xdist 3.9.1.dev10+ga0764f3e6 (its development version of the day) | 1,775 passed |
| PC | pytest 10.0.0.dev313+gb252dc21d (its development version of the day) | 7 failed, 1,768 passed |
| PC, as CI runs it: one process, bytecode on | the lowest versions; pytest-xdist 3.8.0; its development version | **1 failed** (H1); all passed; all passed |
| three boards (Orange Pi 5 Plus, 8 cores), quiet | `-n 4` on all cores | 1,775 passed each, 573.6, 573.2 and 569.7 s |

All but the runs "as CI runs it" had `PYTHONDONTWRITEBYTECODE=1`, as those of the implementer. `runs/` has the lines.

The seven failures with pytest 10 are three tests that compare an output of pytest that changes there (`test_reruns.py`: two
tests on subtests in a teardown and of unittest; `test_parallel.py`: `test_test_that_has_a_next_item_but_no_verdict_is_an_
error`). Nothing of pytest-waves fails. For a later round.

The changes of pytest-xdist since 3.9.0 do not touch what pytest-waves uses. PyPI has no newer release of pytest,
pytest-xdist, pluggy or execnet than these.

## The three document scripts and the list

`check_docs.py`, `verify_interface.py`, `verify_order_hook.py`: pass. `tests/mutation_list.py`: exit code 0.

## What earlier reviews found, again

* The 55 changes of the review of 2026-12-23 that no test noticed: 52 are noticed now, 3 have no effect in the new code.
* Random projects with the reviewer's generators: `whole.py` and `whole2.py` 300 projects each, `series.py` 240 runs: none
  otherwise than the model.
* Real plugins in small projects, two sets (38 projects with 306 runs in the second): as they should, but for the disagreement
  of the doctest plugins that README line 60 states.

## The table of the 289 projects

Made again with the implementer's scripts on D3 and 322bc21, then on the three other rules (2,149 runs each): the numbers in
`points.md` are the reviewer's, and those of the hand-over are the same.

`scripts/silent.py` (new) runs each of these projects without one of its tests, once told to pytest (`--deselect`) and once
not (`silentdrop.py`, as pytest-shard does): 644 runs.

| | passes without a test of the group |
| --- | --- |
| D3 | 1 |
| 322bc21 | 41 |
| 86f3cea | 35 |
| the simplest rule | 189 |
| what stands elsewhere never says it; always says it | 1; 1 |

No run differs between the two ways, on any version.

## The points of the hand-over

`handover/points.py` with all letters, on 0.2.1, 322bc21, 86f3cea and D3: as the hand-over has it.

`point-7/`: the repair of points 7, 8 and 9 as it was tried (`repair.patch`, against bb9cd80), and 111 cases in 52 small projects
(`cases.py`; `expected.txt` has what each gives before and after). It is the seventh form; each audit of the block, and
`random/hooks.py` for the sixth, found what the form before it got wrong:

1. The two changes as the hand-over describes them: a worker still runs the body of a test whose wave is not known, also in a
   blocked wave (`blocked`), hooks that act before the worker sends its list end in a KeyError (`first-*`), a node id that a
   fixture changes for good is lost (`stays`), and `report.waves` set in the plain hook comes too late for some conftest files and
   too early for others (`anew`, `turned`).
2. With pytest-xdist 3.8.0 a run whose worker meets an unknown test only when it starts did not end or ended with an internal
   error (`start`, `start-waves`, `start-inner`), a move inside a group was an error (`moved-in-group`), a failure counted for a
   test of a later wave when a fixture gave the failing test its node id (`other-id`), and with -n the rerun of a second test with
   the same node id took back the failure of the first (`copies-protocol`).
3. A test without a note that got another node id while it ran was lost (`same-id-shown`), a copy of an item counted as the item
   (`copy`), and eight rules of the text had no case that showed them.
   In one process a failed report of something that is no test counted for the test that ran (`outside`; so in form 2).
4. A hook of the run loop that comes after that of pytest-waves could still add, move or rename a test without a word (`loop-*`,
   `own-loop`); a test that took the node id of a test of another group was no error when that one was gone (`take-gone`); an object
   that a hook had put in the place of a test was unknown when the setup of another test had renamed it (`session-shown-anew`); and
   a report that a plugin makes in the controller before the lists of the workers are there ended the run with an internal error, as
   on bb9cd80 (`early-report`).
5. It compared the tests once more when the first one started, that one by the node id it was classified under, since a wrapper
   around could have changed it already. So a hook of the run loop that gave only the first test another node id was not seen
   (`loop-rename-first`); and what a conftest below the root reported after a test that had another node id by then counted for
   nothing in one process (`below-report`).
6. Its hooks around each test and each report are registered when the collection is over, and so stand outside of those of all
   plugins and conftest files. But its second comparison, at the start of the first test, went by the node ids of that moment. So a
   run loop of a plugin's own that gives each test another node id right before it starts it ended the run with an error, though
   the notes of the first comparison were enough to run it rightly (`own-loop-names`, `loop-rename`). A real plugin does so:
   pytest-loop 1.0.13 with `--seconds`, the only release from October 2024 to December 2026, with pytest 9.0.0 (with 9.2.0 it ends
   with an error of its own; its releases since 2026-12-14 rename nothing).
7. The present form. From the second comparison on, a test that has a note is known by it. pytest-loop 1.0.13 with a first wave that
   fails: bb9cd80 "4 failed, 8 passed" (nothing blocked), form 6 the error, this one "4 failed, 8 skipped". With -n it ends with an
   internal error of pytest-xdist, with `--no-waves` as well.

With it, on Python 3.15.2, pytest 9.2.0 and pytest-xdist 3.9.0:

* The suite of bb9cd80: 1,763 passed and 12 failed, all expected: two tests of `tests/test_state.py` call `Failures.add` with two
  arguments, and ten cases of four tests of `tests/test_whole.py` have two tests with one node id in two groups. On the lowest
  versions (Python 3.11.15, pytest 9.0.0, pytest-xdist 3.8.0): the same 12 fail.
* The projects with real plugins, 61 with 585 runs and 38 with 306 runs: the same as with bb9cd80 (above), so nothing
  but the disagreement of the doctest plugins that README line 60 states; pytest-cases does not load with this pytest, without
  pytest-waves either.
* Random projects of the reviewer: 150 of `whole.py`, 150 of `whole2.py` and 120 of `series.py`, none otherwise than the model.
* `random/hooks.py` (new): random projects in which a hook adds, moves, copies, replaces, renames or removes tests after
  pytest-waves has put them in order and before the first test, and in which a hook may rename every test while it runs, against a
  model of the rules: 600 runs, and 400 on the lowest versions, none otherwise than
  the model (of 48 runs of bb9cd80, to see that the model tells: 38).
* The cases with other versions: with pytest-xdist 3.8.0, with its development version, with the development version of
  pytest, and on the lowest versions with three values of PYTHONHASHSEED they give the same. The three last ran without the cases
  that need pytest-rerunfailures or anyio; pytest 10 words a failed subtest in another way.
* `breaches/`: 67 changes that each break one rule of it. The cases notice every one of them (`breaches/results.txt`). That is what
  makes a case necessary; three conditions that no case could show went out of the repair.
* The scenarios of an earlier auditor of section 1 (229 runs), with form 6 and with this one: they differ only where they should. The
  last auditor attacked this form with about 160 runs (`audits/part-2/fifth-section-1.md`) and found none that it gets wrong.

A test whose node id a *fixture* changes fails in pytest 9.0.0 itself or not, by the seed of Python's hashes, since pytest finds a
test there by the hash of its node id. So the projects change node ids in hooks.

The check of the order (a hook that changes the tests after pytest-waves has put them in order): before it, one process runs `main`
before `setup`, and `-n 2` leaves a test out (project `swap`), runs one module on two workers (`moved-last-groups`) or leaves out
what a hook put in twice (`repeated-run`), all without a word.

## The tests that H6 and H7 change

`h7/tests.patch`, against bb9cd80. The five tests of H6 were run against 322bc21 and 86f3cea as well: the runs that they expect to
be the error pass there, but for that of 6534, which is refused on all three. With the patch `tests/test_whole.py`,
`test_files.py` and `test_node_ids.py` pass on the lowest and on the latest versions (1,317 tests). The old forms of the changed
tests notice 160 of the 928 entries of the list (every entry ran against them, one process each); each of the 160 ran against
the new forms, 145 of them with the whole of the three files, and all but 365 are still noticed (one by a run that does not
end, as before).

## Readers

Eight readers took a part each, without seeing each other's work: `readers/`. Each serious finding was reproduced by the
reviewer before it went into `findings.md`.

## The time of CI (H11)

As CI runs the suite (`python -m pytest`, one process, bytecode on), in new clones on the PC, on two cores each: 322bc21 592
passed in 148 s; bb9cd80 1,775 passed in 519 s. The times of the jobs of CI are those of its API: at 322bc21 (run 49720336419)
the step "Run the tests" took 131 to 218 s on Linux and 226, 320 and 333 s on Windows, in the seven runs before it 170 to
314 s on Windows. `timeout-minutes` is 20.

## The mutation check on several machines

The machines: the PC (Ryzen 9 5950X, WSL2) and three Orange Pi 5 Plus (8 cores, 16 GB; two of them run from an SD card),
`/tmp` in memory on all of them. Decided by the user on 2026-12-26: one part at a time on each, the boards with `-n 4`, the PC
with `-n 8`.

**A run of the whole suite of bb9cd80 as the check makes it** (niceness -10, no bytecode written), 1,775 passed in each:

| Machine | With | In a new environment | After one run that wrote bytecode |
| --- | --- | --- | --- |
| a board | `-n 4` on all eight cores | 573.6, 573.2 and 569.7 s | 494.0, 495.8 and 496.5 s |
| the PC, quiet | `-n 8` on 16 of its 32 processors | 106.6, 106.5 and 105.2 s | 94.0 and 93.4 s |

At 1de9813, whose tests write no bytecode in the runs that they start, it is the same: on two boards 572.7 and 571.1 s in a new
environment, 496.5 and 495.4 s for the run that writes bytecode, 492.0 to 495.9 s in the two runs after it.

What makes the difference: pytest rewrites the tests and the modules of pytest-xdist when it loads them, and keeps what it made
as bytecode only where Python may write bytecode. The check forbids it, so in a new clone and environment every run does it
anew, each of its processes and each run inside a test. The load was at most 13.2 on the PC and 7.0 on a board.

**A rehearsal**: the command of a part (`tests/mutation_part.py`, `--nice -10 --cores 0-7`) with a part of 6 entries on each board
at the same time, 09:10 to 10:18 (`boards/`). Three controls with 1,775 tests passed; 18 entries, all killed, no line marked; 573
to 593 s an entry, the second look included (2 to 60 failing tests); load at most 7.24, never less than 14.5 GB of memory and
7.8 GB of `/tmp` free. `tests/mutation_records.py` read the three records together, also while the parts ran.

**What a second look costs on average**: in the check of 322bc21 an entry had 14.9 failing tests in the mean, 2.5 % of its suite
(median 4, at most 261). From the mean time of a test that would be about 50 s on a board; the rehearsal shows less: its 18 entries
took 2 s more than the controls in the mean (2 to 8 failing tests), and the one with 60 failing tests 15 s more.

**The reader with the records of several machines** (`machines/records-by-machine.patch`): the reader of bb9cd80 takes what a
later state no longer shows for cleaned, whatever machine that state is of. With the records of a trial, a directory that a
check had left on one board was "none" with bb9cd80 as soon as a part had started on the PC, and is named with the patch until
that board itself starts a part without it.

* `workers-option/prototype.patch`: a trial of the option for the number of workers.
* `machines/`: a prototype of the script for several machines, and what was tried with it.
