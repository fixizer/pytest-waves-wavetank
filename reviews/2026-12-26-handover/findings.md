# What the review of the five commits found

The state is bb9cd80, "D3" in the hand-over. Lines without a file name are those of `tests/test_whole.py`; "architecture",
"items", "concept" and "plan" are the documents below `docs/design/`. "Asserted limit" stands for the rule of CLAUDE.md:
"Record an accepted limit without a test, and do not assert it in a test that reaches its moment."

No wrong ending was found beyond the points of the hand-over but for H2 and H5. H1 and H11 have to be put right before the
first push, since CI would be red without them; the rest before the full check.

## H1. A test fails as CI runs it, on the lowest versions

`test_what_a_hook_gives_in_a_copy_of_a_file_of_the_file_itself_counts_there` (8455, new in bb9cd80) fails with pytest 9.0.0
when Python writes bytecode. Four of the readers found it independently.

* Cause: 8483 and 8486 write two different `conftest.py` of the same size (721 bytes) within one second. pytest 9.0.0 takes
  the cached bytecode where the size and the whole second of the time agree (`_pytest/assertion/rewrite.py`, `_read_pyc`), so
  the third run uses the second conftest. pytest 9.2.0 compares a hash of the source.
* Runs as `.github/workflows/tests.yml` makes them (`python -m pytest`, one process, bytecode on, a clone of its own):

  | Python | pytest | pytest-xdist | |
  | --- | --- | --- | --- |
  | 3.11.15 | 9.0.0 | 3.8.0 | **1 failed** (the parallel case), 1,774 passed, 906 s |
  | 3.15.2 | 9.2.0 | 3.8.0 | 1,775 passed, 1,012 s |
  | 3.15.2 | 9.2.0 | 3.9.1.dev10+ga0764f3e6 | 1,775 passed, 1,013 s |

  Alone, the sequential case failed in nearly every run and the parallel one in about half of them, since both writes have to
  fall into one second. So the two "lowest" jobs of CI, and the job of the release workflow that needs them, are red, or red
  at times.
* The same cause, in silence: 1328 to 1330 write `test_a.py` with `'test_m.py'` and then with `'test_n.py'`. On pytest 9.0.0
  the second pass repeats the first, and the test passes. These two are the only places (three readers ran all test functions
  with a stand-in for the runs and compared the files between them).
* Nothing showed it: every run so far, those of 6.1, of the reviewer and of the mutation check, had
  `PYTHONDONTWRITEBYTECODE=1`.
* To do: the inner runs write no bytecode, in one place for all tests: `h1/no-bytecode.patch`, an autouse fixture of
  `tests/conftest.py`. On the lowest versions with bytecode on, one of the two cases of 8455 fails in each of four runs without
  it, and both pass in each of four with it. The whole suite with it, with bytecode on: 1,775 passed on the lowest versions as
  CI runs them (one process, 443 s) and on the latest ones with `-n 8` (121 s). And 6.1 gets one run more, as CI makes it, with
  the lowest versions.

## H2. pytest-testmon ends the run with an internal error

New in bb9cd80, and also without the keyword. 322bc21, 86f3cea and 0.2.1 run these projects.

* `pytest_deselected` (`plugin.py:183`) takes whatever it is given. pytest-testmon 2.4.2 gives it stand-ins that have only
  `config` (`FakeItemFromTestmon`), and `_in_the_run` later asks each for its place: `AttributeError: 'FakeItemFromTestmon'
  object has no attribute 'parent'`, exit code 3; with `-n 2` `KeyError: <WorkerController gw0>`.
* It takes a hook or a collector of the project that has the session collect a module, a selected test of it, and a test that
  testmon leaves out. `projects/testmon/` has the smallest one.
* README line 58: "Results and the exit code stay pytest's own."
* To do: only a `pytest.Item` counts there (tried: 2 passed, 1 deselected), with a test (a plugin of the test that gives such
  an object) and an entry.

## H3. Nothing notices any more that a collection which Ctrl-C ended is checked

`test_collection_that_ctrl_c_ends_is_not_checked` (9322) was right until 86f3cea and proves nothing on bb9cd80.

* With `(pending is None or pending is self._pending)` taken out of `_whole`, it fails on 322bc21 and 86f3cea (exit code 4)
  and passes on bb9cd80. With `KeyboardInterrupt` alone counted as a whole collection, every test of a collection that is not
  whole passes (15 of 15).
* Reason: `pytest_collectstart` is new and comes before the hook of the test's conftest. So the class counts as one that has
  reported without tests, and the check, wrongly made, finds nothing left out.
* The rule: README line 64 ("or after Ctrl-C, a partial selection is not reported"), decision 15 of item 21.
* The entry "whole-group selection: the exception pending at the end of the collection not read" is killed all the same, by
  tests of other exceptions, so no check would have shown it.
* To do: a second class after `TestC`, or `tryfirst` on the hook of the conftest (both tried: exit code 2, and 4 with the
  broken rule); an entry for `KeyboardInterrupt` alone. Items line 434 says that the check gave exit code 4 there, which no
  longer holds for that project.

## H4. The weaker repair for sybil passes all tests

The code is right: a test that answers `getparent` itself is grouped by the file that `listchain` gives. But with the
weaker repair (`file = node.getparent(pytest.File)`, and no file where that is None) all tests pass. Then the key comes from
the node id cut at its first `::`: in a directory `a::b`, the examples of three files are one group `a` (sybil 10.2.0, in one
process and with `-n 2`). `blocks/322bc21-after-check-handover-sybil.txt`, 2.3, asked for this check, but the block did not
reach the implementer.

* To do: `test_test_that_answers_getparent_itself_is_in_the_file_group_of_its_file` (`tests/test_files.py:231`) also below
  `api::v1/` (not on Windows) and with a class that is a group by class; an entry with the weaker repair. Tried by a reader:
  both cases below `api::v1/` fail with it.

## H5. Whether a left-out test is seen can depend on whether the plugin that leaves it out says so

A regression of bb9cd80 in a rare shape, found by a reader and confirmed with pytest-shard 0.1.2 (`projects/shard/`).

* A conftest has the session collect a module class and adds its tests at the end (`pytest_collection_modifyitems`). A plugin
  that drops tests without `pytest_deselected`, as pytest-shard does, then leaves out a part of the group in silence: `1
  passed`, exit code 0, also with `-n 2`. With `-k` it is the error. 322bc21 and 86f3cea give the error in both cases.
* Why: `_in_the_run` counts the report of such a module only where a test of it is in the run or was given to
  `pytest_deselected`.
* How often: in the 289 projects of the table, each run once without one of its tests, told to pytest and not told
  (`scripts/silent.py`, 644 runs): on bb9cd80 no run differs between the two, so none of them has the shape. bb9cd80 lets 1 of
  these runs pass without a test, 322bc21 41, 86f3cea 35, the simplest rule 189.
* README line 43 has such hooks already ("a test that a hook adds after pytest collected its module is not seen when the
  selection leaves it out, so with such hooks a partial selection can pass").
* The other way round (`projects/class-that-tells/`): a module class of the project takes the tests of pytest's module
  through `session.genitems` and leaves one out. Without a word to pytest the run passes, as architecture line 223 says of
  such a class ("the other two are the whole group"). Where the class calls `pytest_deselected` for the test, every run is
  refused, by module and by class, also the one that the error names (322bc21 refuses in both cases).
* Sentences that it contradicts: the rejected alternative of decision 17 (items line 410: "so the limit would stay and would
  depend on what made the selection"), which the list of items line 707 does not name; architecture lines 35 ("not from
  `pytest_deselected`"), 36 (pytest-shard "covers them all"), 41 ("selected or not"), 59 (a test that a hook adds "is not
  among the tests of its group when the selection leaves it out") and 223, `plugin.py:441` and 636, and the docstring of
  `tests/test_whole.py` (6 and 7).
* Recommended: record it as a limit of point 3 and correct these sentences. A note of the list of tests before each hook
  could close it (about 15 lines more), for a shape that no known project has.

## H6. Five tests assert the error for a run that has every test

Every run that has a test of the group ends so, the command in the error as well, and item 28 (lines 715 to 719) has none of the shapes. The last
three were found by an audit of the block, which compared 1,566 sequential runs of 756 cases with the measure of the table
(items line 715).

1. 6891 with `test_1` (assertion 6913; passed on 322bc21; `projects/added-at-the-end/`): a hook adds, with
   `session.genitems`, a test that the run has already. `pytest` runs all three; the error says that `test_m.py::test_2`
   is left out. The same hook with `module.collect()` passes.
2. 6534 (`projects/no-file/`): the whole run has one test of a class in no file, and no run has the other.
3. 7819: a hook adds one of the two tests of a module of which there is no file (2 passed on 322bc21 and 86f3cea).
4. 8717: a hook leaves one of the two tests of a second class with the node id of the first out of every run (3 passed on both).
5. 8494: a hook adds one test of a class that the report of its module leaves out, beside a copy of the file (passed on both).

* To do: each is a line for the table of limits, and no test asserts it. The case `test_1` of 6891 goes. The other four keep
  their rule in a form that is right: a hook gives both tests, and the run leaves one out. At 6534 the two tests of the class
  come in the reports of two files and the run is one of them; without that no test notices entry 256 any more. At 7819 the run
  leaves one out with `--deselect`; at 8717 and 8494 the hook itself leaves one out where `-k` is given.
* Architecture lines 219 ("one of the two tests of a class in no file is a partial selection as well"), 221 ("so it is for one of
  the two tests of a class that a hook adds and that the report of the file leaves out") and 223 ("where the hook adds one of its
  two tests alone, every run is the error"; "counts where the hook adds a test of it, and not where it adds none") state these
  shapes as rules. They follow the tests.
* `h7/tests.patch` has the forms, for H7 as well. With it the three files with these tests pass on the lowest and on the latest
  versions, and every entry that the old forms notice is still noticed but for 365 (H7).

One more shape, without a test (`projects/sections-in-a-class/`): a class in no file makes the module, sorts its tests into
two sections and leaves a third test out. `pytest` is refused on bb9cd80 (322bc21: 2 passed), and so is every run that has a test
of the group but the one that the error names, `pytest checks/checks.py`, which runs all three; with the tests given
directly, without the sections, it passes on both, as architecture 216 says of such a class. A line for the table.

## H7. Other tests that assert a limit that the documents record without a test

| Test | What | Where it is recorded | To do |
| --- | --- | --- | --- |
| 1562 (case "class"), 1584, 1603 | the command where the collector of the file is no `pytest.File` | a limit in architecture 55 and items 703, a rule in architecture 56 for a class in no file | the tests stay, the sentences change, with H9, 2: the command is that of the directory, and that is a rule. It runs the whole group. The comment at 1672, which calls it a recorded limit, changes with them |
| 5033 | `-k one` passes without the second test of a class whose tests a hook gives in its place | a limit in items 674, a rule in architecture 44 and 215 | the test stays, and the limit leaves the list: that the object of such a class is not read follows from the rule that reading for the check changes no selected test |
| 8341 | the command names the first of two files that include one, and runs 2 of the 4 tests | a limit in items 704, a tested rule in architecture 220 | the test stays, and the sentence of items 704 gets the exception: by the rule of the copies, a run of the one copy is a whole one |
| 2896, 4027, 4106, 4201, the last assertion of 6421, the last three of 8751, 8769 | the command where a hook leaves a test out of every run; followed, it ends with the same error, with an error of the test's own hook, or with no test | architecture 57, items 704 | assert the error without its command, as line 6501 cuts it |
| 3664 to 3672 (test 3678) | of a text of several lines the last alone | architecture 52, items 663 | give these cases a text with one line that is not indented (`the block fails`; `the block fails (for two values):` with the values below it): the rule that the last such line counts has the case above them, whose text is a traceback. Entry 365 goes with that: with one such line nothing can show what it breaks, and with two it is the limit |
| 5423 | a command that runs a part of the group (a test that a hook gives in the report of another module) | items 28, Limits | leave the command out |
| 7988 | `pytest test_m.py` passes with 2 of the 4 tests, where the collector of a directory has a relative path | items 694, 718 | leave out the last assertion |

## H8. Tests that prove less than they say

The rules are tested elsewhere where nothing else is said.

* 3723 ("counts with the report of an earlier collection") passes where everything is dropped at the end of a collection. It
  should count the collections, as the tests beside it do (`COLLECTSTART`).
* 6201 passes where its hook changes nothing. Add `set(result.outcomes) == {"test_m.py::test_a", "test_n.py::test_c",
  "test_m.py::test_b[é]"}`: it rests on a private attribute of pytest that has changed its name once.
* 9298 (`-x` in the middle of a module) cannot tell whether the check is made. The number of collections of `TestC` can (1,
  and 2 with the check).
* 2872 says that both objects of a module count and passes where only the last does: `test_b[1]` is missing in the assertion.
* `ONE_NODE_ID` (3762, 3978; architecture 213): four of the nine cases do not test what their name says, and one tests nothing
  of its own.
* 7014 (`kept.txt`) passes whether the directory counts or not. 1848 (three cases) and 1498 ("a module") notice only two
  breaks at once; 6464 has two cases twice; 2577 can never fail.
* `tests/test_reruns.py`: the comment at 28 to 30 is not true (the stand-in leaves a failed subtest in the count in a
  sequential run too), so the exit codes at 430 and 476 prove nothing.
* `tests/test_parallel.py:584`: the check of the signs cannot fail in the two cases of another order.
* `tests/test_collection_errors.py:184` (stop, parallel) and `tests/test_stop.py:369` (parallel) cannot fail for their rule.
* 7935 (four cases), 7966, 8412, 9337, 9448, 9467, 9622 and 9650 would pass if pytest no longer called their hook. Each does
  fail for its rule today; an assertion that shows what the hook does would keep it so.
* The docstring of the file (10 to 15) does not name 9448, 9457 and 9467, which run in one process alone.

## H9. Documents and comments

1. Concept line 136 ("the tests that a hook adds directly under the session form one such group in each wave") contradicts
   README line 83, architecture 27 and the tests, since 504b70f: such a test is grouped by the path in its node id. A
   sentence that the user approved: a question for the user.
2. Architecture 55 and items 703: "the path is that of a `pytest.File` in it, if it exists". On bb9cd80 the command is the
   directory where a collector that is no `pytest.File` includes a file (`projects/collector-with-a-file/`; until 86f3cea it
   was the path of that file). The command runs the whole group. The old one cannot simply come back: without the condition
   on `pytest.File` in `other_directory`, `test_error_names_the_directory_in_whose_report_a_hook_gives_a_class_...` fails. So
   the sentences change.
3. Items 700 ("the collectors above a test are read from `listchain`") holds for the module and the file. The class and the
   directory are still asked of the test (`classify.py:245`, 264, 284, 336, 411, 503, 511, 586; `plugin.py:847`), so a test
   that answers `getparent` itself and stands in a class is in the group of its module, and a run that leaves it out passes
   (`projects/getparent-in-a-class/`, `-k "test_1 or test_2"`: 2 passed, as on 322bc21); one that a hook adds in a directory
   `api::v1` has the key `api`. No plugin is known that does so: a limit, and the sentence says "the module and the file that
   give the key of a group" (`plugin.py:847` asks the test for its file as well).
4. Architecture section 4 has no row for `pytest_deselected`, and the rows of the wrappers of `pytest_make_collect_report`
   (130) and `pytest_collection_modifyitems` (133) do not say that they note what pytest has the session collect itself
   (`own`). The assumption in line 41 on what pytest has the session collect has no line in item 9. It holds in
   both versions: the session collects at lines 837, 857, 883, 961, 1020 and 1023 of `_pytest/main.py` in 9.0.0, and at 852,
   872, 898, 1000, 1059 and 1062 in 9.2.0.
5. Architecture 223: "of which `-k` can leave one out" stands among the runs that pass, and the test asserts the error; "leaves
   a partial selection" fits no test. Architecture 215: "also where only one of these asks" ends with the error that the tests
   do not agree. Architecture 27: "recorded without a test" (pytest-doctestplus) has a test at 612.
6. Items 133 still has the assumption on `getparent(pytest.Module)` that item 28 found wrong, without a dated note; items 129
   ("knows a class of an earlier one only by its node id") as well.
7. Architecture 132 and `classify.py:74` leave out what the check collects where a hook gives a part of the group in the
   report of another collector of the file.
8. Smaller: CHANGELOG line 10 (the group of a test that a hook adds under a directory with `::` in its name changes too);
   `classify.py:30`, 237, 582; `plugin.py:508`, 527; architecture 39 (a class in no file around the module is not in the
   list); the histories in architecture 3 and items 3, which end on 2026-12-16; "about 115 lines ... 131 entries" in item 28
   and 114 and 132 in the hand-over. What is wrong at the lines of `classify.py` and `plugin.py`
   stands in `readers/docs.txt`, 8.

## H10. The tests and the list of the mutation check

**Rules whose breach no test notices** (exact changes in `readers/entries.txt`, A; each project there shows what a user sees):

| Place | Change | Rule |
| --- | --- | --- |
| `plugin.py:642` | `first = collector` in `_in_the_run` | architecture 223: a file beside the module that has the session collect it and gives one of its tests leaves a partial selection. The test by module is there (7093), its twin by class is not |
| `plugin.py:612` | only the first of the nodes looked at (`nodes[:1]`) | architecture 40: "where something asks, the check collects each that has no report" |
| `plugin.py:613` | only the last collector told of (`[-1:]`) | the same |
| `plugin.py:819` | `_collector_of_file` without the line for a `pytest.File` | README line 43: with a directory that a plugin collects as a `pytest.File`, every run would be refused |
| `classify.py:704` | the keywords left out of the marker in the error of its form | the error for `wave_group(by="clas")` would show `wave_group()` |
| `plugin.py:1008` | the text of a worker that went down with no test running | no test has the text |
| `plugin.py:1106` | an empty line before the plan with `-q` as well | only a comment of a test has it |

The reviewer ran the whole suite against a copy with all of these at once: 1,775 passed.

And one that only chance notices: `scheduler.py:167`, the first verdict given after the first tests are sent (architecture 64:
"the verdict for the first wave before assignment starts"). A worker can then ask before the verdict is there: in one run of the
whole suite under load, 41 tests failed so. A test has to fix the order, as by looking for the verdict
where the controller sends the first tests.

**Entries that die for another reason than their rule.** They would be "killed" in the full check and say nothing of what
their name says. For each a change that breaks the rule alone is known, and tests notice all that were tried:

| Entry | What it breaks instead | In its place |
| --- | --- | --- |
| 83, children of the first report kept | the whole check, since `pytest_collectstart` puts an empty list there first | `self._children.get(id(collector)) or list(children)` |
| 665, another object of a selected test counts as left out | every selected test counts as left out | `if test in chosen: continue` |
| 538, kind of the group dropped | every group has the kind "x" | only a group named like a module gets the kind "module" |
| 380, groups of one key taken for one in the plan | the title of every group | `next((other for other in tests if other.key == group.key), group)` |
| 181, a class that its module does not list | the rule of 250 and 251 too (`all()` of nothing) | `bool(given) and all(...)` |
| 417, controller does not look at what the workers found | an assertion in every parallel run | its rule has 509: out, or a name that says so |
| 27, a verdict of the wave before | the first wave has no verdict at all | `max(index - 1, 0)` |
| 480, a verdict of the wave after | the same | out: with the first wave left right it is entry 477 (no verdict for a later wave) or 479 (a wrong one) |
| 14, 482, reports of a stopping group not counted for its wave | the failures of all groups of the wave | take back those of that group alone |
| 15, 483 | the rule is another since 504b70f: only the name is wrong | the names |

**Rules that tests notice and no entry breaks**: fifteen lines in `readers/entries.txt`, C, with sixteen places, since the line
of `classify.py:202` and 225 has two. Among them "the closest marker wins"
(README line 23) at all of its four places, the order of the tests within a group, and `isinstance(collector, pytest.Session)`
in the wrapper of `pytest_make_collect_report`.

The rest of the 928 entries: names, comments and changes agree, each ran once in a small project, and none ends a sequential
run with a crash.

## H11. The jobs of CI on Windows come to their time limit

`.github/workflows/tests.yml` ends a job after 20 minutes (`timeout-minutes: 20`), and the suite takes 3.5 times as long as at
322bc21.

* As CI runs it (`python -m pytest`, one process, bytecode on), on the PC: 322bc21 592 passed in 148 s, bb9cd80 1,775 passed
  in 519 s.
* In the run of CI on 322bc21 (49720336419) the step "Run the tests" took 131 to 218 s on Linux and 226, 320 and 333 s on
  Windows; in the seven runs before it, 170 to 314 s on Windows. So about 13 to 19 minutes are to be expected there, and the
  job has its installation besides.
* None of the tests that are new since 322bc21 (1,183 more than there, 1,212 by their node ids) has run on Windows.
* To do: `timeout-minutes: 60` for the jobs of `tests.yml`; the comment there; section 6 of the plan (lines 178 and 191 say 20
  minutes); a note in open item 13. The limit is there for a run that hangs, and a run that hangs is still ended. The suite
  goes on running in one process in CI. Rejected: `-n 4` in CI, which is not what a user's first run is, and which would hide
  what one process shows (H1).
* The first run of CI on the new commits shows what Windows makes of the new tests. The sooner it runs, the better.
