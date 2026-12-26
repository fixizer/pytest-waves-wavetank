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

`point-7/`: the repair of points 7, 8 and 9 as it was tried (`repair.patch`, against bb9cd80), and 73 cases in 36 small projects
(`cases.py`; `expected.txt` has what each gives before and after). An earlier trial made the two changes as the hand-over
describes them; the audit of the first draft of the block found that a worker then still runs the body of a test whose wave is
not known, also in a blocked wave, that hooks which act before the worker sends its list end in a KeyError, that a node id
which a fixture changes for good is lost, and that `report.waves` set in the plain hook comes too late for some conftest files
and too early for others. The audits of the second part found more in the next trial: with pytest-xdist 3.8.0 a run whose
worker meets an unknown test only when it starts did not end or ended with an internal error (`start`, `start-waves`,
`start-inner`); a move inside a group was an error; a failure counted for a test of a later wave when a fixture gave the failing
test its node id (`other-id`); and with -n the rerun of a second test with the same node id took back the failure of the first
(`copies-protocol`). `repair.patch` answers these. With it, on Python 3.15.2, pytest 9.2.0 and pytest-xdist 3.9.0:

* The suite of bb9cd80: 1,763 passed, 12 failed, all expected: two tests of `tests/test_state.py` call `Failures.add` with two
  arguments, and ten cases of four tests of `tests/test_whole.py` have two tests with one node id in two groups.
* The projects with real plugins, 61 with 585 runs and 38 with 306 runs: the same as bb9cd80.
* Random projects: 150 of `whole.py`, 150 of `whole2.py`, 120 runs of `series.py`, and with the trial before it 300, 300 and 240:
  none otherwise than the model.
* The 73 cases also with pytest-xdist 3.8.0, its development version, the development version of pytest and pytest 9.0.0: the
  same, but for the counts of failed subtests, which pytest 10 words in another way, and for the cases in which a fixture gives a
  test another node id with pytest 9.0.0, where pytest itself ends that test with an error; the later waves are blocked there too.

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

What makes the difference: pytest rewrites the tests and the modules of pytest-xdist when it loads them, and keeps what it made
as bytecode only where Python may write bytecode. The check forbids it, so in a new clone and environment every run does it
anew, each of its processes and each run inside a test. The load was at most 13.2 on the PC and 7.0 on a board.

**A rehearsal**: the command of a part (`tests/mutation_part.py`, `--nice -10 --cores 0-7`) with a part of 6 entries on each board
at the same time, 09:10 to 10:18 (`boards/`). Three controls with 1,775 tests passed; 18 entries, all killed, no line marked; 573
to 593 s an entry, the second look included (2 to 60 failing tests); load at most 7.24, never less than 14.5 GB of memory and
7.8 GB of `/tmp` free. `tests/mutation_records.py` read the three records together, also while the parts ran.

**What a second look costs on average**: in the check of 322bc21 an entry had 14.9 failing tests in the mean, 2.5 % of its suite
(median 4, at most 261). On D3 that is about 50 s on a board and 20 s on the PC, beside the run of the whole suite.

**The reader with the records of several machines** (`machines/records-by-machine.patch`): the reader of bb9cd80 takes what a
later state no longer shows for cleaned, whatever machine that state is of. With the records of a trial, a directory that a
check had left on one board was "none" with bb9cd80 as soon as a part had started on the PC, and is named with the patch until
that board itself starts a part without it.

* `workers-option/prototype.patch`: a trial of the option for the number of workers.
* `machines/`: a prototype of the script for several machines, and what was tried with it.
