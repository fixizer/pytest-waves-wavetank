# The early review of the commit for points 7 to 9 (2645f3e, then 3c9e676, now e93d8dd)

The first part, up to "The rest of the review", is what section 7 of `blocks/34b8bf6-early-review.txt` asks for. A reader of the source
found it, and the reviewer brought it about once more with tests of its own, those of the patch. The rest belongs to
`blocks/2645f3e-early-review.txt`.

States: 2645f3e, whose `src/` is that of f983d62; 3c9e676, which replaced it on 2026-12-27 with what the implementer's own reader had
found; "before" is a50797e, a state without the code of points 7 to 9 (88418b5, the parent, has the same `src/`); 0.2.1; "alone" is
`--no-waves`. Python 3.15.2, pytest 9.2.0, pytest-xdist 3.9.0, if nothing else is said.

## 7.1: the comparison

| run | before | 2645f3e | 3c9e676 | with the patch |
|---|---|---|---|---|
| two batches of two modules, a hook reverses the first in `pytest_collection_finish` | runs in the wrong order | exit 4, "this test is not in a place of its group" | the same | the same |
| the same for the second batch | runs in the wrong order | **exit 0, `test_d2` (wave late) before `test_c2` (main)** | **the same** | exit 4, the same error, after the tests of the first batch |
| the hook of the run loop called twice, a node id changed for good in between | exit 0, as on 0.2.1 and alone | **exit 4, "a hook put this test into the run, or gave it this node id"** | **the same** | exit 0 |

`projects/batches` (with `BATCH=1` or `BATCH=2`) and `projects/loop-twice` show them. `points-7-9.patch` is against 2645f3e and applies
to 3c9e676 as well. With it tests/test_changes.py and tests/test_reports.py pass on 2645f3e with the latest versions, the lowest (Python
3.11, pytest 9.0.0, pytest-xdist 3.8.0), pytest-xdist 3.8.0 with the latest pytest, and pytest-xdist's development version (226 tests).
Without one of the two lines its own test fails, on both. On 3c9e676 the two files pass with this patch and
`reviews/2026-12-27-34b8bf6/tests-and-entries.patch` together (254 tests).

With the second batch reversed and the patch, the runner of buildkite-test-collector 1.11.0 catches the error, gives the batch as errored
and ends with exit code 1, not 4 (on 2645f3e, with an earlier form of the patch).

One shape stays an error with the patch (exit code 4, where "before", 0.2.1 and alone pass; also on 3c9e676): a node id changed for good
while the tests ran, then one more collection, then a second run loop over the tests of both. No plugin is known that does this.

An earlier form of the patch had the repair of the first point below in it as well. With that one, 240 runs of
`reviews/2026-12-26-handover/point-7/random/hooks.py` with new seeds and 150 random projects against a second model, which compares every
report with its attribute too, went as the model says; without it five of the 150 showed that point.

## What both reviews found, and 3c9e676 has repaired

| run | 2645f3e | 3c9e676 |
|---|---|---|
| the note of a skip: `--keep-duplicates test_a.py test_a.py`, the second test of the file fails, all tests run twice: the setup reports of this node id | passed; skipped with `skip`; **passed with `skip`**; skipped with `skip` | passed; skipped with `skip`; passed; skipped with `skip` |
| the teardown of a skipped test: the runner of buildkite-test-collector 1.11.0, a module that stops at its first failure and whose fixture fails in its teardown; the failed test and the skipped last one are handed out once more | **the skipped test runs and passes** | skipped again, as on 0.2.1 |
| a failure that a rerun takes back: the first test fails in a subtest, is run again and passes, the second fails for good, and then all run once more | **the first test runs** | it is skipped, as before |

Before, only a skipped setup report had a `skip`: the stop skipped the failed test as well.
# The rest of the review (`blocks/2645f3e-early-review.txt`)

Six readers read the commit as f983d62 and 2645f3e: the source, the mutation list, the tests, the documents, what the second part asked
for, and plugins. A seventh read what the first review had only read (eee6aec, a50797e and 88418b5), two tried to refute what they all had
found, and one looked for what was missing. The reviewer tried each point once more and wrote the patch. Then eleven more tried the patch while it was
being written, its code, its tests and its entries, or compared the block and this page with the documents and the runs. Their reports
are in `readers/`; "F/", "A/", "W/" and the like there are folders of the reviewer that are not published. The numbers below are those of the
block.

States: 0.1.0, 0.2.0, 0.2.1, 322bc21 and bb9cd80; "before", a50797e; e93d8dd, the pushed commit, whose places the block names (0dd2d3e, which
came after it, changes one test alone); "patch", 0dd2d3e with `second.patch`; "alone", `--no-waves`. One process where nothing else is
said. Python 3.15.2, pytest 9.2.0, pytest-xdist 3.9.0; the plugins in an environment with Python 3.13 and the versions named. The projects
are in `projects/`. All runs with the patch are with its last form or with the one before it, which
differs in the words of two comments and in one entry (that entry ran again); those of the readers are partly with earlier forms.

## 1.1: a plugin's own order

`own-order/` has three files in the waves late, main and setup, in this order of their names, with an async test in each in `cooperative` and
`concurrent`. `BREAK=1` lets a test of the first wave fail. "The error" is "this test of wave ... starts while tests of wave ... have not run
yet" or "... starts after a test of wave ...", with the way out.

| run | 0.2.1, bb9cd80, e93d8dd | patch |
|---|---|---|
| `cooperative`, pytest-asyncio-cooperative 0.40.0 | 6 passed | exit 4 after none or one test, the error for an async test of a later wave (test_b_main.py::test_m2 or test_a_late.py::test_l2); which of the async tests comes first is not the same everywhere |
| the same, `BREAK=1` | 1 failed, and 1 to 5 passed | the same: exit 4 after none or one test |
| `concurrent`, pytest-asyncio-concurrent 0.5.2 | 6 passed, the async test of the first wave after all tests of the last one | exit 4 after "3 passed", the error for test_c_setup.py::test_s1, which has been set up by then; its body does not run |
| the same, `BREAK=1` | 1 failed, 5 passed: the failure blocks nothing | the same: exit 4 after "3 passed" |
| `plain`, pytest-robotframework 4.7.0 | 6 passed, test_a_late.py before test_c_setup.py | exit 3, 6 passed, an internal error of the plugin that quotes the error |
| `plain`, pytest-robotframework, `-n 2` | 6 passed, in the order of the waves | the same |
| `plain`, pytest-parallel 0.1.1, `--workers 2` | 6 passed, the waves mixed | exit 3, an internal error of the plugin that quotes the error: in 25 to 32 of 32 runs, and in 32 of 32 with tests of 50 ms; the others pass |
| `plain`, pytest-parallel 0.1.1, `--tests-per-worker 2` | 6 passed, the waves mixed in some runs | the same in 0 to 24 of 32 runs, which differs from one series of runs to the next |
| `not-run`, pytest-asyncio-concurrent: a test of the first wave that `xfail(run=False)` marks, which the plugin takes up after all others | 3 passed, 1 xfailed | the same |
| `skipped/concurrent`, `skipped/cooperative` (with `--max-asyncio-tasks 1`), `skipped/plain` with pytest-robotframework: every test that is out of the order is skipped | exit 0, all others passed | exit 4, 4 and 3: the limit (e) |
| `cooperative` and `concurrent`, `-n 2` | exit 3, an internal error of the plugin's own, alone as well | the same |
| `moved`: a hook of the conftest file moves a test of the last wave in front of one of the second while the tests run | 6 passed; with `BREAK=1` 1 failed, 1 passed, 4 skipped | exit 4 after "2 passed", or "1 failed, 1 passed", the error for test_a_late.py::test_l1 |
| `without-the-hook`: a run loop that runs each test with `runtestprotocol`, the last wave first | 6 passed | exit 4 before any test, the error for test_a_late.py::test_l1 |
| `left-out`: a hook takes a test of the last wave out of the run when the loop begins, and reports it as skipped | 5 passed, 1 skipped | the same |
| `call-alone`: a run loop in the order of the waves that runs each test with `runtestprotocol` and logs its call alone | 6 passed | the same |
| `stays-in-the-list`: a run loop in the order of the waves that leaves a test of the first wave out, without a word, and in the list | 5 passed | exit 4 after "1 passed", the error for test_b_main.py::test_m1: the limit |
| `part-of-a-file/`: a run loop that has the session collect a file and then runs a part of its tests, as the runner of buildkite-test-collector does | 5 passed | 5 passed |

Without a false error:

* 99 projects with a plugin each, with three waves whose order is not that of the files, with and without a failure in the first wave: 187 of
  198 runs are the same with e93d8dd and with the patch. The others are pytest-robotframework (4, exit 3 in place of 0 or 1) and plugins that
  take a new random order each time (7). In 12 of the 187 no test runs in either state: in 8 the tests of a group do not agree on
  `no_partial_selection`, since the plugin adds tests that have no marker, and pytest-cases cannot be imported with this pytest.
* Tests of every kind with each of 53 plugins and without any, in the order of three waves and without a setting of pytest-waves, in one
  process and with `-n 2`; 22 of the plugins once more with an option that makes them do something. The tests pass, fail, are skipped or
  have the mark `xfail` (also with `run=False` and `strict`), have an error in a fixture before or after the test, or call `pytest.fail`,
  `pytest.skip` or `pytest.xfail` (the last two in a fixture as well); some are of unittest, some are coroutines. The plugins are loaded by
  the names of their entry points, as an installation loads them. Of 304 runs each with 0.2.1, e93d8dd and the patch, the reports and the
  exit codes are the same but for pytest-asyncio-cooperative in one process and pytest-parallel with threads, both with waves, whose tests
  run out of the order (the error above), pytest-cleanslate (1.2), and what is chance: the random orders, the number of passes of
  pytest-stress, the order of the threads of pytest-parallel and of the coroutines of pytest-asyncio-cooperative, and what
  pytest-asyncio-cooperative reports with `-n 2` before it breaks pytest-xdist, as it does with `--no-waves`. In 9 of the 304 no test runs
  with e93d8dd: pytest-cleanslate (3), and with `-n 2` pytest-loop (4) and pytest-parallel with threads (2), which run none without
  pytest-waves either.
* 53 plugins one after the other in one project of three waves, with and without a failure in the first: 128 of 144 runs are the same and in
  the order of the waves. The others are the plugins of the table (10), pytest-stress, whose passes both states run alike (2), and random
  orders (4).
* The runner of buildkite-test-collector 1.11.0 against a stand-in for its host, ten sets of batches: whole files in the order of the waves and
  in the reverse order, with and without a retry, parts of files, and a test once more in a later batch. The same with bb9cd80, e93d8dd and
  the patch, and no error. The files in the reverse order with one retry: 2 failed, 3 passed.
* Random projects: see "Looked at".

## 1.2: pytest-cleanslate 1.0.7

`cleanslate/` with `--cleanslate`:

| run | 0.2.1, bb9cd80 | e93d8dd | patch | alone |
|---|---|---|---|---|
| one process | exit 1: 1 failed, 1 passed (that plugin runs nothing of a later module once a test has failed) | exit 4, the error for test_a.py::test_a1 | the same, with the way out | exit 1: 1 failed, 1 passed |
| `-n 2` | exit 3, an internal error | exit 4, the error | the same, with the way out | exit 3, an internal error |

## 1.3: a session that collects twice, with `-n 2`

`collects-twice/`: no end in 2, 6, 3 and 1 of 12 runs each with 0.2.1, bb9cd80, f983d62 and the lowest versions, otherwise exit 3 after 10
to 12 tests that passed; alone 7 passed, 12 of 12. A session that is made to return after its first call of schedule has an end in all.

## 1.4: a failed test of a group that stops, and a plugin that repeats the list

pytest-stress 1.0.1, `--seconds 1 --delay 0`:

| run | 0.2.1 | e93d8dd, patch | the form that the reviewer recommends |
|---|---|---|---|
| the test in the middle fails (`repeats/middle`) | 1 failed | one failure in each pass (more than a hundred in a second), the test before it, which had passed, skipped each time | 1 failed |
| the first one fails (`repeats/first`) | 1 failed | one failure in each pass (more than a hundred in a second) | 2 failed |

The runner of buildkite-test-collector 1.11.0 with one retry, against the stand-in for its host, and a group that stops whose second test of
three fails (`one-group`): with 0.2.1 the retry of the failed test is skipped, so "skipped" is its last result; with e93d8dd, with the patch
and with the form that the reviewer recommends it runs and fails once more.

That form: a retry of the failed test runs; when the test that the group ran first comes again, all of the group is skipped as with 0.2.1.
It is in no file here, since the user has not decided.

## 2.1: the order of one collection

`two-collections/` collects `app` (wave late) and then `db` (wave setup), and puts the tests of the first in front of those of the second.

| run | 0.2.1 | bb9cd80 | e93d8dd | patch |
|---|---|---|---|---|
| in `pytest_collection` | 2 passed, 1 failed: the test of setup fails after those of late have run | the same | the same | exit 4, "this test is not in a place of its group", for app/test_app.py::test_app |
| in a tryfirst `pytest_runtestloop` (`HOW=loop`; the first collection has both) | 2 passed, 2 failed | the same | 2 failed, 2 skipped | the same error |

The batches of the runner of buildkite-test-collector are under 1.1.

## 2.2: a test that waits when the run is stopped

`waiting-test/`, `-n 2 -x` and `-n 2 --maxfail=1`, three runs each: 0.2.1, bb9cd80 and e93d8dd "1 failed, 1 error" in 6 of 6; patch "1
failed" in 6 of 6; alone "1 failed, 1 passed". 0.1.0 and 0.2.0 are as 0.2.1.

## 2.3: the result of a report

None of these projects uses anything of pytest-waves.

| project | 0.1.0 to 0.2.1 | 322bc21, bb9cd80 | before, e93d8dd | patch | alone |
|---|---|---|---|---|---|
| `results/tuple`: a hook gives a tuple, and another one adds a test with `+` | 4 passed | 4 passed | exit 3, "can only concatenate list (not "tuple") to list"; with `-n 2` exit 3, KeyError | 4 passed | 4 passed |
| `results/grows`: a UserList that grows while pytest goes through it | 4 passed | 4 passed | 3 passed | 4 passed | 4 passed |
| `results/gives-itself`: a collector whose report, an iterator, gives it once more | 2 passed | 2 passed | exit 3, RecursionError; with `-n 2` an internal error too (exit 3 or 5) | 2 passed | 2 passed |
| `results/bar`: a progress bar over a generator, which has a length and can be read only once | 3 passed | exit 5, no tests ran | 3 passed | 3 passed | 3 passed |
| `results/reads-ahead`: a generator that looks at what pytest has taken from it already | 4 passed | exit 5, no tests ran | 7 passed | 7 passed: the limit to be recorded | 4 passed |

The bar is why the patch does not go by whether a result has a length: an earlier form of it did, and ran no test there. A reader found it.

## 2.4: a collector that fails while only the check collects it

`fails-in-the-check/`, `test_m.py::test_quick`; `HOW` says what the hook for the class does. Alone each is 1 passed.

| HOW | 322bc21, bb9cd80, e93d8dd | patch | the whole file, alone |
|---|---|---|---|
| error, fail, skip (raised outside of the report of pytest), read (raised by its result) | exit 3, internal error | exit 4, "collected to find the tests of a group that allows no partial selection, and it failed to collect: ..." | exit 3 |
| exit (`pytest.exit(..., 7)`), usage, stop (`Session.Failed`), interrupt | exit 7, 4, 1, 2 | the same | exit 7, 4, 1, 2 |

With `AGAIN=1` the session collects once more after a usage error, as `--looponfail` does: with `HOW=usage` 322bc21 ends with "no rows" (exit
4), bb9cd80 and e93d8dd run a part of the group ("1 passed", exit 0), and the patch ends as 322bc21.

## 2.5: the exceptions of `pytest.fail` and the like

`replaced/`, `test_m.py::test_a`: a class beside the test has `pytestmark = "slow"`, so its markers cannot be read. pytest-robotframework
4.7.0 puts functions of its own in the place of `pytest.fail` and `pytest.xfail`, without the attribute `Exception`.

| run | 0.2.1 | bb9cd80, e93d8dd | patch | alone |
|---|---|---|---|---|
| with pytest-robotframework, one process and `-n 2` | 1 passed | exit 3, "'function' object has no attribute 'Exception'" | 1 passed | 1 passed |
| without it | 1 passed | 1 passed | 1 passed | 1 passed |

An earlier form of the patch looked `pytest.xfail.Exception` up for every report. With that plugin every test that failed ended the run with
an internal error then, or went without a word with `-n 2` (exit 0). A reader found it. The runs with tests of every kind under 1.1 are for this.

## 3: rules that no test holds

Three copies of the source of e93d8dd with fifteen changes between them, against the whole suite of e93d8dd: all 2,159 tests pass with each
of the three.

| point | what the change does | the test in `second.patch` |
|---|---|---|
| 3.1 | the node ids compared in a wrapper of pytest_runtestloop that comes before all others, and only the places in its hook | `test_node_id_that_changes_before_the_run_loop_begins_is_an_error` |
| 3.1 | the second comparison in the plain hook of pytest_runtest_protocol, after the wrappers | one more case of `SHOWN`: a tryfirst wrapper that gives all tests other node ids when the first one starts |
| 3.2 | `stops=earlier.stops`, `wholes=earlier.wholes` | the batches with a failure in the last one; the plan with a mark on the last module |
| 3.3 | the group looked up by the node id at the start | `test_stop_reaches_a_test_of_its_group_that_has_the_node_id_of_a_test_of_another` |
| 3.3 | the running test compared with the report by the node id | `test_stop_does_not_reach_a_failed_test_whose_report_has_another_node_id_when_a_plugin_runs_it_once_more` |
| 3.4 | a start goes to the test that was classified under its node id | one more case of `test_attempt_that_no_plugin_says_is_run_again_counts` |
| 3.4 | the running test stays the outer one | `test_report_of_a_test_that_a_plugin_runs_inside_another_counts_for_the_inner_one` |
| 3.5 | `if sent is not None` | `test_report_that_a_worker_makes_once_its_tests_have_run_is_one_of_the_last_test` |
| 3.6 | the groups compared without their key, or without their kind | two more cases in tests/test_node_ids.py |
| 3.7 | `node.name` in place of `node.nodeid` in `_in_file` | `test_test_that_a_hook_gives_in_the_report_of_a_class_with_the_name_of_its_own_is_of_its_own_class` |
| 3.8 | the reports followed only until they come back to the node itself or to the first collector on the way | `test_class_in_a_class_in_which_a_hook_gives_the_module_once_more_is_read_once` |
| 3.8 | thirty in place of fifty; the third on the way taken for one without end | the parameters 51 and 61 of the test on many modules |

3.7 is `samename/`: a hook has the second test of `TestStore::TestCases`, a class that allows no partial selection, listed by
`TestCache::TestCases`. `-k test_1` is the error that names it on e93d8dd; with the change it is 1 passed, 2 deselected.

## 4: tests and entries

* 4.3 Tried with a copy of the source whose scheduler raises a KeyError when the last worker has ended. Ten parallel cases of
  tests/test_changes.py pass with it on 2645f3e. With the assertion in `Runner` they fail, and the whole suite passes on the right source
  but for `test_file_of_which_pytest_makes_no_report_does_not_count` and
  `test_hook_that_raises_after_its_yield_leaves_the_ending_to_pytest`, whose runs end so by design and now say so.
* 4.4 The hooks of each project were taken out one at a time, and the test run: 48 cases of 20 tests of 2645f3e passed (45 without the first
  hook, three without the third). 14 of 14 pairs of such a case and the entry of its rule pass with the hook out and the rule broken. Today every
  hook is called, with each of the versions.
* 4.5 The entry on the object that is gone, 12 runs with temporary directories of twelve lengths: noticed in 2 of them with Python 3.13 (a
  reader, in another folder: in 4 of 12, and in 8 of 12 on 2645f3e), and in all with 3.11, 3.14 and 3.15. In the form of the patch the test passes with the code and fails with the change with 3.11 to 3.15
  and with pytest's main branch.
* The two workers that append to one seen.txt were a point of this block as well. CI run 52080979555 on e93d8dd found it first: on Windows
  one of the 15 lines was gone. The implementer has repaired it (0dd2d3e).

The patch: all 2,366 tests pass (2,159 in 0dd2d3e), none skipped, with the latest versions, with the lowest ones (Python 3.11, pytest 9.0.0,
pytest-xdist 3.8.0), with pytest-xdist 3.8.0 alone, with its development version, and with Python 3.12, 3.13 and 3.14. With pytest's
development branch seven tests fail, the same seven as on e93d8dd: `test_test_that_has_a_next_item_but_no_verdict_is_an_error`, four cases of
`test_report_of_any_phase_tells_an_attempt_that_is_run_again` and two of
`test_failed_subtest_of_a_test_that_is_not_run_again_counts`: the output of that version has changed (open items line 771).

The entries: 1,215 (1,112 in 0dd2d3e), and each applies exactly once. 146 are new or changed, and 8 names are gone: others stand for them,
but for the one on the copies of the tests of an earlier collection, whose rule has changed (2.1). All 1,215 were
run on 24ee0a0 with the patch, by the implementer's own tests/mutation_sweep.py: a test notices each of them (`second-known.txt` is
made from its output).

## 5: the documents

| point | run | result |
|---|---|---|
| 5.1 | a wrapper of pytest_runtest_makereport changes `report.nodeid` of the failed first test (`report-id`) | 0.1.0 to a50797e: 1 failed, 3 passed; since 2645f3e: 1 failed, 3 skipped. With `-n 2` exit 3 on each |
| 5.1 | the same hook, and the failed test is the first of a group that stops (`report-id-stop`) | 0.2.0 to a50797e: 1 failed, 2 passed; e93d8dd and patch: 1 failed, 2 skipped |
| 5.1 | a plugin logs a passed report of a check of its own in the controller, `-n 2` (`report-of-a-plugin`); pytest_handlecrashitem renames the report of a crash, `-n 2` (`crash-renamed`) | 0.1.0 to a50797e: exit 3, KeyError; since 2645f3e: 5 passed, and exit 1 with the crash reported |
| 5.2 | the runner of buildkite-test-collector 1.11.0 over three files in three waves, the first fails (`three-files`; `one-file-after-the-other` does the same with a conftest) | 0.1.0, 0.2.0, 0.2.1, 322bc21: 1 failed, 3 passed; bb9cd80, e93d8dd, patch: 1 failed, 3 skipped |
| 5.2 | a run loop that has the session collect each file, runs it at once, and in the end runs each failed test once more (`retry-blocked`); a test of the later wave fails the first time, and one of the earlier wave always | the earlier wave first: to 322bc21 3 failed, 1 passed; since bb9cd80 2 failed, 1 skipped. The later one first: to a50797e 3 failed, 1 passed; e93d8dd and patch 3 failed, 1 skipped: the retry of the later wave, which is blocked by then, is skipped |
| 5.3 | a plain pytest_collection_finish of a conftest appends a test that fails, `-n 2` (`added-at-the-end`) | 0.1.0, 0.2.1: exit 0, 4 passed, the new test never runs; since 2645f3e: exit 4 with the error |
| 5.4 | pytest-rerun-all 0.1.1, `--rerun-iter 2` (`rerun-all`) | pytest 9.0.0: three tests pass, then the error, exit 4; pytest 9.2.0 and pytest's main branch: 6 passed |
| 5.6 | a test of the run run inside another with `-n 2`, in the body of that one (`inside-a-test`) / in its protocol outside of the phases | exit 1, the outer test fails with the AssertionError of pytest-xdist and the later wave is blocked / exit 3 |
| 5.7 | a session that collects twice (`collects-twice`), and the first test fails (`BREAK=1`) | one process: 1 failed, 1 passed, 5 skipped. `-n 2`, six runs each: exit 3, "2 failed, 2 passed, 7 skipped", or exit 2 after one to four tests, on 0.2.1, bb9cd80, e93d8dd and with the patch |
| 5.7 | the same without a failure | one process: 7 passed. `-n 2`: exit 3, or no end (1.3) |
| 5.12 | `session.items.reverse()` in a plain pytest_collection_finish of the root conftest, the last test ends its worker, `-n 2` (`crash-after-a-move`) | the crash is reported for the first test; alone as well |
| 5.12 | a module fixture that raises in its teardown, a new test put in while the first one is set up (`fixture-that-does-not-stop`) | one process: exit 1, a traceback with the text of the error in it; `-n 1`: "worker gw0 went down with no test running on it"; with pytest-xdist 3.8.0 exit 4 and the error |
| 5.12 | a hook takes two of the three tests of a group out in pytest_collection_finish (`whole-late`) | exit 0, 1 passed, also with `-n 2`, on a50797e as well; `-k test_1` in place of the hook is the error |
| 5.14 | a collector in a class that lists one more of its kind each time (`loops/grows`), both tests of the class by node id | bb9cd80, e93d8dd: exit 3, RecursionError; patch: exit 4, "failed to collect: RecursionError"; 322bc21 and alone 2 passed |
| 5.14 | a class that runs the files of its directory below it, its own file among them (`loops/folder`), the same | bb9cd80, e93d8dd, patch: exit 4, "failed to collect: ... RecursionError"; 322bc21 and alone 2 passed |

## Looked at

What the readers held against the rules and found right, so that nobody looks again. Each line has its numbers in `readers/`.

* The rules 1.1 to 1.7 of the second part, with 840 random projects in one process and 350 with `-n 2` against a model of a reader's own, on
  the lowest, the latest and the development versions, but for what the blocks name; 2,300 in one process and 540 with `-n 2` of another
  reader against a second model; the 213 runs of `reviews/2026-12-26-handover/point-7/` with the latest versions, pytest-xdist 3.8.0 and the
  lowest versions.
* 249 changes of one point each in the lines that 2645f3e changed in src/: all are noticed but one that changes no behaviour and one at
  scheduler.py:193, which a test of e93d8dd notices. The 127 unchanged entries that no reader had run before, and the 47 that the changed tests of tests/test_whole.py noticed before.
* 130 projects whose hooks change nothing, in one process, 60 with the lowest versions and 40 with `-n 2`, against a50797e: reports, exit
  code, output and JUnit XML are the same. 12 without any setting of pytest-waves, with the plugin and without it: the same.
* 101 plugins loaded one by one, and about 60 in use, one process and `-n 2` where they work there.
* Groups that allow no partial selection together with hooks that change the tests: 352 random projects in one process and 110 with `-n 2`,
  against a50797e: only the new errors, where they belong.
* The order of the threads' events in pytest-xdist 3.8.0, 3.9.0 and its development version: an error of a worker while others are inside a
  wave, with `-x` and `--maxfail`; reports after the stop; a crash.
* The time: about 0.06 ms more for each test in one process. Nothing grows with the square of the number of tests but the way of a chain of
  collectors in which each lists the next one and all are made in one place, as since bb9cd80 (800 tests: 8 to 10 s in place of 0.5 s;
  `readers/rest.txt`, R8).
* Every sentence of the README, the concept and the changelog that 2645f3e changed, against 0.1.0, 0.2.0 and 0.2.1, but for section 5.
* The loops of eee6aec and 88418b5: modules, classes, files and folders made anew, two loops with one collector in common, a ring of four,
  chains and rows of up to 400 modules; four batches of random projects, the largest of 592. And a50797e, once more.
* The patch (1.1 and 2.1): 3,040 random projects in one process against a model of the rule (1,600 with the latest versions, 480 each with the
  lowest ones, with Python 3.14 and with pytest's development branch), with run loops in an order of their own, tests that move or go while
  the tests run, tests run without the hook, and several collections before and while the tests run: no difference. e93d8dd differs from
  that model in 6 of 60. And 400 with run loops that do these things in odd ways (tests in threads, inside other tests, without a log, with
  results of a plugin's own, twice), judged by when the tests really began and ended: no run in the right order ended with the error, but 13
  in a wrong one passed, each with one of the limits that the block names, or with an early test that was skipped. With `-n 2`,
  `--maxfail` and a conftest file below the root directory 240 random projects, 60 each with the latest versions, pytest-xdist 3.8.0, the
  lowest versions and the development version of pytest-xdist: no difference from the rules. Two readers ran about 730 and 7,000 more with
  earlier forms, and held these against e93d8dd with pytest's own options and about 20 plugins. A third one tried 882 pairs of a way to run a
  test and a kind of test, in the order of the waves and out of it, with an earlier form: 89 that nothing was wrong with ended with the error,
  and 19 wrong orders passed. Each is of a shape that 1.1 of the block names, but for one of `xfail(run=False)`, which is repaired. With the
  last form it is 78 and 26: a test whose fixture ends the setup with `pytest.xfail` does not count as started any more either, as the block
  says.
* The patch (2.3 and 2.4), an earlier form of it: 20 kinds of a result, for a whole file and for a node id, and 12 of them in a group that
  allows no partial selection; 22 kinds of an exception from 11 places, 242 pairs, against e93d8dd and alone. 120 of them differ from
  e93d8dd, each an internal error that is the configuration error now.
* The words of sections 1, 2, 5 and 6 of the block: every place and every quotation that they name, and the runs behind them.

Not reached: pytest 9.1; macOS, and Windows but for CI; 125 of 226 plugins, for lack of what they need; the real `bktec` (a stand-in took its
place); more than three workers. One reader thinks that a full check takes a fifth to a quarter longer than that of bb9cd80 would have (not
measured on an idle machine).
