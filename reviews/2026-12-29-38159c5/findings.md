# The user's decisions of 2026-12-29 and the six commits after 24ee0a0: what was tried

It belongs to `blocks/38159c5-review.txt`, whose numbers it uses. The tree is 38159c5 with `guard.patch` and `guard-sentences.txt` of
`reviews/2026-12-28-24ee0a0/` and with `retry.patch` and `sentences.txt` of this folder. Python 3.15.2, pytest 9.2.0 and pytest-xdist 3.9.0 where
nothing else is said, Linux 6.18. `$SP` in the scripts stands for folders of the reviewer's machine.

## 1. Plugins that run tests once more

`repeats.py` makes a project of four modules, each a group with `stop_on_failure=True`: in `a` the second of three tests fails, in `b` the first of
two; in `c` the second of three fails the first time and passes then; in `d` none fails. Some cases have other modules: `e`, whose last of three tests
fails; `p` with a test with parameters between two others, whose second case of three fails, `q` with such a test as the first of the file; two files
`x` and `y` that are one group by name, in which the second test of `y` fails, or that of `x`; `k` with a class of three tests before another test, in
which the second fails; or modules with a fixture that fails in its teardown ("torn"), which pytest reports for the last test of the module that came,
here one that the stop has skipped. The project runs without pytest-waves, with 0.2.1, with `guard.patch` alone, where a failed test always runs again, and
with `retry.patch`. The table has the results of the failed tests. "Once" is failed once, then skipped each time; "each time" is run each time. The
runner is that of buildkite-test-collector 1.11.0 with a stand-in for its server. Python 3.13 and pytest 9.2.0 where nothing else is said.

| What runs the tests once more | failed test | 0.2.1 | `guard.patch` | `retry.patch` |
|---|---|---|---|---|
| pytest-stress 1.0.1 `--seconds 1` | a2, b1, c2 | once | each time (c2 passes) | once |
| the same, with pytest-rerunfailures 16.7 and `reruns = 1`, also behind a test that passed in its second attempt | a2, b1 | once | each time | once |
| the same, behind such a test alone: the group has only these two | the second | once | each time | each time: a limit (*) |
| pytest-stress 1.0.1 with pytest-forked 1.7.5; Python 3.11, pytest 9.0.0 | a2, b1, c2 | once | each time (c2 passes) | once |
| pytest-loop 1.0.13 `--seconds 1`; Python 3.11, pytest 9.0.0 | a2, b1, c2 | each time, and all others too: it goes by the node ids, which change | each time (c2 passes) | once |
| pytest-loop 2.0.4 `--seconds 1` | a2, b1, c2 | once | each time (c2 passes) | once |
| the same, with pytest-rerunfailures 16.7 and `reruns = 1` | a2, b1 | once | each time | once |
| pytest-run-parallel 0.10.0 `--forever`, stopped after four passes | a2, b1, c2 | once | each time (c2 passes) | once |
| pytest-stress, and pytest-loop 2.0.4 `--seconds 1`, torn modules | a2 | once | each time | once |
| the same | b1 | once | each time | each time: a limit (*) |
| pytest-stress, and pytest-loop 2.0.4 `--seconds 1`, a group of one test | b1 | once | each time | each time: a limit |
| the runner, the failed tests again | a2, b1, c2 | once | each time (c2 passes) | each time (c2 passes) |
| the runner, whole files again | a2, b1, c2 | once | each time (c2 passes) | once |
| the runner, whole files twice more, then the failed tests three times | a2, b1 | once | each time | failed, skipped twice, failed three times |
| the runner, all tests of `a` that did not pass, three times | a2 | once | each time | each time |
| the runner, `a` in parts: the first test, the other two, these two again, the second alone | a2 | once | each time | each time |
| the runner, `a` as a whole, the second and the third test, the second alone | a2 | once | each time | each time |
| pytest-stress `--seconds 1`, `p` and `q`, and the group of two files | p1[2], q1[2], y2 | once | each time | once |
| the runner, the tests with parameters of `p` and `q` by their functions, twice more | p1[2] | once | each time | each time |
| the same | q1[2] | once | each time | once: a limit |
| the runner, the second of the two files, twice more | y2 | once | each time | each time |
| the runner, both of the two files, twice more | y2 | once | each time | once |
| the same, but each of the two files in a batch of its own | y2 | once | each time | each time: a limit |
| the runner, `a` as a whole, then twice more in two batches: the first test, the other two | a2 | once | each time | each time: a limit |
| the runner, the first of the two files, twice more, where its second test fails | x2 | once | each time | once: a limit |
| the runner, the class of `k` by its name, twice more | k2 | once | each time | once: a limit |
| the runner, two files with a group of two tests, one in each, and with other tests: each file by itself, then both twice more | the first of the group | each time | each time | each time: a limit |
| the same, both files each time | the first of the group | once | each time | once |
| the runner, `e` in parts: the third test, the first two, the third, the whole file twice | e3 | once | each time | failed twice, skipped twice |
| the runner, `e` in parts: the third test, the whole file twice, the third | e3 | once | each time | failed twice, skipped, failed (**) |
| the runner, torn modules, all tests with a failed report | a2, b1 | once | each time | each time (*) |
| the runner, a torn module of three tests in two batches: the first two, the third; then the first two twice, both with a failed report | the first | once | each time | each time (*) |
| the runner with `reruns = 1`, the tests with a failed attempt: the first of the group, which passed then, and the second, which failed | the second | once | each time | each time |
| the same, where the group has only these two | the second | once | each time | each time (*) |
| the runner, a group of one test | b1 | once | each time | each time |

(*) Without 2.2 of the block the failed test (b1, the first of the three, or the second of the two) is skipped here from its second turn on. For pytest-stress that would be
right, for the runner not. The two cannot be told apart: the same two tests come in the same order, both with a failed report.
(**) The first time that the whole file comes, its first two tests are new.

With `--loop 3` of both releases of pytest-loop, pytest-rerunfailures `--reruns 2`, pytest-retry 1.7.0, flaky 3.8.1, pytest-rerun-all 0.1.1,
pytest-repeat 0.9.4, pytest-flakefinder 1.1.0 and pytest-rerunclassfailures 0.2.0 the results are the same with 0.2.1, `guard.patch` and
`retry.patch`. With pytest 9.2.0 pytest-forked fails every test and pytest-loop 1.0.13 `--seconds` ends with an internal error, both also without
pytest-waves. By hand more ways were tried, for which no plugin is known: a run loop that runs a group again in another order, also where a hook
changes the order after the collection; one that names another next test than the one that it runs next, or none; one that runs tests again by
`runtestprotocol` alone, without the hook; one that has the session collect the failed test anew and runs it by itself; one that calls the hook twice
at once for the last test of its list; and a conftest that a later collection loads and whose tryfirst implementation of the hook runs each test
itself. All are limits of 2.5. So is a group with two tests of one node id: it was run twice as a whole, with each of its six tests as the one that
fails, where the last test names none and where it names the first, and the failed test was skipped the second time except where it was the second of
the two or came right before it. In the case of the conftest the note is right if it is in the wrapper of pytest-waves (2.3). But then a run loop that
enters the wrappers of the hook with the item alone, by the function with which pytest-asyncio-concurrent 0.5.2 enters them with both, ended with an
internal error.

## 2. Random repetitions

`random_repeats.py` makes projects of one to three modules, most of them groups that stop, with up to five tests, many of which fail, in the setup,
the call or the teardown, always or in some of their runs; a third of the modules is torn. A run loop runs the tests in batches. In half of the
projects the first batch has all tests; in the others each module comes in one to three parts, in any order, now and then with a test that has failed
by then. Up to eight batches follow: all tests; a whole group; the tests with a failed report, all or some of them or one; all tests that have not
passed; or any one test. Now and then a batch has another order. The last test of a batch names the session as the next one, as that runner does, or
None, as pytest-stress does. In a third of the projects each batch has all tests in the same order, and the last one names the first, as with
pytest-run-parallel and pytest-loop 2.0.4.

The script judges each start of a failed test by its batch, which the code does not know. Two things have to hold without exception, since the user's
decision asks for them. Where every test of the batch has had a failed report, as when a plugin runs the failed tests once more, it has to run. And
where its whole group comes once more in the batch, in its order and without another test in between, it has to be skipped, except where all before it
and the next one have a failed report or there are none (limits of 2.5). And each start is held against the rule of 2.1 and 2.2, worked out from the
batches.

| A failed test that comes again | latest, 2,000 projects | Python 3.11 and the lowest versions, 600 projects |
|---|---|---|
| in a batch of tests that all have a failed report | ran 3,633 times | ran 1,083 times |
| with its whole group | skipped 6,370 times | skipped 2,171 times |
| the same, but all before it and the next one have a failed report | ran 155 times | ran 67 times |
| the same, a group of one test | ran 962 times | ran 217 times |
| the only one of its group in the batch | ran 191 times | ran 69 times |
| with a part of its group | ran 177 times, skipped 5 times | ran 38 times, skipped 3 times |
| with its whole group or a part of it, one of which came for the first time | ran 107 times | ran 38 times |
| with its whole group in another order or with other tests in between | ran 141 times, skipped 11 times | ran 55 times, skipped 7 times |

No start is otherwise than the rule or against the two demands. Each start counts in one row of the table only. (The seeds are 110000 to 111999 and
120000 to 120599, those of the comparisons below 100000 to 100499 and 110000 to 110399.) Where the failed test was skipped with a part of its group,
in another order or with other tests in between, all tests before it in the group had come before it in the batch, and the one that follows it there,
if there is one, was the next (limits of 2.5).

`LAST=next` makes the last test of a batch name the first one of the next batch, as no known plugin does where that has other tests. Then 92 of 500
projects are otherwise than the rule (a limit of 2.5): of 720 failed tests that came with their whole group 115 ran, and of 1,171 in a batch of failed
ones 15 were skipped.

With `guard.patch` alone 270 of 400 projects are otherwise than the rule. Of the forms of the rule that were tried and rejected, for the reasons that
the sentences for item 28 give, the one that went by the order in which the tests came for the first time, without rows, is against the two demands in
22 of 400 projects, and the one that took one test before the failed one for enough in 7 (and otherwise than the rule in 23).

## 3. What the patches pass

* The whole suite: 2,444 tests passed with each of Python 3.11 with the lowest versions, 3.12, 3.13, 3.14 and 3.15 (3.15.2 and 3.15.3) with the
  latest, pytest-xdist 3.8.0 with the latest pytest, and pytest-xdist's development version. With pytest's development version seven cases fail, those
  of the three tests that item 28 names, the same as without the patches.
* `tests/mutation_list.py`: exit code 0. `tests/mutation_sweep.py` over the whole list of 1,280 entries: each was noticed by a test that was known.
* The three document scripts, with all sentences.

## 4. The six commits after 24ee0a0

* Each point of the second and of the third block was held against the tree of 38159c5: the code and the tests against the patches, each sentence
  against sentences.txt, each statement of the documents on what was tried by trying it again. What is not so is in point 5 of the block.
* The limit of 5.9, with pytest 9.2.0 and 9.0.0: a module with two tests and a doctest, a group that has to be selected whole, `--doctest-modules`,
  and a conftest that gives the modules other node ids in `pytest_collection_modifyitems`. The two tests pass without the doctest, and the doctest
  without them; one of the two tests alone is the error. Without the conftest each of these runs is the error.
* `blocked pty` (5.2): with the helper of 38159c5 a terminal that had refused a write took 2,048 bytes more a tenth of a second later in 2 of 20
  tries. After five refusals in a row it took nothing more, in none of 20. With `retry.patch`, `blocked pty` ran ten times in a namespace of its own,
  on the narrowed check with the entries 3, 4, 6 and 50 (62 in the last form of the list): each time the terminal held 17,408 bytes and no byte of the
  part reached it, and the nine runs that got the signal ended with "cut off by signal 15" 0.2 seconds after it.
* 5.1: beside a process with the command line of a queue, `rules` ran at 38159c5 and does not start with `retry.patch` (exit code 2, and it names the
  queue). Alone it runs, 14 of 14 trials as they should be. `sweep-beside-a-queue`, as it is with `retry.patch`, passes with it and fails with the
  question of 38159c5, which took the shell of the trial for a queue.
* 5.10: a project with two modules that stop at their first failure and `waves_default`, a stub, a package without tests, whose `__init__.py` fails
  when it is imported, and one with tests, with pytest-ruff 0.5 and 0.6: `--ruff`, `--ruff-format`, both, both with `-n 2`, with `-m ruff`, with
  `--lf` and with `--no-waves`. The checks of a file are in its file group with both releases, and no stop of a module skips one. (0.5 makes no check
  with `--ruff-format` alone and fails with that package, since pytest imports it for the check. 0.6 repairs both.)
