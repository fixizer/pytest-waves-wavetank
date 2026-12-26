# Hand-over before the long runs: the round after the full check of 322bc21

2026-12-26, for you and the reviewer; it follows `blocks/322bc21-after-check-handover.txt` (wave tank 4adcca9). Paths without a leading `/` are below `/root/pytest-waves-check/r6/`, and the commands are run there. "D3" is the fifth commit of the round, `bb9cd80`. Lines of the design documents are those of 322bc21 where nothing else is said. "Error" alone is exit code 4 with the error of a partial selection.

## 1. In short

- The round is five local commits on 322bc21. Nothing is pushed, main is untouched (903aef4), and nothing of mine runs any more.
- D3 passes everything that ran on it: the 928 entries of the mutation list in a sweep, random projects with new seeds, 25 plugins for real, and 6.1 on a clone: six whole runs of the suite with 1,775 passed each, none skipped.
- Not run: 6.2, 6.3, the figures of 3.4, the commit of the documents, CI, the full check.
- To decide: seven changes that are made (points 1 to 6 and 16), three that I propose (7, 8 and 9), two sentences of the README (11), and two cases that are only to be recorded (10 and 12).
- D3 is not the commit that I first made (`fe53a1c`, never pushed). In the last hours I found two errors in it with real plugins, sybil and pytest-pyspec, and put both right (section 2).

| Point | What | Now | I recommend | Price: runs that pass on 0.2.1 or 322bc21 and end with an error |
| --- | --- | --- | --- | --- |
| 3 and 4c | tests of a module or a class that a hook or a collector of a project gives outside of it; what no report lists is collected | made | keep, no further rule, record the rest as limits. The simplest rule instead (114 lines and 132 entries less) if you weigh the code more | 150 runs of 71 made-up projects, of which 32 have every test; no plugin known |
| 7 | schemathesis and anyio: a failure does not block the next wave, and every run with `-n` ends with an internal error | not made; since 0.1.0 | fix it before the full check: two changes of about 15 lines each | sequential runs with anyio where a hook adds its marker |
| 1 and 2 | tests and collectors are told apart by the report that lists them; so `--nf` can be a partial selection | made | keep | `--nf` in a group with the keyword that has two tests with one node id; with cocotb's private plugin, the test that runs a bench whose class has the keyword |
| 4a, 4b | what asks: the keyword on a selected test always; a class without a report is not collected to find out | made | keep | selections with schemathesis that leave a test out; they pass on 322bc21 |
| 9 | two selected tests with one node id in two groups run in the wave of the last | not made; since 0.1.0 | a configuration error that names both groups | every run that selects two such tests |
| 8 | one report of pytest-rerunfailures has no `report.waves` | not made; not released | fix it: two lines | none |
| 6 | a file that a plugin collects inside another is a group of its own, as on 0.2.1 | made | keep | a file of data that a plugin collects in a module whose `pytestmark` has the keyword; no plugin known |
| 5 | a class whose markers cannot be read no longer ends the run with an internal error | made (`86f3cea`) | keep | none |
| 16 | a report that a wrapper of a conftest makes after `SystemExit` no longer ends the run with an internal error | made | keep | none |
| 11 | README lines 43 and 60: two sentences that a rare case contradicts | not made | change both | none |
| 10, 12 | a failure after a "rerun" report; a worker that goes down in `pytest_unconfigure` | nothing to change | leave; record 12 | none |
| 13 to 15 | the next full check on this PC | | section 6 | |

Point 3 with 4c is the one that weighs most; the others are small.

## 2. The commits and what ran on each (3.1)

On `stage-8-whole-group-selection`, as fixizer and without a trailer.

| Commit | What | Tests, entries | What ran on it |
| --- | --- | --- | --- |
| `504b70f` | four bugs (B1 to B4) and the 55 gaps | 797, 423 | only what ran on the next one, which changes scripts alone |
| `9bf4a23` | the check runs with `-n 4` and looks at each kill twice | 797, 423 | 6.1: six whole runs, 797 passed each. 6.3: every trial as plan section 6 says (`report/trials.md`). 6.2: 158 entries by name, all killed, 30 of them only in runs marked for the load |
| `aa11c70` | a second review of mine: four errors of the check, 66 more gaps | 964, 527 | 6.1: six whole runs, 964 passed each, and the 546 new tests under gw0 and gw1 (`outD/summary.txt`). Sweep: 527 of 527. 6.2: 101 entries by name, all killed, 8 of them only in marked runs |
| `86f3cea` | the last reviews of that state | 1005, 557 | sweep 557 of 557; the document scripts. No 6.1, 6.2 or 6.3 of its own. On this PC, with the first 15 new tests on it: six whole runs, 1020 passed each |
| `bb9cd80` | tests and collectors told apart by the report that lists them (points 1 to 4, 6, 16) | 1,775, 928 | below |

The runs on `504b70f` to `86f3cea` were on the old machine (aarch64), but for the last one named; all on D3 were on this PC.

**On D3** (all as item 2.2 asks, on the last form of the code):

| Check | Result |
| --- | --- |
| `tests/test_whole.py`, `test_files.py` and `test_node_ids.py` in the three environments | 1,319 passed each, none skipped |
| the sweep: each of the 928 entries with the tests that ought to notice it | all killed: 919 by the tests known for them, 7 by the three files, 2 by the whole suite (both new, for sybil) |
| the crash scan of the changed entries | the 10 changed since `fe53a1c`: each killed by a test of its rule, none by a crash. The 151 changed before them: killed; those that die by a crash alone say so in their names |
| random projects with new seeds, each run compared with a model of the rules | 6,000 projects, 41,820 runs: no difference |
| the commands that these runs name, each followed | 12,771: 8,837 run the whole group. 2,771 do not for two limits that item 28 records (a part of the group stands in another file; another group with the keyword is met). 1,163 do not in the ways of the table in section 3, or since a collector of the project fails. These projects are full of hooks; the shares are those of the series before |
| random projects over directories, copies of files, tests that a hook gives or adds | 500 projects over directories: no internal error, and three projects of a kind that is in section 3. Copies of files: 400 projects, 5,020 runs, in each of two environments: no difference from the model. Tests that a hook adds, or gives in the report of another module, against a run that names the same tests: 400 modules, each with both hooks, in two environments: 397 end the same, 3 differ by a limit that item 28 records (only a test that is not in the run asks). Two older generators: 240 projects, their 587 commands all right, 40 marks: 30 projects that fail without pytest-waves as well, 8 of a recorded limit (a hook gives the module another node id), 2 an error in my generator's model (the whole run has the test three times, the selection twice, so the error is right). The series with the seeds of the states before: 521 projects, 5,937 runs, 2,744 commands followed: no problem. |
| the commands compared with the state before | 1,000 projects, 1,836 commands before and after the change for pytest-pyspec: none differs. The same for the change for sybil |
| `tools/compile_all.py`, `tests/mutation_list.py`, the three document scripts | no complaint; each entry applies once |
| 25 plugins for real (below) | 672 pairs of runs end as on 322bc21 |
| **6.1 on a clone** (`cD3`, `outD3/summary.txt`) | The three document scripts pass. Six whole runs, 1,775 passed each, none skipped: pytest-xdist 3.9.0, pytest-xdist 3.8.0, and Python 3.11 with pytest 9.0.0, each with `-n 4` and alone. The 370 new test functions with `PYTEST_XDIST_WORKER` set to `gw0` and to `gw1`: 1,369 passed each. The clone is unchanged at the end |

**What did not run:** 6.2 on 86f3cea and D3 (on D3 it asks for 806 entries; 149 have a kill that still stands, so 657 are to run by name), 6.3 on aa11c70, 86f3cea and D3, the figures of 3.4, CI on any of the five, the full check.

**What changed in the code after the last of my reviews read it** (rev18 read `wsl/n6/tree59`), so nobody but me has read it:

- `_Collection._through` (new) and `_collect_in` (new), with the part of `collect_around` that calls it: which report says what tests a module or a class has.
- `_in_the_run` (new) with `own`, `tests`, `_came`, `_lister`, `_known`, the hook `pytest_deselected` and the wrapper around `pytest_collection_modifyitems`: what a project has the session collect counts only where the run has it.
- `other_directory`: the directory in the error goes by the file and by the path of the command; no crash where no path is around two directories.
- `in_another`: goes by the reports.
- `_path`, `_directory`: a str as the path of a collector no longer ends the run with an internal error.
- `_outermost` in `classify.py`: the file of a test is read from `listchain`, not asked of the test (sybil, below).
- `_Collection.name` in place of `found`, with `_names`, and the end of `_names` in `classify.py`: the names in the command are those in the reports (pytest-pyspec, below).
- In the tests, stronger cases for six entries that this code had made blind (below).

**What the checks of 2.2 found:** six entries of the list (none of them among the changed ones) that no test noticed any more, since the new code had taken over what they break. No code changed; six cases of `tests/test_whole.py` are stronger now, and each entry is killed for its rule. Only the sweep of the whole list finds such entries, so it should stay before every commit. The random series found no error of the code. Three times they flagged runs that were errors of my own model (two projects of r22, 37 of r26, one of r27), each looked at and corrected in the model.

**Two errors that real plugins showed** (both by the second exception of item 2.1: a plugin that is known, a small change):

- *sybil 10.2.0.* On `fe53a1c` every run with an example of sybil ended with an internal error; 0.2.1, 322bc21 and `86f3cea` run them. Its tests answer `getparent` themselves and know no file. The reviewer found it first: the project memory had a line on a block about it (wave tank 1f4d4e8). You have not passed that block on, so I took only the fact from there, tried it and put it right (two lines of code, one test, two entries). Its examples in a Python module are a file group now, as README line 60 says of such tests; on 322bc21 and 0.2.1 they were in the module's group, so a module that stops or has the keyword was the error that its tests do not agree.
- *pytest-pyspec 1.1.1* with `--pyspec` gives the classes other names at the end of the collection. Since `aa11c70` the error of a group by class named such a name (`pytest test_m.py::an Account`), which pytest does not find; 322bc21 was right. It was recorded as a limit with the words "no plugin that does so is known here" (six lines of code, one test, one entry).

My reviews had missed both because they worked with copies of plugins written from memory. So I read the source of 289 packages from PyPI for what they collect, where they put it and what they change of a test (`wsl/n6/plugscan`), and ran 25 of the plugins for real in small projects, with the keyword on the module and on a class and twelve selections each: 322bc21 and D3 end the same in all 672 pairs of runs, those of three projects without a plugin included (`wsl/n6/realplugs/sel.py`; 10 more plugins do not start with pytest 9.2). Two more plugins matter for the points below: a private one of cocotb (points 1, 2 and 6, and line 13 of the table) and pytest-alembic (its group gets another key; section 8).

## 3. The points to decide, the heaviest first (3.2)

The numbers are those of my draft: 1 to 6 and 16 are changes that are made, 7 to 12 are not. For all of them: `cd /root/pytest-waves-check/r6; python3 -B handover/points.py` with a letter runs the small projects behind a point again on 0.2.1, 322bc21 and D3 (`rev11/src-0.2.1`, `rev11/src-322bc21`, `cD3`), and shows each run with its exit code.

### Points 3 and 4c: what a hook or a collector of a project gives of a module or a class outside of it

**What D3 does.** Tests that a hook gives of a class or a module in the report of another collector are tests of it (3). A module or a class that no report lists is collected for the check where something asks for the keyword, unless what stands in its place says which tests it has (4c).

**Assumed until now** (item 21 of the open items list, on 322bc21):
- line 388: "So a group by class needs nothing more: its tests are directly in its class, which a node id of any of them expands." and "only those classes need collecting";
- decision 16, line 409: "In a module that is checked, pytest-waves collects every collector that appears in a report and whose node id has no report";
- decision 13, line 406: "in the class of a selected test in a group by class, when the closest `wave_group` marker of one of the tests directly in that class has the keyword".

All three take the report of a module or a class for the one place where its tests are. D3 changes the rules in architecture §2, lines 38 to 41 of D3, and has a note at each of these sentences. README line 43 already says of a test that a hook adds after the collection that it "is not seen when the selection leaves it out"; a test that a hook gives *during* the collection has no such sentence.

**Runs** (`python3 -B handover/points.py A`, projects A1 to A9; "error" is exit code 4 with the error of the partial selection):

| Project | 322bc21 | D3 |
| --- | --- | --- |
| a hook gives `test_a` of `checks.py` in the report of `test_n.py`, and the run does not collect `checks.py`; by module | passes without `test_b` | error |
| the same by class | error | error |
| the hook gives it through a collector that is the parent of the module that it makes; by module | passes without `test_b` | passes without `test_b` |
| **the same by class** | error | **passes without `test_b`** |
| a hook gives a test beside its class, `pytest test_m.py::TestK` | passes without it | error |
| a hook gives a test in place of its class, the whole run | error, though every test runs | passes |
| a module class of the project leaves one test out, the whole run, `-k` | passes; error | the same |
| a module class of the project sorts the tests into sections, `pytest test_m.py::fast` | passes without the other section | error |
| a hook adds one of the two tests of a module that the run does not collect | passes without the other | error |

0.2.1 does not have the keyword.

**Who reaches it.** No plugin that I know, and no use of pytest alone: it takes `pytest_pycollect_makeitem`, `pytest_collect_file`, `pytest_pycollect_makemodule` or `pytest_collection_modifyitems` in a conftest, or a collector of the project's own. Of the 289 packages that I read, only pytest-pyvista has a module that no report lists (`--doc_mode`), and that one is its own, which cannot have the keyword.

**What is still wrong on D3: the table of item 2.1.** 289 projects (the cases of the findings of rev17 and rev18, the 60 shapes of `f3.txt`, the 84 rows of `reach`, each by module and by class where it has both) with 1,878 runs. The measure is the reviewer's: a group has the tests that the whole run and a run of its file alone have with `--no-waves`. Wrong on D3: 242 runs of 92 projects; on 322bc21: 591 of 163. Right on 322bc21 and wrong on D3, **so made worse by this round: 80 runs of 45 projects** (bold below). Only line 13 comes from a plugin that I know, the private one of cocotb, and there 322bc21 gives the same. Section 10 has the commands.

| | A hook or a collector of a project ... | A run, and what D3 gives | It should | 322bc21 | Shapes: module / class | Word |
| --- | --- | --- | --- | --- | --- | --- |
| | **A run passes without a test of the group** | | | | | |
| 1 | gives a collector in the report of another file, or adds it at the end, and that collector makes the module with itself (or with that other file) as the parent and lists one of its two tests | the whole run passes | be the error | module: passes; **class: the error** | 10 / **20** | `the parent of the module` |
| 2 | has a module, or the class itself, run in two directories | `pytest backends/sqlite`, `pytest a/test_m.py` pass with one half | be the error | the same | 3 / 4 | `4-4`, `1-4` |
| 3 | makes a collector for a directory with a relative path | `pytest test_m.py` passes with 2 of 4; the command of other runs runs 2 of 4 | be the error; run 4 | the same | 1 / 1 | `4-5` |
| 4 | gives a module class of its own, which leaves a test out, in the report of another file or beside the file | the whole run passes | be the error | the same | 2 / 0 | `a module class of the project` |
| 5 | has a module class in a conftest that `--pyargs NAME` does not load | `pytest lib/checks.py` passes without a test; the command runs a part (module) or is refused by pytest (class) | be the error; run all | the same, but by class the first is the error | 1 / 3 | `--pyargs, class` |
| 6 | makes a collector with the node id of the module, and only a test in it asks | the whole run ends with "must agree"; the node id of a test that does not ask passes | pass; be the error | the same | 1 / 1 | `1-0 only` |
| | **A run that has every test is refused** | | | | | |
| 7 | gives a test of the file a second time in the report of a directory above it | `pytest a/test_m.py`, `pytest a`: the error; its command `pytest .` works | pass | **passes** | **2 / 2** | `5-0`, `2-3` |
| 8 | the same, where `python_files` does not match the file | the error, and no command runs all | pass by the file's path | **works in 8 of 10 runs** | **1 / 1** | `5-1` |
| 9 | adds, at the end of the collection, a collector of its own that makes the module and lists `test_1` | `pytest checks.py::test_2`: the error; its command works | pass | **passes** | **10 / 10** | `added at the end; its parent` |
| 10 | puts a collector that is no `pytest.File` in place of a module, or has the session collect the module, in no package | `--pyargs checks::test_1 lib/checks.py::test_2`, `--pyargs test_m`: the error; its command works | pass | **2 of 3 pass** | **2 / 1** | `1-2 --pyargs`, `looks at the module, --pyargs` |
| 11 | gives the tests of a file a second time in a class in no file | `pytest a.suite`, `-k a.suite`: the error; its command works | pass | **passes** | **0 / 1** | `6-1` |
| 12 | replaces `collect` of a module object | every run and the command: the error | pass | the same | 3 / 3 | `replaced` |
| 13 | makes the module inside another `pytest.Module` (as the private plugin of cocotb) | every run: the error of the keyword's place | pass | the same | 16 / 0 | `1-1`, `4-6`, `1-3` |
| | **The command in the error is wrong** | | | | | |
| 14 | runs a module against two backends with collectors that are no `pytest.Module` | `-k sqlite`: the error with `pytest checks.py`, which runs the module once, without the backends (exit 1) | name `pytest .` | passes without a test | 2 / 0 | `4-4` |
| 15 | gives the class itself in another directory | `pytest a/test_m.py::TestK` runs 2 of 4 | run all | the same | 0 / 1 | `1-4` |
| 16 | makes a module of a text file | `pytest smoke.txt::checks.py::TestK`: pytest refuses it | name a path that works | **works** | **0 / 1** | `text file` |
| 17 | gives a str as the path of a collector | `pytest test_m.py`: pytest refuses it | name a path that works | module: passes without a test; class: the same | 1 / 1 | `a str as` |

The runs of a line: `cd wsl/n6/table; python3 -B rows.py 'WORD'`. 13 projects are in two lines. In random projects over directories (1,000) a chain came up in three: where a hook gives parts of a module in the reports of several directories, the command of the first error ends with a second error, and the command of that one runs the whole group (`wsl/n6/dirs/chain.py`). Beside these 289 projects, 84 more with a str as the path (`strcases.py`): where a `pytest.File` has the node id and the name of the module, whole runs end with the error of two files with one node id (322bc21 the same), and 54 runs such as `pytest test_m.py` are refused where 322bc21 passes.

**Alternatives**, each tried in the same projects:

| Rule for what a hook gives outside, and for what no report lists | Wrong: runs / projects | of these, passes without a test | refuses a run that has every test | The rest: other errors and commands | Code against D3 |
| --- | --- | --- | --- | --- | --- |
| D3 | **242 / 92** | 78 / 45 | 57 / 44 | 107 | |
| *The simplest:* a module or a class has what the reports of its own collectors list; what a hook gives of it elsewhere counts only where it is selected, and what no report lists is not collected | 566 / 189 | 416 / 159 | 48 / 38 | 102 | 114 lines less (62 without docstrings and comments), 132 entries, 325 cases of the tests |
| the same, and every report counts, also that of what a project has the session collect | 770 / 205 | 267 / 120 | 147 / 88 | 356 | 159 lines less (87), 151 entries, 335 cases |
| what stands elsewhere never says which tests a module or a class has: it is always collected | 553 / 146 | 74 / 43 | 179 / 98 | 300 | about 25 lines less |
| what stands elsewhere always says it | 334 / 134 | 174 / 99 | 57 / 44 | 103 | about 25 lines less |
| the check of 322bc21 | 591 / 163 | 155 / 68 | 102 / 50 | 334 | |
| a rule for each line of the table | not tried | | | | more; every review has found new shapes in the newest code |

Against D3, the simplest rule is worse in 337 runs of 112 projects (nearly all pass in silence) and better in 13 runs of 6 (lines 7, 8, 10 and 11). Against 322bc21 it is worse in 154 runs and better in 179.

**Recommendation.** Keep the rule of D3, make no further rule for such shapes, and record the lines of the table as limits (open item 28 has them as undecided now). Of all rules that I tried it is wrong least often. Only one lets fewer selections pass in silence (74 runs against 78), and that one refuses three times as many runs that have every test (179 against 57). **The simplest rule is the one to take if you weigh the size of the code more than shapes that no known plugin makes.** It follows item 21 as it stands, so nothing of decisions 13 and 16 would change for points 3 and 4c; it takes out 114 lines, 132 entries (a seventh of the list, and so of every full check) and 325 of the 1,775 tests; and about three quarters of what it gets wrong (416 of 566 runs) are selections that pass without a test, which one clause in README line 43 covers.

Either way README line 43 needs that clause, since it promises more than any of these rules keeps. I have not written it, since the sentence is yours. For D3: "a test that a hook adds after pytest collected its module, **and some that a hook or a collector of a project gives outside of the report of their own module or class,** is not seen when the selection leaves it out". For the simplest rule: "... **or gives in the report of another collector,** ...".

*Price of D3:* in the 289 projects, 150 runs of 71 pass on 322bc21 and end with the error. 118 of them leave a test out, which is what the keyword is for; 32 runs of 29 projects have every test (lines 7 to 11). The other way round, 118 runs of 57 projects that are the error on 322bc21 pass on D3: 77 of them have every test, 41 lack one (line 1 by class, and one run of line 5). No released behaviour changes, since 0.2.1 has no keyword.

**Why the rest of the round does not rely on it.** Points 3 and 4c can be taken out alone. On a copy without them (`handover/slim.py`, `handover/var/r0s`), 325 of the 1,319 cases of the three test files fail, and each has a hook of a conftest that gives tests elsewhere; the projects of points 1, 2, 4a, 4b, 5, 6 and 16 end as on D3.

### Point 7: reports and tests with a node id that pytest-waves does not know (nothing changed yet)

**Assumed until now.** That a report of a test has the node id under which the test was collected, and that the tests at the end of the collection are those of the run. Architecture §2 (D3, line 61): "pytest reports a failed subtest at once, as a failed report with the node id of the test"; line 105: "Classification happens at the very end of collection (`pytest_collection_finish`)". README line 80: "Every report of a test has the attribute `report.waves`".

**Runs** (`python3 -B handover/points.py C`; waves main, later; the failing test is in main, another test in later). 0.2.1, 322bc21 and D3 give the same everywhere:

| Case | one process | `-n 2` | right would be |
| --- | --- | --- | --- |
| schemathesis 4.36.5, a schema from a fixture (`from_fixture`), the operation `/orders` fails (C1) | exit 1: 1 failed, 2 passed: **later runs although main failed** | **exit 3, INTERNALERROR KeyError** | exit 1, later is blocked |
| the same, every operation passes (C2) | exit 0 | **exit 3, INTERNALERROR KeyError** | exit 0 |
| anyio 4.16.0, a hook of a conftest adds the marker `anyio`, `test_install` fails (C3) | exit 1: 1 failed, 1 passed: **later runs** | **exit 3, INTERNALERROR KeyError** | later is blocked |
| a hook gives every report another node id, as to make "ü" in a parameter readable (C4) | exit 1: 1 failed, 1 passed: **later runs** | exit 3, an assertion of pytest-xdist | one process: later is blocked |

With `--no-waves`, schemathesis and anyio run with `-n 2` without an internal error. C4 does not: pytest-xdist itself does not take such a report (with `-n 2 --no-waves` the run ends with exit code 0 and "1 passed" though the test failed, and in 3 of 72 runs with the same assertion), so only its sequential run is ours.

**Who reaches it.** schemathesis 4.36.5: it runs each operation of a schema from a fixture as a subtest and gives the test the node id `test_api[GET /orders]` meanwhile. anyio since 4.13.0, which httpx and starlette bring with them: it puts `test_x[asyncio]` in place of `test_x` after pytest-waves has read the tests, but only where a hook adds the marker; with the marker in the test files or with `anyio_mode = auto` all is right.

**Alternatives.**
1. *Leave it and record a limit* in the README and in open item 28 (the simplest).
2. *A report with an unknown node id counts for the test that is running* (first change). Right in C1, C2 and in the sequential run of C4; C3 in one process stays wrong, and with `-n 2` it runs and blocks.
3. *The first change, and a configuration error for a test that came into the run after pytest-waves had read the tests* (second change). C3 is exit code 4 with the name of the test, in both ways of running.
4. *For anyio, give the new test the group of the one that it replaces.* Right with one backend; with two, pytest-xdist itself leaves tests out, with and without pytest-waves.

**Recommendation: 3**, before the full check, since it changes `src/`. A wave that does not block, and a crash of every parallel run, are what pytest-waves is there to prevent, and schemathesis reaches both with its documented use. The first change should not come without the second: with it alone, the crash of anyio with `-n` would become a run that is right only by chance. *Price:* sequential runs with anyio and a hook that adds the marker pass on 0.2.1 and 322bc21 and would end with exit code 4, until the marker is in the test files or `anyio_mode = auto` is set; the README's list of configuration errors and the CHANGELOG get a sentence each.

**Why the rest does not rely on it.** The check of `no_partial_selection` works on the tests at the end of the collection, before anyio replaces them, and reads no report of a test.

### Points 1 and 2: tests and collectors are told apart by the report that lists them, not by their node ids

**What D3 does.** Two tests or two collectors with one node id are two (1). So a run with pytest's `--nf`, which drops one of two tests with one node id, is a partial selection (2).

**Assumed until now.** Architecture §2 on 322bc21, line 38: "The node id decides, not the object" and "the tests of a group are known by their node ids"; line 35: "keeps the copy with its collector, not under its node id". Decision 16 (line 409): "every collector that appears in a report and whose node id has no report". README line 63: "pytest-waves tells tests and groups apart by their node ids", which stays true of the waves, the groups, the scheduler and the reports.

**Runs** (`python3 -B handover/points.py B`; the group asks for the keyword):

| Case | 322bc21 | D3 |
| --- | --- | --- |
| pytest-describe 3.2.0, two blocks whose docstrings have one first line (`describe_docstrings`), the first in another wave; the test beside them by its node id (B1) | exit 0, 1 passed: the test of the second block is left out in silence | exit 4: the two tests do not agree on the keyword |
| two cases of stacked `parametrize` decorators with one node id; `-m one` (B2) | error, names one of the two tests left out | error, names both |
| the same module with `--nf` (B3) | exit 0, 3 of 4 tests passed; `--nf --no-waves` also runs 3 | error that names the case that `--nf` drops |
| the doctest of the docstring of `test_login.py` and its function `test_login`; `--doctest-modules -m one` (B4) | exit 0, 1 passed | error |
| a hook has two directories collect one module, to run it against two backends; `-k sqlite` (B5) | exit 0, 2 of 4 passed | error; the command is `pytest .` |

**Who reaches it.** pytest alone (stacked `parametrize`; `--doctest-modules` with a function named after its module; `--nf`), pytest-describe, and the private plugin of cocotb 2.1.0, which collects the file of a test bench once more in a collector beside the test that runs it. B5 needs a hook.

**Alternatives.** (a) *Leave the node ids as on 322bc21 and record a limit* (the simplest): a partial selection passes in silence where two tests or collectors of a group share a node id. (b) *Point 1 for collectors only, not for tests*: B1 stays right, B2 to B4 as on 322bc21, and `--nf` passes. (c) *Do not count the test that `--nf` drops*: not possible without (b), since nothing tells the check why the test is missing.

**Recommendation: keep both.** The shapes are ordinary code, and a partial selection that passes in silence is what the keyword is there to stop. *Price:* in a group with the keyword that has two tests with one node id, every run with `--nf` is an error until an `ids=` gives them node ids of their own; on 322bc21 it passed with one test fewer. And with cocotb's plugin and the keyword on a class of the test bench, `pytest test_dut.py::test_runner` passes on 322bc21 and is an error on D3: it runs one of the two copies of the class (`bash wsl/n6/cocotb/look.sh p-class test_dut.py::test_runner`). No released behaviour changes.

**Why the rest does not rely on it.** On a copy that goes by node ids again (`handover/var/p1`), the projects of points 3, 4, 5, 6 and 16 end as on D3.

### Points 4a and 4b: what asks for the keyword where the report of the module or the class does not show it

**What D3 does.** The keyword on a selected test always counts, whatever report lists the test (4a). A class without a report is not collected to find out whether it asks (4b).

**Assumed until now.** Decision 13 (line 406): "the closest `wave_group` marker of one of the tests directly in that class has the keyword ...; that class is collected, so all those markers are known"; decision 14 (line 407): "for (i), a marker at a place of decision 3 ...; for (ii), the closest marker of a test directly in that class". Decision 13 also rejects "judging whether a group asks for the keyword by the markers of its selected tests": 4a adds these markers to what is read, it does not put them in place of it.

**Runs** (`python3 -B handover/points.py A`, projects A10 and A11):

| Case | 0.2.1 | 322bc21 | D3 |
| --- | --- | --- | --- |
| schemathesis 4.36.5, the keyword on two functions, `-k test_reads` (A10) | has no keyword | exit 0, 2 passed: the tests of the other function are left out in silence | error |
| a hook makes a class for a test that it adds; **no keyword anywhere** (A11) | exit 0, 2 passed | **exit 4 in every run**: "collected to find the tests of a group that allows no partial selection, and it failed to collect" | exit 0, 2 passed |

**Who reaches it.** 4a: schemathesis, which makes a collector of its own for each test function. 4b: only a hook of a project.

**Alternatives.** 4a: *leave it and record a limit*, the README would then have to say that the keyword does not work with schemathesis. 4b: *collect such a class to find out*, as on 322bc21; that breaks every run of a project that does not use the keyword and that passes on 0.2.1, against line 389 ("The check must stay opt-in").

**Recommendation: keep both.** *Price:* 4a: selections that pass on 322bc21 end with the error, none on 0.2.1. 4b: where only a test asks that is left out and that no report lists, the selection passes; the run of the whole group then ends with the error that its tests do not agree.

**Why the rest does not rely on it.** Each is one condition, in `_not_selected` and in `_class_asks`; no other point uses them.

### Point 9: two selected tests with one node id in two groups (nothing changed yet)

**Assumed until now.** That a node id names one test: README line 63 ("pytest-waves tells tests and groups apart by their node ids") excludes two files with one node id, not two tests. As it is since 0.1.0, both tests get the wave and the group of the one that comes last.

**Runs** (`python3 -B handover/points.py D`): with the waves setup, main, later, a doctest in the docstring of `test_login.py` (setup, by `waves_default`) that fails and the function `test_login` in later: on 0.2.1, 322bc21 and D3 "1 failed, 2 passed", exit 1. The failure in setup should block main and later; the doctest ran in later, after them.

**Who reaches it.** pytest alone (`--doctest-modules` with a function named after its module, where the two have different waves), and a hook that makes node ids of docstrings, for tests of two modules.

**Alternatives.** (a) *Leave it and record a limit* (the simplest; open item 28 has it as undecided). (b) *A configuration error that names the node id and the two groups*, as for two files with one node id (item 25). Nothing can tell the two tests apart in the run: the reports and pytest-xdist know a test by its node id alone.

**Recommendation: (b).** *Price:* a new error for users: every run that selects two such tests in two groups passes or fails for other reasons today, and would end with exit code 4 until one of them is renamed or gets the group of the other. Two tests with one node id in one group stay as they are. The README and the CHANGELOG get a sentence.

**Why the rest does not rely on it.** The check of `no_partial_selection` keeps the group beside each test and not under its node id (`selected` in `classify`), so it is right for both already.

### Point 8: one report without `report.waves` (nothing changed yet)

**Assumed until now.** README line 80: "Every report of a test has the attribute `report.waves`"; architecture §2, line 73 of D3: "every report of a test carries the attribute `waves`"; item 19 has an accepted limit for reports that a later wrapper makes anew.

**Runs** (`python3 -B handover/points.py E`): pytest-rerunfailures 16.7 with `--reruns 1 --rerun-except ValueError`, where the test fails, its own fixture raises ValueError in the teardown and the fixture of the module fails there too. On 322bc21 and D3 the teardown report has no `waves`; the failure counts all the same, and the later wave is blocked. 0.2.1 has no such attribute.

**Who reaches it.** pytest-rerunfailures 16.7, only where a fixture of a module, class or session fails in a teardown that the plugin had held back for a rerun that is then ruled out.

**Alternatives.** (a) *Record it beside the limit of item 19* (the simplest; README line 80 then says something that is not true in this case). (b) *Set the attribute once more where it is missing*, at the start of `pytest_runtest_logreport` in the process that ran the test.

**Recommendation: (b)**: two lines, tried in a copy, sequentially and with `-n 2`. *Price:* none for users. Item 19 is your decision, so I changed nothing.

**Why the rest does not rely on it.** Nothing of pytest-waves reads the attribute.

### Point 6: a file that a plugin collects inside another file is a group of its own

**What D3 does.** The key of a group by module is the id of the outermost `pytest.Module` *that has the path of the file*, so a module that a suite includes is a group of its own, as on 0.2.1. From `504b70f` to `86f3cea` its tests were in the group of the module around it. The places of the keyword stay literally those of decision 16.

**Assumed until now.** 1.4 of the block in force says both that the key of a module is the id of the `pytest.Module` with none above it and that every path without `::` keeps its key. For such a file the two exclude each other.

**Runs** (`ALSO=86f3cea=$PWD/rev11/src-86f3cea/src python3 -B handover/points.py F`): a suite that includes two modules, both stop on failure, the first fails: 0.2.1, 322bc21 and D3 "1 failed, 1 passed", 86f3cea "1 failed, 1 skipped" (the stop crossed the two files). One stops, all pass: 0.2.1, 322bc21 and D3 pass, 86f3cea exit 4 (a false disagreement).

**Who reaches it.** The private plugin of cocotb 2.1.0 (`-p cocotb_tools._pytest.plugin`; nothing turns it on by itself): a test with its marker `cocotb_runner` has the module that the marker names collected once more, inside its own file. With `stop_on_failure=True` in that module 0.2.1, 322bc21 and D3 pass and 86f3cea ends with the false disagreement (`bash wsl/n6/cocotb/look.sh p-inc`). With `no_partial_selection=True` there, every run with a test of that copy is the error of the keyword's place, on 322bc21 and D3 (`p-key`), and its text is odd: the keyword goes "in the module's pytestmark", where it is. pytest-alembic, sybil and the others that I read include no files.

**Alternatives.** (a) *The first sentence*: one group with the module around it, as from `504b70f` to `86f3cea` (the simplest rule; it changes what 0.2.1 does). (b) *The keyword counts at the places in the included file*, and that of the outer module is an error for its tests (tried); it would make the keyword usable in a test bench of cocotb that another file runs.

**Recommendation: keep it.** *Price:* a file of data that a plugin collects in a module is a file group now, so the keyword in the `pytestmark` of the module around it is an error there; on 322bc21 the whole run passed (0.2.1 has no keyword). Where one file includes another twice, the two copies count as one, so a run of one of them can be the error (a recorded limit).

**Why the rest does not rely on it.** It is one condition in `_outermost`; on a copy without it (`handover/var/p6`) the projects of points 3 and 4 end as on D3.

### Point 5: a class whose markers cannot be read (since `86f3cea`)

**What it does.** Where the object of a class cannot be read or its `pytestmark` is not a marker, as `pytestmark = "slow"`, the class counts with the markers that its node has, and the run goes on as without pytest-waves.

**Assumed until now.** Line 389: "a class at module level shows the markers written on it once its object is read (an attribute of the imported module; no hook runs)"; that reading can fail.

**Runs** (`python3 -B handover/points.py G`; `pytest test_m.py::test_a`, the class is not selected): with the keyword on `test_a`, 322bc21 and D3 end with exit code 4, "failed to collect: TypeError ...", since the class is collected for the check. **Without the keyword anywhere, 322bc21 ends with exit code 3, an internal error**; 0.2.1 and D3 pass, as `--no-waves` does.

**Who reaches it.** A mistake in a test file, in pytest alone.

**Alternatives.** (a) *Leave the internal error and record it* (the simplest). (b) *A configuration error that names the class*: it would end runs that pass on 0.2.1 and with `--no-waves`.

**Recommendation: keep it.** *Price:* none: no run that passed ends with an error.

**Why the rest does not rely on it.** It is one `try` in `_module_asks`.

### Point 16 (new, item 1.2): a report that a wrapper of a conftest makes after `SystemExit`

**What D3 does.** A collector counts as one that has reported, without children, from the start of its collection (`pytest_collectstart`).

**Assumed until now.** Decision 16: "every collector that appears in a report and whose node id has no report"; decision 4 (a collector that fails to collect is a configuration error). That pytest-waves sees every report was taken for granted: pytest makes none where the collection ends with `SystemExit`, and a wrapper outside that of pytest-waves can make one.

**Runs** (`python3 -B handover/points.py H`): a conftest whose wrapper makes a skipped report of such a class, in a group with the keyword. 322bc21: exit 3, INTERNALERROR KeyError. D3: 1 passed, 1 skipped, as with `--no-waves`.

**Who reaches it.** No plugin that I know: of the 289 packages only pytest-testmon has a wrapper of `pytest_make_collect_report`, and it only reads.

**Alternatives.** (a) *Leave the internal error and record it as a limit* (the simplest: nine lines less). (b) As it is.

**Recommendation: keep it.** It is small, and an internal error is the worst end of a run. *Price:* none.

**Why the rest does not rely on it.** It is a hook of its own; without it only this case changes.

### Point 11: sentences that a rare case contradicts (nothing changed yet)

1. README line 60: "A test that another plugin collects with a collector of its own that is not a module ... is grouped by its file". Not so for a collector *inside* a module, such as a block of pytest-describe or the collector of schemathesis: its tests are in the group of the module, since 0.1.0 (`python3 -B handover/points.py I`, I2, on all versions). **I recommend** "with a collector of its own that is not a module and not inside one". No behaviour changes.
2. README line 43: the error names "how to run the whole group". Where `addopts` leaves a test out of every run, as `addopts = -m "not slow"` does, the command `pytest test_m.py` ends with the same error; `pytest -m "" test_m.py` runs the group (I1). Pytest alone reaches it, and such a default is common. **I recommend** to add "(where `addopts` or a hook leaves tests out, undo that as well)". The simplest alternative: leave it to open item 28, which records it as a limit.
3. **Leave** concept §7.1 and README line 63 ("by their node ids"): true of the waves, the groups, the scheduler and the reports; and concept §4.3 and README line 60 on `by="class"` for a class that a plugin makes in no module (no such plugin known).

Nothing relies on these sentences. *Price:* none.

### Point 10: a failure after a report with the outcome "rerun" in the same attempt (nothing to change)

**Assumed.** Your decision 7.1: only the last result of a test counts. A failure that comes *after* the "rerun" report of its attempt counts as implemented. pytest-rerunfailures 16.7 gives no such failure (it gives every later failed report of that attempt the outcome "rerun" as well), and I know no plugin that does, so there is no run to show. No test asserts it, since it is undecided. 0.2.1 counted every failure.

**Alternatives.** (a) *Leave it* (the simplest). (b) Nothing counts until the next start of the test: closer to the words of 7.1, but it hides the final failure with a plugin that runs a test again without a new start.

**Recommendation: (a)**, recorded as undecided in open item 28. *Price:* none. Nothing relies on it.

### Point 12: a worker that goes down in `pytest_unconfigure` (nothing to change)

**Assumed.** Architecture §3, line 93 of D3, of a worker that goes down with an error and has no crash item: "In that case, one failed collection report is issued for that worker, so that the run fails." **Runs** (`python3 -B handover/points.py K`): a conftest that ends worker gw0 with `os._exit(9)` in `pytest_unconfigure`: "2 passed", exit code 0 on 0.2.1, 322bc21 and D3, and with `--no-waves`: pytest-xdist has already heard that the worker finished, and nothing of pytest-waves runs any more. I know no plugin that does this.

**Alternatives.** (a) *A sentence in open item 28 as a limit*, without a test. (b) Nothing at all. **I recommend (a).** *Price:* none. Nothing relies on it.

## 4. What goes if you decide against a change that is already made (3.3)

Tests: the cases of the three test files (1,319 of the 1,775) that fail on a copy of D3 in which only this change is switched off (`handover/variants.py`, `handover/var-NAME.txt`); they would go or be turned round. Entries: those of the list of 928 that change the functions named. Lines: all, with docstrings and comments.

| Point | What goes in `src/` | Lines | Cases | Entries |
| --- | --- | --- | --- | --- |
| 3 with 4c (tests that a hook gives elsewhere; what no report lists is collected) | `_Collection._through`, `_with_given`, `_collect_in`, `apart`; `_in_file`, `_typed`; the parts of `add`, `collect_around`, `children` and `_not_selected` that use them | 114 (62 of code) | 325 | 132 |
| 1 (told apart by the report that lists them) | `_label`, the number in `_place` and in `add`; `_not_selected` compares node ids. Point 2 goes with it | about 25 | 171 | about 45 |
| 2 (`--nf` can be a partial selection) | no code of its own: the end of `_not_selected`, which would let a test go whose node id a selected one has | about 10 | 139 | about 20 |
| 4a (the keyword on a selected test always asks) | the parameter `asking` of `_not_selected` and its two conditions, one line in `classify` | about 6 | 23 | about 10 |
| 4b (a class without a report is not collected to find out) | one condition in `_class_asks` | 1 | 4 | 1 or 2 |
| 6 (a file inside another is a group of its own) | the condition on the path in `_outermost`; `_path`; the words on such a file in `_child` and `_at_place` | about 15 | 16 | about 12 |
| 5 (a class whose markers cannot be read; in `86f3cea`) | the `try` in `_module_asks` | 4 | 10 | about 8 |
| 16 (a report after `SystemExit`) | the hook `pytest_collectstart` | 9 | 12 | 4 |

**Each can be taken out alone**, but that 2 goes with 1. After any of them, the checks of item 2.2 and 6.1 run again (about two hours), and architecture §2 and §6, item 28 and the CHANGELOG lose the sentences on it.

**The simplest rule in place of points 3 and 4c.** In `src/`: what the first line names goes, and one helper of ten lines comes (`_of_files`: a module or a class of a copy of the file in another file does not count). Tried in a copy, whole (`handover/slim.py`, `handover/var/r0s`). What it gets wrong stands in section 3: 566 runs of 189 of the 289 projects against 242 of 92, and 416 of them pass without a test of the group. It has one shape in nearly all of them: a hook or a collector of the project gives a test of a module or a class in the report of another collector, and the run leaves another test of that module or class out. The other 150 are runs refused with every test (48) and wrong commands or other errors (102). With every report counted as well, 159 lines (87 of code) and 151 entries go, 335 cases fail, and runs that have every test are refused more often (147).

## 5. What the proposed changes touch (3.4)

| Point | `src/` | Entries | Tests |
| --- | --- | --- | --- |
| 7, first change (about 15 lines) | `plugin.py`: `_Run.__init__`, `pytest_runtest_logstart`, `pytest_runtest_makereport`, `pytest_runtest_logreport`, a new helper that names the test that runs; `scheduler.py`: `add_report`; `state.py`: `Failures.add` | new: about six (each place where the running test is taken, in both ways of running). To look at again: the 14 of `Failures.add`, 6 of `add_report`, 5 of `pytest_runtest_logreport`, 4 of `pytest_runtest_makereport` and 2 of `pytest_runtest_logstart` | new: a plugin that gives a test another node id while its subtests run, as schemathesis does (fails, passes, in a group that stops, with a rerun, with a crash), sequentially and with `-n 2`; a hook that renames a report, sequentially |
| 7, second change (about 15 lines) | `classify.py`: a new function for the error; `plugin.py`: `pytest_runtestloop` (one process); `scheduler.py`: `add_start` | new: about four. To look at again: the 17 of `pytest_runtestloop`, 2 of `add_start` | new: a hook that puts a test in place of another after `pytest_collection_finish`, sequentially and with `-n 2`, also with `--no-waves` |
| 8 (two lines) | `plugin.py`: `_Run.pytest_runtest_logreport` | one new | one new, with a plugin that makes a report of its own as pytest-rerunfailures does, sequentially and with `-n 2` |
| 9 (about ten lines) | `classify.py`: `classify` and the text of the error | two or three new; to look at again: those of the loop over the selected tests in `classify` | new: a doctest and a function in two waves, in two groups of one wave, in one group (no error), two modules with one node id from a hook; README's list of configuration errors, CHANGELOG |
| 11 (no code) | none | none | none; README lines 43 and 60, CHANGELOG |
| 10, 12 (no code) | none | none | none; for 12 a sentence in open item 28 |

## 6. The next full check on this PC (3.5): what is measured so far, and what is not

Nothing here is new; no measurement was made for it since the block came.

**Point 13, the cores, `-n 4` and the limit of the load.** Measured:
- 32 numbers in Linux are virtual processors, which Windows places at each moment on its 16 cores, so no pair of numbers is known to share a core (`wsl/probe.py`). Up to 10 busy numbers in all, each runs at full speed; with 12 to 16, two now and then share a core and take 1.8 to 1.9 times as long.
- The whole suite with `-n 4`, three runs side by side on four numbers each, 1,020 tests: 188 to 194 s (`wsl/base/summary.txt`; the old machine: 317 to 329 s for 964 tests).
- One part of the narrowed check on cores 16, 18, 20 and 22 with `--nice -10`: every value of the state and of the samples is there, and `tests/mutation_records.py` reads it (`wsl/records/narrow-2.txt`). A part that began right after three suites had runs marked "DOES NOT COUNT: a load of 16 or more", as it should.
- The whole suite of D3, 1,775 tests, in 6.1, with seven other suites and the random series beside it at a load of 40 to 87: 701 to 877 s with `-n 4`, 2,264 to 2,881 s alone. All passed, but these times say nothing of a quiet machine.

Not measured: `-n 8` or more through the command of a part; whether a limit of 16 for the load is right for 32 numbers (it was chosen for eight cores); the time of an entry with its second look on this PC. The time limit of 20 s for one inner run was never reached in a run that counts.

**Point 14, parts side by side.** Measured: only that suites run side by side without a failure: three with `-n 4` (above), three environments with `-n 8` beside other runs at a load of 50 to 98 (this round, more than ten times), all passed. Not measured: two parts at once; their records would mark each other's runs by the load limit as it is now.

**Point 15, work of Windows.** Measured (`wsl/probe.py`, `wsl/winload.sh`): steal in `/proc/stat` is always 0, since the kernel is built without it; `/proc/pressure/cpu`, the load and the CPU time of a process show nothing either. The time of a fixed computation of 10 ms does: 8 busy threads of Windows 10.2 ms, 16: 10 to 18.7 ms (median 18), 32: 47 to 62 ms. A shutdown shows in `journalctl --list-boots` of WSL, not in the last start that Windows gives. `wsl/hostwatch.py` takes such a time every few seconds beside a part; it is written and was not used for a part. Not measured: how much work of Windows a run bears before a verdict changes, and what Windows Update does.

## 7. When the round would end from there (3.6), with the check as it runs now

From your decisions on. "PC" is time in which the machine works alone; with an entry of the check at 4 to 5 minutes (the suite of D3 with `-n 4` takes about 4.5 minutes on the quiet PC, reckoned from the reviewer's 240 s for 1,571 tests, and an entry took nine tenths of the suite on the old machine).

| Step | Time |
| --- | --- |
| the commits that follow from the decisions (7, 8, 9 and 11 as I recommend them, and the table as limits in item 28), with tests, entries and the checks of item 2.2 | 5 to 8 hours of mine |
| their review, and what it finds | the reviewer's |
| 6.1 on the last commit | PC, half an hour |
| 6.3, the trials, with nothing beside them | PC, about 2 hours |
| 6.2: 657 entries by name, those of the new commits besides, one part at a time | PC, **45 to 55 hours** |
| the figures of 3.4, the commit of the documents, push, CI, report | 2 to 3 hours |

So the round would end about three days after the review of the last commit, and two of them are 6.2. The full check after it has 928 entries and those of the new commits: 62 to 77 hours, one part at a time; with the simplest rule 132 entries and 9 to 11 hours less.

*What would shorten it most:* 6.2 runs by name what the full check runs again. If the full check follows on the same commit, it could stand in for 6.2; that saves two days. An entry that survives would then show only in the full check, though the sweep of the whole list before the commit has already found a killing test for each.

## 8. Found besides, not of this round

Nothing was changed for these. The first two are the same on 0.2.1, 322bc21 and D3.

- *pytest-sphinx 0.7.1 with `--doctest-modules`.* Its doctests stand in a `pytest.Module` of its own, which does not have the `pytestmark` of the module. So in a module whose `pytestmark` has `stop_on_failure=True` or `no_partial_selection=True` (which 0.2.1 does not have), every run ends with the error that the tests of the group do not agree. It stands in no document (`Q=-q bash wsl/n6/realplugs/look2.sh sphinx -p pytest_sphinx --doctest-modules --`).
- *pytest-robotframework 4.7.0.* `--waves-plan` runs the tests, since its `pytest_runtestloop` comes before ours (`tryfirst`). The waves hold.
- *pytest-alembic 0.13.2.* Its tests have node ids below `tests/conftest.py::pytest-alembic`. By your decision 3 of item 28 their group gets that key from `504b70f` on; on 0.2.1 and 322bc21 it was `tests/conftest.py`. The CHANGELOG has a sentence on plugins that give node ids of their own, which covers it.
- *Suggestions for the scripts of the check*, none of them done: `report/suggestions.md` (four; the first two would let `tests/mutation_list.py` refuse an entry whose change does not compile or changes nothing).

## 9. What I settled myself, and what I did differently (3.1)

The full report of the round, with the tables of the bugs and of the gaps, comes at its end as before; its pieces are in `report/`.

### Settled: the code up to `86f3cea`

- One object, `state.Failures`, keeps the failures that count for the waves, for the groups and for the crash item, in the worker and in the controller, so a "rerun" report is handled in one place.
- The error of the keyword's place names the class and the collector.
- The command in the error of a partial selection has "./" before a path that begins with "-" or "@", since pytest takes neither as a path (tried with 9.0.0 and 9.2.0). The block did not ask for it.
- The directory in the command stands between single quotation marks as it is. The command runs with the configuration that pytest finds from there (a limit, open item 28 and architecture §2).

### Settled: the check of `no_partial_selection` on `bb9cd80`

Section 3 has what is for you to decide; here is how it is made.

- *The place of a test or a collector* is the path of the directory whose report lists its file, and for each level below it the node id, the name and the number among those with both in the report; for a file its type in place of the name. The node id alone and the name alone were each tried, and each took two classes for one. The place is an attribute of the node: a dict lost it where a hook gives a node another id (pytest 9.0.0 hashes a node by it), and copies that `copy.copy` makes share the stash.
- *A collector that has begun* counts as one that has reported, without children (point 16). For two files with one node id (item 25, decision 1) a file counts only once pytest has made a report of it.
- *The check collects no directory.* What is around a selected test is collected until no report lists another such collector, and then the module or the class itself. In another file it collects only a class or a module of the group that a report lists. "The file" of a node is the outermost collector below the directories, a `pytest.File` or not; for the command only a `pytest.File` counts (recorded).
- *A copy of a file* that a plugin collects in another file counts only where a selected test of the group is in that other file, and says nothing of the file itself.
- *A selected test that no report lists*, as one that a hook puts in place of another, counts for one test with its node id. Two objects of one selected test, as with `--keep-duplicates`, that a report of the check lists anew count for one.
- *An object of a class without a report* counts with the last object of that class that reported.
- *What asks for the group of a module* is the module with its marker, and each test and each class directly in it, whatever report lists them. A `pytest.Module` that a plugin makes in the module does not ask by itself, since its marker can be that of a class around it.
- *What tells the tests of a module or a class without a report* is the report of a collector around it, of one with the node id of one of these (as a module class of a project that wraps the module pytest makes), of the one that the directory has in place of the file, or of one to which the reports come through such a one. It goes by the way of the reports, not by the parents of the tests; what a hook gives in the report of another file does not say it.
- *The command* names the collectors only where pytest finds every test of the group by them, and otherwise the path alone, with the note that the other tests there run as well. The path is that of the outermost file; the module's own only where the reports do not come to it from that file. A path that does not exist is never named. Where the report of another directory lists the module or the class, or that of a directory above lists a part of it, it is the directory around all of these reports. The names are those in the reports.
- *The error of a collector that fails for the check* has the last line of its text that is not indented, with what stands indented below it; the last line alone was, for pytest's own error for a `parametrize` with a wrong number of values, a value (`('bob',)`).
- *Limits recorded besides those of section 3:* a hook that adds a test of one file in the module of a test of another makes a run of the two an error or not by their order; the doctest of a module's docstring, selected, counts for a left-out test with its node id; of an exception with several lines the error has the last alone; the command for a directory can end with the error of another group of which a hook gives a part there; of two directories beside each other that each have a part of a group, a run of one passes, and a run that collects both checks the whole.

### Settled: tests and list

- Eleven entries beyond the 55 gaps for what the readers of the tests found on the way, two tests for a named group that has the module's key, and eight more entries from my own review.
- Two entries were written anew so that they do not crash: "next wave starts while the last test ..." and "by=class makes a group of each function outside a class". The change of classify-1-8 takes the key only, not the class as well, since that would break a second rule.
- One controller plugin in `tests/test_parallel.py` (`NoteTheEventsOfTheWorkers`) serves plugin-1-4 and the workers that go down.
- plugin-2-5: the README and the architecture document name `pytest_itemcollected` beside `pytest_collection_modifyitems`. plugin-2-3: item 6 says when the skips of one block or one stop do not fold into one line of `-rs`; the lines are pytest's, so nothing is changed.

### Settled: the mutation check

- The line `not again: NAME: failed with -n 4 and in no second look: a; b`, or `none`. `tests/mutation_records.py` says with each whether the line of its entry counts. When a second look gives no test result, the line names all first failures.
- What the workers import is seen by a plugin of the check in a run with `-n 4` that selects no test: it writes the file down in each worker. When one is wrong, the check shows the output of that run and the file of each worker.
- Each failing test counts once, however often the summary names it (failed, and with an error in its teardown).
- `part_trials.py` has the commands `ways` and `elsewhere` for the new trial (z).
- `tests/mutation_records.py`, F1: more than one state after reads as none, as before; a state after that shows a tree that is not clean is named also in a run without a state before.
- The docstring of `tests/mutation_part.py` names no minutes but points to plan section 6, so a new measurement does not change the script; it also says what happens after a kill of the script alone during the control.
- A commit was made for the trial "an earlier commit with the same syntax trees" of `tests/mutation_list.py`, since no pushed commit has them any more.

### Settled: the round

- "Entries whose killing tests this round changed" (6.2) I read as those whose listed failing tests are all tests that this round changed: 46 on `9bf4a23`, which ran by name with the 100 new and the 59 changed ones.
- The commits: behaviour with tests and list, the scripts, two that take in reviews, D3, and then that of the documents. The trials (6.3) ran on `9bf4a23`; of the scripts of the check, only a docstring of `tests/mutation_records.py` and the list have changed since.
- My own readers: seven went over the round before the first trials, five and then two more over `9bf4a23` (what they found is `aa11c70`), three rounds over that (`86f3cea`), and twelve rounds over D3 (rev7 to rev18, two to six readers each, from rev10 on with a skeptic for most; 301 findings, most of them low). The last two rounds tried most: rev17 and rev18 ran more than 2,000 small projects and 6,000 random selections with hooks of every kind, and 78 changes of the code to see whether a test notices. They checked describe, rerunfailures, schemathesis, anyio and hypothesis for real, but about 50 other plugins only as copies written from memory, which is why they missed sybil and pytest-pyspec. The skeptic of the last code reader did not run (a usage limit), so its seven findings have only my own check.
- What the second review found, which `aa11c70` takes in: four errors of the check of `no_partial_selection` (B3 was closed for one collection of the session only; the command was wrong for three kinds of collectors; a class that a plugin makes in no file ended in an internal error, a fault of `504b70f`; a report without a text gave the text "None"), and 66 changes that break a rule of the documents without a crash and that all 797 tests passed. Each has a test now, and an entry but for two.
- Two statements of the documents were wrong and are corrected in open item 28 and architecture §2: pytest-describe does collect a class inside its blocks, if it is a `unittest.TestCase` or has `__test__ = True`; and pytest can find another configuration for the command of the error than that of the run.
- The random generators of my readers and three of my own ran again with new seeds on the last form of the code (section 2).
- The new open item has the number 28; "What a verdict rests on" stands in plan section 6 after "The record of a part".

### Done differently from the block in force

- 1.4, "For every path without '::' the keys stay the same": it holds but for plugins that give node ids of their own, since the key is now the id of the collector. (1) A file collector whose node id is not the path of its file has that as its key: pytest-alembic is one (section 8). (2) `pytest.Module` collectors that a plugin makes inside its own `pytest.File` are a group each, where the file was one. (3) Where a hook gives the tests node ids with other paths (`item._nodeid`, with pytest 9.0.0 only), the tests of a module are the one group of their module. I know no plugin that does (2) or (3); pytest-pspec sets node ids as well, but keeps the path. The CHANGELOG, architecture §2, item 23 (decision 1) and item 28 say so. The alternative for (2), the outermost `pytest.File` as the key of both kinds, would give describe blocks and doctests the same key as now; I left the block's rule.
- 1.5: also "-" and "@" at the beginning of a path (above).
- 3.5 and the last round: the three `output` cases of trial (s) had not run in the round of 322bc21, although my report of that round said that (s) had. The review of 322bc21 ran them (8.61, 0.59 and 1.09 ms); they ran in this round on `9bf4a23`.
- 4.4: the record in architecture §7 says what did not run on 322bc21: those three cases, and in the first pass the injected cases of (v) and (w), which did not start ("Permission denied") and ran again on the same commit.
- 6: in this order: trials, 6.1, 6.2, documents, push. The hand-over now stands before 6.2.

## 10. The commands

All from `/root/pytest-waves-check/r6`, with `python3 -B`, in the environments there: `env390` (Python 3.15.2, pytest 9.2.0, pytest-xdist 3.9.0), `env380` (the same with pytest-xdist 3.8.0), `env311` (Python 3.11.15, pytest 9.0.0, pytest-xdist 3.8.0). The sources: `rev11/src-0.2.1`, `rev11/src-322bc21`, `rev11/src-86f3cea`, and `cD3`, a clone of the branch at D3.

| What | Command |
| --- | --- |
| the runs behind a point | `python3 -B handover/points.py A` (3, 4a, 4b, 4c), `B` (1, 2), `C` (7), `D` (9), `E` (8), `F` (6), `G` (5), `H` (16), `I` (11), `K` (12); without a letter all of them. `ALSO="NAME=PATH"` adds a state |
| the table of section 3 | `cd wsl/n6/table; JOBS=15 python3 -B tab.py out-D3.json now=$PWD/../../../cD3 322=$PWD/../../../rev11/src-322bc21 -- findings.py f3cases.py reachcases.py`, then `python3 -B rulesum.py out-D3.json` for the sums and `python3 -B rows.py 'WORD'` for the runs of a line |
| the other rules in the same projects | the same with further states `NAME=PATH` (whole paths): `r0`, `r00`, `v0`, `v1` and `p3run` in `handover/var`, in the order of the table of the rules |
| what fails without a change (section 4) | `python3 -B handover/variants.py cD3 DIR`, then `bash handover/var.sh NAME CORES`; the failing cases of each are in `handover/var-NAME.txt` |
| cocotb, sybil and the other plugins | `bash wsl/n6/cocotb/look.sh PROJECT [ARGUMENTS]` (projects `p`, `p-module`, `p-class`, `p-inc`, `p-key`, `p-two`), `bash wsl/n6/sybil/look2.sh PROJECT`, `python3 -B wsl/n6/realplugs/plan.py` and `sel.py` (all plugins), `wsl/n6/realplugs/look2.sh` (one) |
| 6.1 on a clone | `bash wsl/checks61p.sh cD3 DIR` |
| the checks of item 2.2 | `wsl/n6/check81.sh` has all of them with their arguments; its log is `wsl/n6/chk81/log.txt` |

What each step gave, with its time, is in `NOTES.md`.
