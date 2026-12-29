# Short hand-over for the commits after 24ee0a0, 2026-12-29

Both early blocks are taken in, each with its patch: `blocks/2645f3e-early-review.txt` ("the second block" below) and `blocks/24ee0a0-machines-review.txt` ("the third"). They are five commits on `stage-8-whole-group-selection`, and a sixth repairs one test for Windows.

All six are pushed. CI passed on the last one, 38159c5, with all ten jobs (run 52352123734). Main, the version and the tags are unchanged, no full check has started, and `guard.patch` is not applied.

## 1. Points for you to decide

A to D of the last hand-over are settled. These four are open, and nothing in the code goes ahead of them.

**E. A failed test in a stopped group, when a plugin runs the whole list again** (second block, 1.4). With pytest-stress, for example, the failed test runs and fails again in every pass, while the other tests of its group are skipped.
- (a) Leave it so.
- (b) Run it again only where a plugin retries that test alone, and skip it where the whole group is repeated.
- (c) Always skip it, as 0.2.1 did.

I recommend (a). With (c), a runner that retries single tests, such as that of buildkite-test-collector, reports the retried test as skipped because of its own failure. (b) needs a rule to tell the two cases apart, for one plugin, and what it would repair costs time but hides nothing.

**F. The versions that a full check compares its runs with.** They are those of its first run, but never those of a run by name with pytest-xdist 3.8.0. Your word of 2026-12-15 does not name this exception. Such a run used to come last; with several machines it can be the first one on the PC. The reviewer and I recommend confirming the exception and leaving the script as it is.

**G. A hook that hands over the tests of a file one by one and decides about the next by what pytest has already taken** (second block, 2.3). pytest-waves reads such a result to its end first, so the hook gives other tests: 7 instead of 4 in the reviewer's example, also in a project that uses nothing of pytest-waves. No known plugin does this. I recommend keeping it as the recorded limit.

**H. A worker that leaves out its last test because it finds no verdict, in a run that nothing stops** (third block, 1.5). The run can then pass with a test missing. Three causes are known, all in the releases since 0.1.0:
- A test removed the files of pytest-waves before the worker read them.
- A conftest gives pytest-xdist its own scheduler.
- A plugin shuts down one worker alone.

The options:
- (a) The run ends with an error that names the test, whatever the cause: the reviewer's `guard.patch`, about 40 lines, with 10 entries and 7 tests.
- (b) An error only where the files are gone: two or three lines, but the other two causes stay silent.
- (c) A limit.

The reviewer and I recommend (a). A run that passes without having run a test is the worst way in which pytest-waves can fail.

## 2. The commits

| Commit | What it holds |
|---|---|
| e6998da | Second block: code, tests, entries, changelog |
| a3be90c | Second block: documents. All tests (2,366) and the sweep (1,215 entries) passed on it |
| 4ace928 | Third block, section 1: code, tests, entries, changelog |
| 807ed97 | Third block, sections 2 to 5: the scripts of the check, their trials and cases |
| b0b6164 | Third block, section 6: documents and the figures counted again. The long checks ran on this one |
| 38159c5 | One test, for Windows |

**Why the sixth:** on b0b6164 both Windows jobs with Python 3.15 failed in one new test, and the other eight passed (run 52338434123). On Windows, the third block's test puts `posixpath.join` in the place of `os.path.join`. Since Python 3.12 pytest joins paths with that function as well, so it did not find its own directory. The code was right. The test now leads only the paths of pytest-waves' own files elsewhere, on every system.

## 3. What ran

The code, the tests and the entries are the same from 4ace928 to b0b6164, and the scripts of the check from 807ed97 on. 38159c5 changes `tests/test_channel.py` alone. The three document scripts and `tests/mutation_list.py` pass on each of the six.

| What | On | Result |
|---|---|---|
| All tests with `-n 4`: Python 3.15.3 with pytest-xdist 3.9.0 and 3.8.0; Python 3.11.15 with pytest 9.0.0 and pytest-xdist 3.8.0; one board | b0b6164, 38159c5 | 2,397 passed each time, none skipped |
| The lowest versions as CI runs them (one process, bytecode, new clone) | b0b6164, 38159c5 | 2,397 passed |
| The sweep | b0b6164 (PC), 38159c5 (board) | all 1,233 entries noticed |
| Random projects with new seeds, against a model: the reviewer's `hooks.py` (14,400 runs) and my two for the order of the waves (14,000 and 14,200) | b0b6164 | none differs from the model |
| Projects with real plugins, 354 runs against 24ee0a0 | b0b6164 | 6 differ, none by the rules: a line number in the text of a skip (3), a random order (1), how many passes fit into the time (2) |
| The reviewer's 213 cases | b0b6164 | 1 differs, the known race of gone-after-no-waves with `-n 2` |
| The table of points 3 and 4c | b0b6164 | 242 of 1,878 runs and 92 of 289 projects wrong, run for run as on bb9cd80, so the numbers of the limits stay |
| Trials on false machines | b0b6164 (PC) | 86 of 86 right |
| Cases of `tests/mutation_records.py` | b0b6164 (PC) | 214 of 214 right |
| `part_trials.py limits` | b0b6164 (PC, board) | 37 of 37 right |
| `part_trials.py rules` | b0b6164 (board) | 14 of 14 right. On the PC it refuses while the reviewer's sweep runs there, as it should; it runs there with the trials of 3.4 |
| Trials of a part that end or watch processes | b0b6164 (one board) | as on 24ee0a0 |

The three runs that 1.11 asks for, each the same as on 24ee0a0:
- **schemathesis 4.36.5**, schema from a fixture: everything passes, in one process and with `-n 2`. With one operation broken, its group stops and the later wave is blocked.
- **anyio 4.16.0**, marker added by a conftest: anyio gives the tests other node ids at the end of the collection, so the run ends with exit code 4 and the error that says so. With `--no-waves` it passes.
- **pytest-loop 1.0.13**, pytest 9.0.0, `--seconds 3`: in one process a failed wave blocks the later one in every pass. With `-n 2` pytest-loop itself ends with an internal error, also with `--no-waves`.

## 4. Words that the reviewer has shown you

They are those of 1.1, 2.2, 5.1, 5.2, 5.3 and 5.13 of the second block, and the two changelog entries of the third.

**What changes for users of the test runner of buildkite-test-collector** (5.2): it collects and runs one file after the other, and up to 0.2.1 a failed wave blocked nothing in the files after it. Now it does: "1 failed, 3 passed" becomes "1 failed, 3 skipped". A failed test that the runner runs again is skipped as well once its wave is blocked. The order of the waves still holds only among files that are collected together.

## 5. New limits

Item 28 now has those that the second block names, and four of the third:
- What a plugin loaded before pytest-waves has replaced is what pytest-waves gets.
- A replaced `tempfile.mkdtemp`, or a replaced method of the json classes, ends a run with `-n` with an error.
- Where the directory of pytest-waves is gone when a later wave would start, the run ends with an internal error.
- A fixture that starts pyfakefs while its pytest plugin is not loaded makes a run with `-n 2` and Python 3.15 wait without end.

At item 4 there is one shape more than in the second block: pytest-parallel with `--workers 2` gets the error for its own order although the waves held.

One more limit is not in the documents yet and comes with their commit after the review (3.4). With `--doctest-modules` a file has two collectors. Where a hook gives the modules other node ids in `pytest_collection_modifyitems`, it does not reach the collector whose tests are left out, so a run with the tests of only one of the two passes. The random projects showed it; it is the same on 322bc21, and no known plugin does this.

## 6. The numbers with my list

- **List:** 1,233 entries and 2,397 tests. The entry whose name is part of another's is number 655.
- **Parts:** 177, of which 6 have 6 entries and 171 have 7; 12 have an entry of `scheduler.py`. 111 go to the PC and 22 to each board.
- **Narrowed check:** entries 3, 4, 6, 25, 35 and 40, and 32 tests.
- **Time:** a full check takes about 33 hours, not 29. A run of all tests under the conditions of a part takes 134 seconds on the PC and about 11 minutes on a board, longer than the plan had until now.

## 7. What differs from the blocks, and what I settled

- **`part_trials.py rules`** started beside a part in the patch. Your decision of 2026-12-15 is that no trial does, so it refuses now, with exit code 2.
- **The trial at-the-same-time** noticed nothing in one of four runs when the lock was taken away. It now holds the lock and looks whether the further line waits: four of four.
- **Sentences** that the patch made wrong or left incomplete are corrected: architecture lines 113, 165 and 237, and the introductions of `tests/mutation_machines.py` and `tests/test_channel.py`.
- **Two sentences wait for H**, since they say as certain what H is about: the docstring of `leave_out` in `plugin.py` and the one at `tests/test_parallel.py:733`.
- **The message of e6998da** corrects that of e93d8dd: you had read the words of the README and the concept, not those of the changelog (5.15).
- **For a later round:** `part_trials.py blocked pty` can take the terminal for full too early, and then the run shows nothing about a blocked terminal. It prints both numbers, so this can be seen. It happened in the first runs on the board; six more had a full terminal, and the record was right in each.

## 8. What comes next

I wait for the review of these six commits and for your answers. Until then the PC stays free for the review, and only trials of the scripts run on the boards. After the review comes 3.4: the trials on the PC and on the four real machines, and the commit of the documents. The full check, main and the version wait for your word.

What do you decide on E, F, G and H? My recommendations are to leave the failed test running again (E, a), confirm the exception for the versions of the first run (F), keep the hook that looks ahead as a limit (G), and have me apply the reviewer's `guard.patch` with its tests and entries to the stage branch (H, a).
