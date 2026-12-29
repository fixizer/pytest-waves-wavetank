# The review of 24ee0a0: the scripts for a full check on several machines, and three more places in the source

It belongs to `blocks/24ee0a0-machines-review.txt`, whose numbers it uses. Three readers read the commit: `m-machines` tests/mutation_machines.py,
`m-docs` the documents, the trials and the sweep, and `m-records` tests/mutation_records.py and tests/mutation_part.py. The places in the source
come from the last reader of the patch of the second block (`reviews/2026-12-27-2645f3e/readers/last-change.txt`, 1 to 3). The reviewer tried
each point once more and wrote the patch, but for that of section 3 and the cases and trials that go with it, which `m-records` wrote and the
reviewer read. Then `m-machines` followed the repaired script of the machines with its model once more, and at the end three fresh readers read the
patch with the sentences and this review: `a-source` the source, its tests and entries, `a-plan` the scripts, the trials and the plan, `a-block` the
block and this folder. The place of 1.2 with `os.path.join` and the lines that were cut in 2.1 are theirs. `a-last` read all of it once more and found that the
reviewer's repair of that place could lose a test as well, `a-final` read it again and found 1.4, and `a-guard` read guard.patch twice, the first and the last form but one, with the last changes of the rest. The reports are in `readers/`; "M", "D",
"P" and the like there are folders of the readers that are not published.

"Before" is 24ee0a0; "patch" is 24ee0a0 with `second.patch` of `reviews/2026-12-27-2645f3e/` and with `third.patch`. Python 3.15.2, pytest 9.2.0
and pytest-xdist 3.9.0 where nothing else is said, Linux 6.18. A false machine is that of docs/design/machines_trials.py. No real board was
used.

## 1: what stands in the place of a function or a class

`projects/` has six small ones. A fixture of the session or of a module replaces a function with `mock.patch`.

| project | 0.1.0 | 0.2.0, 0.2.1 | before | patch |
|---|---|---|---|---|
| `skipmock`: `pytest.skip`, and the first wave fails; one process and `-n 1` | the two tests of the blocked wave run and pass | the same | the same | both are skipped |
| the same, `-n 2` (the worker that gets them has run no test before) | both are skipped | the same | the same | the same |
| `stopmock`: `pytest.skip`, and the first test of a group that stops fails; one process, `-n 1` and `-n 2` | (no such groups) | the two tests after it run and pass | the same | both are skipped |
| `readmock`: `pathlib.Path.read_text`; `-n 2` | exit 3, an internal error | the same | the same | 4 passed |
| the same, `-n 1` | exit 1: two errors, JSONDecodeError, and one test skipped | the same | the same | 4 passed |
| `openmock`: `pathlib.Path.open`; `-n 2`, `-n 1` | as `readmock` | the same | the same | 4 passed |
| `loads`: `json.loads`; `-n 1` and `-n 2` | exit 0: 2 passed, 2 skipped, "wave 'setup' is blocked: wave <MagicMock ...> failed" | the same | exit 1: two errors | 4 passed |
| `joinmock`: `os.path.join`, and the second test of the first wave fails; Python 3.12 and 3.15, `-n 2` | exit 0: 2 passed, and nothing of the test that fails | the same | the same | exit 1: 1 failed, 1 passed, 1 skipped |
| the same, `-n 1` | exit 1: 1 passed, 1 skipped, 1 error | the same | the same | as with `-n 2` |

In one process the last four are right everywhere, since no file is read there, and so is `joinmock` with Python 3.11, whose `Path` joins its parts at once.

Why `joinmock` passes: since Python 3.12 a `Path` of several parts keeps them and joins them, with `os.path.join`, when it is used. `open` then gets the path
that the mock gives, no file is there, and the worker takes the verdict for one that is not written. `leave_out` drops the last test that a worker was released
without a verdict, since it then takes the run for one that is being stopped, and does not report it; any other test gets the error for a missing verdict. The
reader's repair put the path together with `os.sep` when it is read; with `os.sep` or `os.name` replaced, for which 24ee0a0 is right, that one loses
the test (tried). The first form of the reviewer's kept the directory as text, joined with the `os.path.join` that was there when the channel was made: the
last reader found that it lost a failing test where a conftest had replaced that function until the session starts, for which 24ee0a0 is right as well. The patch has
the functions from the import of the module, and text for all paths, also where the files are written:

What a conftest replaces for a while, with a project of two waves whose last test fails (`changes/conftest-loop.py`, `changes/conftest-collection.py`; Python 3.15, and 3.11
where it differs). In the first five rows it is replaced in the controller while the tests run, with `-n 1` where nothing else is said; in the last two in the workers while
they collect, with `-n 2` and a second wave that needs the first one to have run:

| what is replaced | without pytest-waves | 0.2.1, before | patch |
|---|---|---|---|
| `os.replace`, `-n 2` | 1 failed, 1 passed | exit 0, "no tests ran" (0.1.0 and 0.2.0 as well) | 1 failed, 1 passed |
| the same, `-n 1` | 1 failed, 1 passed | exit 1, "1 error"; nothing of the test that fails | 1 failed, 1 passed |
| `os.path.join` | 1 failed, 1 passed | exit 3 (3.11: as without) | 1 failed, 1 passed |
| `Path.write_text`, `PurePath.with_name` or `io.open` | 1 failed, 1 passed | exit 3 | 1 failed, 1 passed |
| `os.name`, `os.sep`, `open` or `Path.replace` | 1 failed, 1 passed | the same | the same |
| `os.path.join` in the workers | the test of the second wave runs too early and fails | exit 3 (3.11: 2 passed) | 2 passed |
| `os.replace`, `Path.write_text`, `PurePath.with_name` or `json.dumps` in the workers | the same | exit 3 | 2 passed |

The search (`changes/names.py`): the names of 285 functions, classes and values of Python and pytest, each replaced in turn in ten ways: by a fixture of a module, by the first test file or by a
conftest at its import, and by a conftest for one of seven times, between its import, `pytest_configure`, `pytest_sessionstart`, the end of the collection, the start of the
run loop and its end. A project with a wave that is blocked and a group that stops, in one process and with `-n 1`, and one whose tests all pass, with `-n 1`; Python 3.15 and 3.11. Of these 17,100
runs pytest itself does not survive 1,785. With the patch no other passes that must not, and none is wrong that is right with 24ee0a0. 121 are wrong:

| what is replaced | when | with the patch | 0.2.1 |
|---|---|---|---|
| `tempfile.mkdtemp` | while pytest starts | `-n`: exit 3 | the same |
| `JSONEncoder.encode` | from the start or the collection on, or while the tests run | `-n`: exit 3 | the same |
| `JSONDecoder.raw_decode`, `JSONDecoder.decode` | the same | `-n`: exit 3 or 4; from the first test file on, all tests get an error | exit 3; from the first test file on the same, or (`decode`) all tests are skipped, exit 0; and by the fixture, for which the patch is right, an error or (`decode`) two tests skipped, exit 0 |
| `_pytest.outcomes.Skipped` | by a fixture, or longer | a test that is to be skipped gets an error, as with `pytest.skip` in a test | the same |
| `sorted` | from the first test file on | `-n`: exit 3 | the same |
| `id` | by a fixture | one test of a stopped group runs | right |
| `id` | from the collection on, or while the tests run | exit 3 or 4 | right, and exit 3 with Python 3.11 where it is replaced earlier |
| `PurePath.relative_to` | while pytest collects | in one process: exit 4, a configuration error that is none | right |

Nobody is known to replace one of the last two. And 34 other replacements of `a-last`, such as `ntpath.join` for `os.path.join`, `ntpath` for `os.path` or a method of
`Path`, by a fixture and by a conftest for three times, with `-n 1` and `-n 2`: no run passes that must not, and none is wrong that is right with 24ee0a0.

Of the 31 cases of the fifteen new tests 22 fail with the source of 24ee0a0 and second.patch (19 with Python 3.11, where `Path` joins its parts at once). The other nine
hold a rule of the patch or of the second one: `open`, replaced where the files are read, where they are written and in every module, `os.name`, `os.path.join` until the
session starts, the three with a plugin that pytest loads before pytest-waves, and that a verdict that was not there is looked for again.

pyfakefs 6.3.2, whose fixtures put functions of its own in the place of `open`, `os` and `pathlib` for as long as they are set up: a project with
its `fs_class`, `fs_module` and `fs_session` and one that starts it by hand, with Python 3.11 and 3.15, 12 runs before and 12 with the patch, all as they should be. That
holds because its pytest plugin takes the false file system away between two tests; for a run without that plugin see 1.4.

1.4, the directory of the channel (`changes/vanish.py`). The last test of a worker is the one that fails. "Lost": neither run nor reported.

| what happens | without pytest-waves | 0.1.0, 0.2.1, before | patch |
|---|---|---|---|
| a test of the last wave empties the temporary directory, or removes `pytest-*` there; `-n 1` and `-n 2`; Python 3.11 and 3.15, as in all rows where no other is named | 1 failed, 1 passed | exit 0: 1 passed, one lost | as without it |
| the same after an earlier wave | 1 failed, 2 passed | exit 0: 2 passed, one lost | as without it |
| the same with two modules, `-n 2` | 1 failed, 3 passed | exit 0: 2 passed, two lost; or, where the workers come in another order, errors as with `-n 1` | as without it where the other worker has read the verdict by then, else 1.5 |
| the same, `-n 1` | 1 failed, 3 passed | exit 1: 1 passed, 2 errors, one lost | as without it |
| a wave follows | 1 failed, 2 passed | exit 3, FileNotFoundError where the controller writes the next verdict | the same end; the test that fails is reported |
| a fixture of the session empties it; one module | 1 failed, 2 passed | exit 1, one lost | as without it |
| the same, a module for each worker, `-n 2` | 1 failed, 2 passed | one or two lost, exit 1 or 0 | as with two modules, above |
| a fixture of a module changes the root of the process | 1 failed, 2 passed | exit 1: 2 passed, 1 error; `-n 1`: 1 passed, 1 skipped, 1 error | 1 failed, 1 passed, 1 skipped, as it has to be |
| `TMPDIR=.` and a fixture of a module that changes the current directory; Python 3.11, `-n 2` | 1 failed, 2 passed | exit 0: 2 passed, one lost | 1 failed, 1 passed, 1 skipped |
| the same, `-n 1` | 1 failed, 2 passed | exit 1: 1 passed, 1 skipped, 1 error | 1 failed, 1 passed, 1 skipped |
| the same, Python 3.15, whose `tempfile.mkdtemp` gives an absolute path | 1 failed, 2 passed | 1 failed, 1 passed, 1 skipped | the same |
| a fixture of a module starts pyfakefs, whose pytest plugin is not loaded; `-s` or `--capture=sys`; Python 3.11, `-n 2` | 1 failed, 2 passed | exit 0: 2 passed, one lost | 1 failed, 1 passed, 1 skipped |

pytest itself does not survive the last one with its usual capture, nor with Python 3.15 where one process runs both tests of the module: without pytest-waves the run ends with
errors or with exit code 3, and with `-n 2 --dist loadfile` and `-s` it passes and has lost the test. With the patch it ends with exit code 3 there; with 0.2.1 and
before it passes and has lost the test. One of these ends no more, though: with the usual capture, Python 3.15 and `-n 2` the worker runs the second test of the module now, pytest fails in
it with an internal error that does not reach the controller, and the worker ends its session by itself while the other one waits for the next wave. That is the
accepted limit of open item 27; before, the worker left that test out, and the run ended with exit code 1 and the error of the first one.

1.5, what is undecided: a worker finds no verdict for its last test, although nothing has stopped the run. Three causes.

The directory is gone by then (`changes/race.py`). Eight modules with one test each, the last of which fails, one wave, `-n 8`, and a fixture of the session that
removes `pytest-*` from the temporary directory, 160 runs each:

| | right | wrong, exit code 1 | passed, with a test lost |
|---|---|---|---|
| without pytest-waves | 160 | 0 | 0 |
| 0.2.1 | 99 | 53 | 8 |
| patch | 111 | 36 | 13 |
| patch and guard.patch | 26 | 134, each lost test named in an error | 0 |
| the same, measured once more on a quiet machine | 117 | 43, each lost test named in an error | 0 |

How many are wrong depends on how close the first tests of the workers begin. The last row but one was measured later than the first three, beside other work of the machine, and more
are wrong then; with an earlier form of guard.patch, measured beside the third row, it was 104, 56 and 0.

A conftest gives the scheduler (`changes/sched.py`), with a `pytest_xdist_make_scheduler` that is `tryfirst` or a wrapper. Two waves, and one test in the second one fails; the
same with each of three schedulers of pytest-xdist:

| | 0.1.0, 0.2.0, 0.2.1 | before, patch | patch and guard.patch |
|---|---|---|---|
| two tests, `-n 2` | exit 0, "no tests ran" | the same | 2 errors, which name both |
| two tests, `-n 1` | `tryfirst`: 1 error, and one lost; a wrapper: exit 3, an AttributeError | 1 error, and one lost | 2 errors |
| four tests, `-n 1` or `-n 2` | `tryfirst`: an error for each that has a next item, and the last one of each worker lost; a wrapper: exit 3 | as `tryfirst` in the releases | 4 errors |

With neither, pytest-waves is asked first, since it registers its part for the controller in `pytest_configure`, and all is right. None of the plugins installed here for the reviews gives a
scheduler, and none shuts down a worker.

A conftest shuts down, with `node.shutdown()`, the one worker that waits, once the test of the first wave runs in the other (`changes/alone.py`; `-n 2`; each test of the second wave fails):

| tests of the second wave | without pytest-waves | 0.1.0 to 0.2.1, before, patch | patch and guard.patch |
|---|---|---|---|
| one | 1 failed, 1 passed | exit 0: 1 passed, one lost | 1 passed, 1 error, which names it |
| three, each in a module of its own | 3 failed, 1 passed | exit 1: 2 failed, 1 passed, one lost | 2 failed, 1 passed, 1 error |
| three in one module, or in each of three (`a-guard`) | right | exit 3, "Unexpectedly no active workers available" | the same |

In the last row the worker had the first test of a group, and nothing sends the others to another worker. Where it runs a test of the first wave and has more of that group to get, the run does not
end. Both are the limit of item 27, and no such run passes.

guard.patch does not ask the scheduler whether the wave of such a test has its verdict. Two earlier forms did. The first one asked when the worker ended and missed both rows of the last table; the second kept
the test until its wave had the verdict and missed the first row, since the scheduler gives none once every worker that is left has been told to end. What tells a stopped run from another one is
how pytest-xdist ends its loop: with an exception where it has stopped the run, and else normally, also after the crash of a worker, which has an error of its own. Only with the scheduler of a conftest a
worker can crash, in its `pytest_sessionfinish` for example, and nothing reports it. The run then passed with the last form but one, so in this one the errors come as well where nothing else has failed; the test
of the worker that crashed is not named, since its output is gone, and where each worker that has left out a test crashes so, as with one test and `-n 1`, such a run still passes (`a-guard`). With pytest-cov 7.1.0 and `--no-cov-on-fail` no report of the coverage is printed for a
run with a lost test, as it has to be; it is where the errors come after the hook of pytest-cov.

`a-guard` tried the last form but one, and the repair, against a false error: 4,000 played runs with pytest-xdist 3.9.0 and 1,000 each with 3.8.0, with the development version and with Python 3.11, seed by seed the
same as without guard.patch; 69 ways to end a run, with `-n 2` and `-n 3` and with 3.9.0 and 3.8.0 (`-x`, `--maxfail`, `shouldstop` and `shouldfail`, `pytest.exit` with eight codes, signals, crashes, usage errors,
errors of the collection), of which only those differ in which a plugin shuts down all workers without stopping the run: exit 0 with two or three tests lost before, exit 1 and an error for
each now; and 20 plugins and `--junitxml` in 26 settings, each plain, with `-x` and with `--maxfail=2`, no difference. Against a lost test: 6,000 played runs without the directory or without its
files, none of which passes with a test lost, and the six schedulers of pytest-xdist, given first or in a wrapper. With the form that is published the reviewer repeated the played runs, and the 69 ways
with 3.9.0 and the development version: the same, but that two of the ways, `--sw` and `session.shouldfail` in a worker, end in one of two ways by the moment, with guard.patch and without
it (each tried 32 times with each); and 240 random projects with real workers end as without it.
Left as it is: a plugin that runs the loop of the controller twice has each test named twice (none is known).

1.3, the classes. A conftest puts a function, or a class of its own derived from it, in the place of one of nine classes of pytest (`Session`, `File`,
`Item`, `Collector`, `Directory`, `Module`, `Class`, `Function`, `Package`), in a project that uses nothing of pytest-waves and in one with waves and groups;
each without an option, with `-n 2`, with `-k` and with both (`changes/classes.py`):

| what stands there | project | 0.2.1 | before | patch |
|---|---|---|---|---|
| a function for `Session`, `File`, `Collector` or `Directory`; for `Item` with `-k`; a class of its own for `Session` | without waves | as without it | exit 3, an internal error | as without it |
| a function for one of the nine but `Package` (for `Function` where a group by function is selected); a class of its own for `Session` or `File` | with waves and groups | (below) | exit 3 | as without it |
| a class of its own for `Item` or `Class` | with waves and groups | (below) | exit 4, a configuration error that is none | as without it |

Every other shape is as without a replacement, before and with the patch. With `-k`, a function in the place of `Session` or `Directory` ends pytest itself with
exit code 3, without pytest-waves as well. Of the releases, with the groups that 0.1.0 knows: a function in the place of `Class` or `Function` ends 0.1.0, 0.2.0 and
0.2.1 with exit code 3 as well, and nothing else does (`changes/classes-releases.py`).

A fixture that puts a mock in the place of one of twelve names, these nine, `TestReport`, `CollectReport` and `UsageError`, while the tests run changes nothing,
before or with the patch (`changes/classes-fixture.py`, 675 runs). A plugin given with `-p`, which pytest loads before pytest-waves, is the limit: what it puts
there still ends the run as before (`changes/classes-releases.py`), and with 0.2.1 it does not. None of the 124 plugins installed here for the reviews puts anything in the
place of a class that pytest-waves uses (searched in their source; pytest-bdd puts one in that of `_pytest.python.Module` for a moment, pytest-parallel in those of
`SetupState` and `FixtureDef`, and pytest-robotframework in that of `pytest.RaisesGroup`). pytest-robotframework 4.7.0 also puts functions of its own in the place of `pytest.fail` and
`pytest.xfail` when the session starts, after pytest-waves was imported: 24ee0a0 calls its `fail` for a missing verdict, the patch that of pytest.

Two places still look up `pytest.UsageError` when they need it, channel.py:99 and scheduler.py:144 in the patch: with a mock there, a configuration error of a run with `-n` ends it with
exit code 3 in place of 4 (tried).

The list: eighteen new entries, and five with new text. Each is killed (`third-known.txt`); three more, those of the second patch for the exceptions of `pytest.xfail`, `pytest.exit`, and `pytest.skip` and `pytest.fail`, are killed by the three tests with a plugin that comes first, and by no other any more.

Looked at instead of the copy of the names, and not taken: `from pytest import File` and the like, which helps as much, but changes 45 lines of the source and the
176 entries that quote an `isinstance` with one of them; the modules of `_pytest`, which are not public; and `vars(pytest)`, which has a placeholder for
each name that a module imports lazily (Python 3.15).

## 2: tests/mutation_machines.py

Each with a trial of docs/design/machines_trials.py that fails with the script of 24ee0a0 and passes with the patch (each tried; where the
wording of a line has changed as well, once more with the new wording put into that script, so that the trial comes to what is wrong).

| point | before | trial |
|---|---|---|
| 2.1 | `replace`, or a record that is taken out, takes a line SURVIVED away; its entry is killed when it runs again; the look ends with exit code 0, and no run with pytest-xdist 3.8.0 was asked for | survivor-that-only-an-old-copy-has, survivor-in-a-record-that-is-taken-out |
| 2.1 | two records of a board are damaged: the look names the first alone, says of the second that it is to be taken out, and tells nothing of its line SURVIVED; the same where the clone of the board has a changed file, and after a start that was refused before anybody looked | several-records-that-cannot-be-read |
| 2.1 | zeros of a loss of power reach into the time or the name of a line SURVIVED, or begin right behind the verdict or the name: the line is not told, or its entry is not kept; in a damaged record of a machine whose queue runs, nothing tells it | hole-at-the-edge-of-a-line, hole-behind-a-name-or-a-verdict, hole-behind-a-verdict-while-the-queue-runs |
| 2.1 | a record ends inside a line SURVIVED or BROKEN, with zeros behind that or without: the entry runs again by name, is killed, and the look ends with exit code 0; nothing told the line, and no run with pytest-xdist 3.8.0 was asked for | survivor-in-a-line-that-was-cut |
| 2.2 | a FILE with `entries` of the trials and an environment with 3.8.0: exit code 0 without a remark, though none of the two entries of the versions has run with 3.8.0 | whole |
| 2.3 | the script of a part is killed with SIGKILL, its check runs on: the first thing that the look asks for is the `--state` form, whose state then shows the check, and the next look says to report it and to stop the other machines | script-killed |
| 2.4 | the first start is killed once two queues run: state.json has neither the versions nor the word; the next start of one board says that nothing was started, since a third one does not answer | start-killed, word-of-a-start-that-is-killed |
| 2.5 | a board whose clock is 15 seconds ahead is told; when the reading of its records takes 8 seconds, it is not | clock-of-a-slow-board |
| 2.6 | what the look tells to be done | old-copy-and-its-entries, gone-with-a-line-by-name, gone-with-a-line-of-another-one, changed-clone-of-the-pc; readings-that-fail, for what keeps the records of one board alone from being read |
| (2.6) | after a loss of power the end of queue.log, which the look prints of a machine whose queue does not run, can be zeros, and they are printed | power-of-a-board |
| 2.7 | `add` takes `blocked tests not skipped` without quotes, `--part 9/5`, `--prt 1/5`, a name that no entry has, and a line whose name is missing (`--part 1/1`, `--workers 8`), each with exit code 0 | wrong-lines |
| 2.8 | a copy of the script beside the clone writes a line into its list; with the FILE of another check the script goes on | wrong-file |

2.7, how many of the 1,112 entries a name selects when its quotes are lost: 6 at least ("--no-waves ignored"), 1,109 for the name in the middle, and all of
them for 160 names; 603 for "blocked tests not skipped". 20 names select fewer than that. The plan has 26 hours for the four machines, so an entry takes a board
about ten minutes.

2.2 with the real list, by hand: no remark without `entries` and where both entries of the versions are among them; the remark with another entry, and with one of the
two alone.

The model of `m-machines`, a check on a simulated clock with stand-ins for the parts and somebody who does to the letter what the look prints, went
over the repaired script as well: 1,375 made-up histories with a first form of the patch and 113 with a second one, 64,981 looks. It found five gaps,
two of them in the script of 24ee0a0 already, and seven rules of the patch without a trial; the patch has all of that now. Then it followed two
later forms over 460 and 197 histories (32,482 and 21,480 looks), and the script as it is in the patch over 197 (20,585 looks), 96 of these with lines of survivors that were cut on
purpose: each ended as it has to.

Left as it is, since it costs minutes at most: a run by name whose control failed is named twice, to be run again and by the names of its entries; a
line that was cut of a run that no rule uses, as one with `--start-anyway`, has its entry run with 3.8.0 as well; the look prints the whole `add`
command for a run with 3.8.0 only, not for one by name; a clock that is behind passes with up to 10 seconds more than the login of a slow ssh takes; and a record that is
lost beside a whole copy, whose new run is refused, costs a whole part, by plan line 221. In the trials: they do not compare the machines after a look with `--wait`, between two parts,
and where queue.log has changed; `stop` of `rules` has the number of a system call that a 32-bit machine has not; and its refusal without root was only read. And
not reached: a full disk of the PC while it gathers; a check whose script was killed on one machine while something for the user is named on another (it never came up in the histories; a
trial has the two machines side by side), and a reading of the records that takes longer than the limit beside a damaged one.

## 3: tests/mutation_part.py and tests/mutation_records.py

3.1, stops with a stand-in for the check that starts one process, and the signal sent to the whole group; how often a process was left:

| the process | before | patch |
|---|---|---|
| ignores SIGTERM | 7 of 12 | 0 of 12 |
| is in a session of its own | 2 of 12 | 0 of 12 |
| as the runs of the check | 0 of 12 | 0 of 12 |

`/proc/PID/environ` of a process that is ending cannot be read on Linux 6.18: ProcessLookupError, for 0.3 to 13 ms, the longer the more memory it
had. Four stops of the narrowed check with real runs left nothing, before as well: nothing in tests/ and src/ ignores the signal or starts a
session. `rules stop` of docs/design/part_trials.py holds that moment, and fails with the script of 24ee0a0.

3.2 and 3.3: the cases "a file that ends inside its first line among the records", "a line with a name that the list lacks" and "the line of an entry
with more behind its ending".

## 4: tests/mutation_sweep.py and tests/mutation_list.py

* 4.1: a test that needs a module which another test file imports, and a FILE that names it for an entry that changes nothing. Before: "killed",
  "2 of 2 entries were noticed by a test that is known", exit code 0. Patch: "FAILED control (no change)", exit code 1.
* All 712 tests with which the implementer's last sweep noticed the entries pass alone, with 24ee0a0.
* 4.2: a sweep that is started while a part runs. Before: it runs, and one that still runs at the end of the part stands in its state after, to be
  reported to the user. One that is started between two parts: the next one is refused, and the queue of the machine stops. Patch: exit code 2 in both
  cases, with the process of the part or of the queue (sweep-beside-a-queue).
* 4.3: the list with two more entries, one whose text stands in a line of more spaces and one with an open bracket: both are named with their error
  and line, exit code 1. For the list of the patch, 1,233 entries: each applies once and compiles.

## 5: rules that no trial held

One rule of a script was broken after the other, and the trials ran with it (for tests/mutation_part.py `limits` with all 91, `output` and
`inject` with some, and the rest was judged by reading). `changes/` has the lists: `machines.py`, `sweep.py`, `records.py` and
`part.py`, each with the rule, the text before and after for the script with the patch, and for the first two the trials that are to notice it.

| script | changes | not noticed before | of those that change nothing | with the patch |
|---|---|---|---|---|
| tests/mutation_machines.py | 86 | 27 | 2 | 145 changes, 2 not noticed |
| tests/mutation_sweep.py | - | - | - | 2 changes, both noticed |
| tests/mutation_records.py | 199 | 102 | 6 | 208 changes, 6 not noticed |
| tests/mutation_part.py | 91 | 24 | 0 | those 24 and the unrepaired `_table` (not in `changes/`) are noticed; the other 67 were not run again |

Of the first row: `lines-left-are-nothing` and `word-holds-for-ever` stay unnoticed, since they change nothing: a list with lines left whose queue does not run is told to
be started, so the exit code is 3 either way; and what a word was given for names its record and its run, so it does not come a second time. The change that let zeros reach the output of a
look is of the patch.

Of the 6 of the third row, five change nothing that was found (`readers/records-patch.txt` names them); the sixth is a list without an entry, a case that stays one by hand (plan line 290),
since it needs a checkout of its own.

## What the patch passes

* The whole suite: 2,397 tests passed with each of Python 3.11 with the lowest versions, 3.12, 3.13, 3.14 and 3.15 (3.15.2 and 3.15.3) with the latest,
  pytest-xdist 3.8.0 with the latest pytest, and pytest-xdist's development version. With pytest's development version seven fail, those that fail there
  without the patch as well (its summary writes "ERROR at setup of" and counts subtests otherwise).
* `tests/mutation_list.py`: exit code 0. `tests/mutation_sweep.py` over the whole list, with the tests that are known: each of the 1,233 entries is noticed by one of
  these; exit code 0. (In an earlier sweep "scheduler expects one worker less than there are", whose only known test depends on which worker comes first, was not, but by 92 of all tests.)
* docs/design/machines_trials.py: all 86 trials are right. docs/design/records_trials.py: 214 cases, none read otherwise than it
  has to be, alone and with bb9cd80. docs/design/part_trials.py: `rules` 14 of 14, `limits` 37 of 37, `output` with pipe, pty and stopped.
* The three document scripts, with `sentences.txt` applied to 24ee0a0.
* With guard.patch as well: 2,404 tests with each of these versions, but for pytest's development version, with which the same seven fail; tests/mutation_list.py, exit code 0;
  its ten entries and the one with a new text are noticed; and the three document scripts with `guard-sentences.txt`.

Not run with it: the trials on the real boards, `conditions`, `blocked`, `blockmark` and `deadlock` of docs/design/part_trials.py, and any part of
the real list.

## Looked at, and right

So that nobody looks again.

* tests/mutation_machines.py against 2.1, 2.3 to 2.6 and 4.3 of the second part and the plan, line by line: the locks between commands, a stop during a
  start and its taking back, signals to a queue, files that are written whole or not at all, cut last lines, copies, lists of another
  machine, machines that are gone, quoting.
* All 1,112 real names with every kind of line through every expression of the look; the command for one entry selects exactly that one, for all.
* The lists: each of the 165 parts and each entry stands once; the 12 parts with an entry of scheduler.py come first on every machine, also with other
  shares.
* About 110 looks one after another while 39 short parts began and ended: none named a part that works. 94 starts, stops, looks and lines
  added, three at a time: each line ran once, and nothing stood still.
* 631 made-up histories of a check with the script of 24ee0a0 (the model of section 2): a loss of power with the record as it
  was, cut, shorter, with zeros, empty or gone, a machine gone for good, no connection, a wrong clock, survivors, marks, failed controls, stray
  files, directories and processes, a tree that is not clean, and a command of the PC that is killed; whoever followed gave to the letter
  what the look printed. Each ended with exit code 0 or with "the check has not passed" and its reason, but for 2.1.
* The documents: a whole check four times on false machines with nothing but the text, to the end with exit code 0, with a survivor, with lines by
  name and with a board that is gone for good; every command and number of plan section 6; section 2 of the second part, point by point.
* tests/mutation_records.py: 35,000 made-up sets of records against a model written from the plan, 2 of which differ, both for an error of the model; one
  record cut at each of its bytes; other encodings, zeros and wrong bytes; 400 sets with many lines in one second, read in four orders; the
  real records of the check of 322bc21 (326 killed, and entry 177 sent back for its time).
* `--workers`: 292,561 lists of arguments are read alike by the check and by the reader.
* tests/mutation_part.py: each signal that it catches, SIGKILL, a second signal, the lock, the refusals, `--start-anyway`, a full /tmp, no setpriv, a git and a
  df that fail, a git that hangs, cores and priority, closed descriptors, each limit brought about, and the 16 points of `inject`.
* The sweep: names are compared whole; a test that is gone, or that has other parameters; its own output as FILE; two sweeps at once.

Not reached: a real loss of power, a real suspend, a board or another kernel, and a connection that stalls in the middle of an answer (read only).
