# The early review of the first part: 33203a9 and 34b8bf6, tried again on the commits that followed

What was reviewed: commit 2 (33203a9, documents) and commit 3 as it stood on the evening of 2026-12-26 (34b8bf6) of the round after bb9cd80, against sections 1 to 5 of `blocks/bb9cd80-after-handover.txt` and the concept, the README and the architecture. The implementer replaced 34b8bf6 in the same night by eee6aec and put the commit for points 7 to 9 on top of it: 33a8dac, which became 2645f3e when a50797e (the two decided points) and 88418b5 (tests and documents) went in between, and then 3c9e676. So every finding was tried once more on 33a8dac, and what no longer holds stands under "Gone". The lines of `src/` that the findings are on are the same in 33a8dac and 2645f3e; the tests of the patch and each change of point 2 were run on 2645f3e again.

How: six readers (the source; the tests of whole-group selection; the mutation list; what the block asked for and what it did not; the other tests; the documents), and one that tried to refute each finding with projects of its own. Then the reviewer, on the newer commits, and one who checked the block, this file and the patch against them. `readers/` has the reports of the six with the verdicts, and `readers/verify-besides.txt` what the one who tried to refute them saw beside them; what a last reader found, who looked for what nobody had looked at, comes with `blocks/2645f3e-early-review.txt` (one more rule without a test).

States named below: 33a8dac and eee6aec; "D3" is bb9cd80; 322bc21; 0.2.1; "alone" is `--no-waves`. Versions, if nothing else is said: Python 3.15.2, pytest 9.2.0, pytest-xdist 3.9.0; "lowest" is Python 3.11, pytest 9.0.0, pytest-xdist 3.8.0.

`tests-and-entries.patch` is against 2645f3e and applies to a50797e, 88418b5 and 3c9e676 as well: the change of point 1 of the block, the tests of points 1 to 3 and 20 entries, with the one entry that is changed (1,089 entries with it on 2645f3e, 1,069 without; each applies once, the names are distinct). The tests that it adds or changes, with the other cases of the same tests, are 169 cases: all pass on 2645f3e with the latest versions, with the lowest, with pytest-xdist 3.8.0 and the latest pytest, with pytest-xdist's development version, with pytest's main branch and with Python 3.14.

## Point 1: a class that exits while the check collects it

`projects/exits/`: a class whose own `pytest_generate_tests` calls `sys.exit("rows.csv is missing, run fetch first")`, in a module with the keyword; the run is `test_data.py::test_quick`.

| state | result |
|---|---|
| 33a8dac, eee6aec, D3, 322bc21 | exit 3, `INTERNALERROR> SystemExit: rows.csv is missing, run fetch first`; with `-n 2` exit 3 as well (`KeyError: <WorkerController gw0>`, or "Unexpectedly no active workers") |
| alone | exit 0, 1 passed |
| with the repair | exit 4, `ERROR: test_data.py::TestRows: collected to find the tests of a group that allows no partial selection, and it failed to collect: SystemExit: rows.csv is missing, run fetch first`, also with `-n 2` and on the lowest versions |
| `pytest.exit()` in place of `sys.exit()` | exit 4 already, since pytest makes a report of that one |

A run of the whole file ends with exit 3 in every state and alone. It is the same with Python 3.12 to 3.14, pytest's main branch and pytest-xdist's.

Not recorded anywhere: the lines on SystemExit in the documents (architecture 53, 208 and 241, and two of the open items list, 682 and 745) are on a collector of which another plugin makes a report, on two files with one node id, and on what a project has the session collect.

## Point 2: rules without a test

Two copies of the source of 33a8dac with all of these changes at once but three, against the whole suite of 33a8dac (2,070 tests, `-n 8`): 2,068 passed and 2 failed in each, the two cases `[two of one name]`, which are for a further change that the two copies have (sections told apart by their node ids). A third copy, of 2645f3e, with the other three (`os.path.isdir` in 2.1, 2.8 and 2.13) against its whole suite: 2,090 passed. On 34b8bf6 the readers ran each change alone against the sequential half of `tests/test_whole.py`, the parallel half with several at once, and the other files where the line is read there.

The third column is what the change does to a run; the last is the test of the patch that fails with it (with `[:1]` in `own` also the test with the copy first, two rows below it).

| point | change | effect | test |
|---|---|---|---|
| 2.1 | `not isinstance(child, pytest.File)` in the condition of `_collect_in` | `test_m.py::fast` passes without a test of a group that asks | `..._sorts_into_sections_...[one a file]` |
| 2.1 | `_file(child) == _file(collector)` in it | the same | `...[one of the directory]` |
| 2.1 | `not os.path.isdir(child.path)` in place of `not _of_directory(child)` | the same | `...[one of the directory]` |
| 2.1 | `not isinstance(child, pytest.Directory)` in its place | the whole group is refused: "no data" | `test_directory_in_a_file_is_not_collected_...[pytest.Collector]` |
| 2.2 | `[...][-1:]` in `pytest_deselected` | `-k test_1` passes | `test_what_the_session_collected_...[a module]`, with a second module that has a slow class |
| 2.3 | `(pytest.Session, pytest.Class)` in the wrapper of `pytest_make_collect_report` | every run is refused | `test_class_that_a_hook_has_the_session_collect_in_a_class_...` (new) |
| 2.4 | `self._like([file])[:1]` in `own` | every run with `--doctest-modules` is refused | `test_class_that_its_module_does_not_list_..._in_another_file` |
| 2.4 | `self._like([file])[-1:]` in it | every run is refused | `test_class_that_its_module_does_not_list_..._where_a_plugin_collects_the_file_after_the_module` (new) |
| 2.4 | `given[:1]` in `elsewhere` | the run is refused | `test_class_that_its_module_does_not_list_..._beside_a_copy_of_the_file`, the copy first |
| 2.5 | `around` without the class | `pytest test_m.py, which runs the other tests there as well` in place of `pytest test_m.py::TestK` | `test_error_names_the_class_where_a_collector_in_it_gives_a_test_of_it` (new) |
| 2.6 | `first[:1]` in `lists` | `pytest common.part::Suite`, which ends with "not found" | `test_error_names_a_file_of_a_plugin_in_the_first_of_two_that_include_it`, a second assertion |
| 2.7 | `isinstance(session.items, tuple)` | exit 3, `'collections.deque' object has no attribute 'sort'` | `test_waves_run_in_the_declared_order_...[deque]` |
| 2.8 | `session.items = type(session.items)(session.items)` before the sort | what the hook keeps in its sequence is gone | `...[Tests]`, which compares the object |
| 2.9 | `self._wave[sent[-1]]` in `crash_item` | `ERROR gw0 - worker gw0 went down with no test running on it` in place of the failed test | `test_worker_crash_in_the_last_test_of_a_wave_fails_that_test` (new) |
| 2.10 | `list(self._sent.items())[-1:]` in `_stopping` | a test of the next wave runs | `test_one_of_two_parked_workers_that_went_down_...[the first]` (new) |
| 2.11 | `for name in waves[-1:]` | `waves = web web install` passes | `...wave declared twice: in a row, not the last` |
| 2.11 | `for name in names[-1:]` | `waves_continue_on_failure = wbe web` passes | `...undeclared wave: waves_continue_on_failure, not the last` |
| 2.12 | `[*node.iter_markers_with_node("wave_group")][-1][0]` in `_asks` | `test_m.py::test_a` passes | `test_marker_of_a_directory_without_the_keyword_...` (new) |
| 2.13 | the marker left out of the error at classify.py:355 | the error does not show the marker | `test_keyword_of_a_group_by_class_on_what_a_plugin_collects_inside_the_class`, one more line of the error |

## Point 3: tests and entries that need another form

3.1. Both tests assert the error for a run by the path of the file, which has both tests of the group: `projects/below/` (`checks/shared/deep/test_checks.py`) and `projects/suite/` (`all.suite`). 33a8dac and D3: exit 4; 322bc21 and alone: 2 passed. The limit is in item 28, "So is one by the path of the file ... where a hook gives a test of the file a second time in the report of a directory above it, which the command names". The new forms were run against the entries of whole-group selection: three entries are no longer noticed by these two, and 5, 9 and 69 other tests notice them.

3.2. The hooks of the conftest files of the tests were taken out one at a time, by renaming the function, and the tests run without them: once on 34b8bf6 by a reader (those of the first row of the table), and once on 33a8dac for the tests of `tests/test_whole.py` that eee6aec brought, and on a50797e for its two (sequential cases). Each of these tests and cases passes without its hook, and also with an entry applied that it notices with the hook. For those of the first row that is the entry of their rule. The entries of the others were applied to 2645f3e one at a time, and its tests run with and without the hook:

| test (line of 2645f3e) | noticed only with the hook |
|---|---|
| `test_doctests_that_a_hook_adds_at_the_end_...` (7171), `test_class_in_a_class_that_each_around_it_has_collected_...` (8106), and the cases "a module" (7133) and "not whole" (10631) | the entry of their rule, on 34b8bf6 |
| `test_each_module_that_a_module_class_makes_...` (8035) | "the fourth of the modules that a module class gives one in the report of the other taken for one made without end", "each module of a file counted twice, when its collection starts and with its report", "many modules that a module class gives in one report taken for ones made without end" |
| `test_class_that_a_hook_has_collected_before_its_module_...` (8176) | "the children of the first report of a collector kept, not those of its last" (the case "in a wrapper"), "the reports followed without end where they lead back to a collector" |
| `test_module_that_a_class_gives_anew_...` (8268), its second hook | "only pytest's own module collectors are module collectors of the file" (the case "to leave out the classes without a test") |
| `test_class_in_the_report_that_a_hook_has_made_...` (8319), without either hook | "a collector that another object of it reported has no children", "only a class or a module counts with the report of another object of it", "a collector counts with the tests directly in another object of it, not with those of the collectors in it" |
| the two on a report that can be read only once (2815, 2824) | "a result of a report that can be read only once read before pytest reads it"; the second also "... left to pytest" |
| the cases "a module that has them collected when its report is read" (6859) | these two, and "a result of a report that can be read only once read when its collector is no longer being collected" |

The form of each in the patch fails without its hook, at the new assertion, and so do the new tests of the patch whose shape a hook makes. The 31 older tests of this kind are recorded in item 28 and stay. The new tests of the other files, above all `tests/test_changes.py`, were not looked at in this way here; those of `tests/test_changes.py` belong to the review of the commit for points 7 to 9.

3.3. With the entry as it stands `test_first_wave_has_its_verdict_before_any_worker_is_sent_a_test` and `test_run_in_which_no_test_is_selected_ends_as_pytest_ends_it` fail each time (4 of 4 runs of the tests around it), the second with an IndexError. With the condition the first fails each time (5 of 5) and the second passes. In both forms others fail now and then, those in which a worker is quicker than the verdict: one in one of the four runs as it stands, and with the condition one in one of four such runs and three in a run of all of `tests/test_parallel.py` and `tests/test_failure.py` on the busy machine.

## Point 4: the documents

* 4.1: `projects/dir-mod/` with `-k "not test_d"`: exit 4 for the group `extra/test_low.py`, which `--waves-plan` lists as a group of its own. The project of the test at 8523 of 2645f3e gives the same with `-k "not test_r"`. `projects/dir-mod-items/` (the directory lists its items itself) with `-k "not row_2"`: 3 passed. `projects/dir-cls/` (made in a class) with `-k "not test_d"`: 3 passed.
* 4.3: the moment was forced with a plugin that holds the controller's end of the pipe open and a child of the worker that holds the other: the test of D3 fails then, with nothing noted, and today's passes.
* 4.4: `projects/twice-own/` (pytest's own module): 3 passed in every state, and a run of one of the two tests of the group is the error, rightly. `projects/twice-class/` (a module class from `pytest_pycollect_makemodule`): 33a8dac and D3 exit 4, 322bc21 3 passed.
* 4.5: `projects/late-class/` with `-k test_1`: 1 passed, 1 deselected in every state.
* 4.7: `projects/counter/`: 33a8dac and D3 exit 4 for `pytest`; 322bc21 and alone 3 passed. `projects/again-in-class/` with `test_shop.py::TestShop::TestCart`: 33a8dac and D3 exit 4, "leaves out test_shop.py::TestShop::test_buy"; 322bc21 and alone 3 passed. Four random projects of the one who tried to refute the findings were refused as a whole too: one passes now, and the other three (hooks that count a class through a collector of their own in a wrapper before its yield) are the first of the two shapes, since each passes without that part.

## Point 5: the two decided points, a50797e

`projects/relative/`: a `pytest.File` beside the module of the same file, with the node id of the module; `KIND=relative` (as it is there, `Path("test_doc.py")`) or `KIND=str`, `ORDER=first` or `last`, the file before or after the module.

| form of the comparison in `classify` | str first | str last | relative first | relative last | symbolic link (item 25) |
|---|---|---|---|---|---|
| 33a8dac | error | error | error | error | error |
| a50797e, `Path()` | runs | runs | error | error | error |
| `Path(os.path.abspath())` | runs | runs | runs | runs | error |
| 0.2.1, and alone | runs | runs | runs | runs | runs |

Each also with `-n 2`. A relative path counts from the directory of the run: in a run from a directory below, with `..` as its argument, the same file is another path and the run ends with the error (0.2.1 and alone: 2 passed; `projects/relative/` with an empty folder `sub`, run from there). With the text of the path in place of a `Path` two spellings of one file on Windows would be two files again (`PureWindowsPath("C:/A/x.py") == PureWindowsPath("c:/a/X.py")`, but not their texts; not run on Windows). `tests/test_node_ids.py` passes with this form.

An iterator as the result of a report, on a50797e: a generator (4 tests), and a trylast wrapper of a conftest, in the root directory and below it, that sets `report.result = filter(...)`, give what they give alone. A plain wrapper never lost anything.

## Gone since 34b8bf6

* A collector that a hook makes in a module, in whose report that module stands, and a class that is collected before its module and gives that module, ended the run with an internal error (KeyError or RecursionError), also in a project that uses nothing of pytest-waves. The readers' projects with these shapes end without an internal error, and give what they give alone but for the runs of `again-in-class` above: `suite-class-two`, for which the first repair was not enough, passes with `test_n.py test_m.py::TestStore::TestDisk` and is refused with the two the other way round.
* The docstring of `_Collection.add` on what has no place in a report, and the sentence of item 28 on a wrapper that has the classes collected before its yield.
* Sections of one name: `[two of one name]` has the case.
* The test of a module that exits in its directory passed without its hook; it is no longer there.

## Looked at

Read or run and found right, on 34b8bf6 unless another state is named:

* The source: every changed line of `src/` with the functions around it. 900 random projects with hooks (7,220 runs), alone and in two to four of the states: every difference from D3 is a run that D3 ends with an internal error, and no run without the keyword differs from pytest alone but by what the documents say. 97 projects with `-n 2`. By the reviewer: 800 random projects, each with a random selection, against a model of the rule, each run ends as the model says (345 with the error, 453 without, 2 refused by pytest itself); 891 runs with plugins, of which 64 are wrong, all of them recorded and the same as on D3. Counted in function calls, `--collect-only` of 600 modules takes 1.7 % more than on D3 and 8 % more than 0.2.1.
* `pytest_deselected` with a list, a tuple, an iterator, names, None, and objects of its own; `session.items` as a tuple, a deque, a `UserList`, a sequence of its own, a view of a dict; `SystemExit`, `KeyboardInterrupt`, `pytest.exit`, errors and skips in a collector, with `-x` and `--maxfail` (252 runs). Only point 1 came of it.
* The tests of whole-group selection that the commit adds or changes (71 tests, 248 cases): each notices a break of its rule, and all pass with the lowest versions, pytest-xdist 3.8.0 with the latest pytest, pytest-xdist's development version and pytest's main branch. The 1,485 inner runs of the file in one process were compared with the same run alone (27 by reading): only the two of 3.1 assert a limit. What sections 3.1 to 3.6 of the first part ask for is done.
* The mutation list: the 81 entries that are new or changed are each noticed by a test of their rule; 1,023 simple changes of all conditions, loops and indexes of `src/` were made; what no test noticed and a run shows is point 2. For five more no project was found that shows them (`readers/entries.txt`, "Not reached"), and 14 were only read. The seven rules, the twelve entries and the sixteen places of the review of bb9cd80 are there.
* The other tests: 123 cases in eight versions; the parallel ones 38 times with `-n 3`; no failure by chance.
* The documents: every changed sentence of the architecture and of item 28 that a small project can show was tried, the decisions of the user were compared word for word, and no rejected alternative is lost. The three document scripts pass.
* What the block asked for and what it did not: every demand of its sections 1 to 5 is met but for the points above; no public name, no new rule, and nothing of points 7 to 9 is in the two commits.

Not looked at: Windows and macOS; the numbers of the 289 projects and of the packages searched on PyPI, which rest on the implementer's material. Only read, without trials: what eee6aec changed against 34b8bf6 and the tests of a50797e (but for the trials without their hooks, 3.2), and 88418b5. The commit for points 7 to 9 is in `reviews/2026-12-27-2645f3e/`.

## Not a finding

* "A run with every test is the error as well where a hook gives the module of one file in the report of another too": with the very object of the run only when the node ids come first, but with a module that the hook makes in both orders. The sentence stays.
* A report whose result can be read only once, in a run by a node id: `test_m.py::test_2` ends alone with a TypeError of pytest (exit code 2), which reads the result from its end (`reversed`, `_pytest/main.py:1012`), and passes with a50797e, which has made it a list.
