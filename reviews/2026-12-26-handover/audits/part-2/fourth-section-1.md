# The fourth audit of the head, section 1, 4.1 and 4.2 (2026-12-26)

## What became of the findings

| | What became of it |
| --- | --- |
| 1 | Taken in with the auditor's words: 1.12, with the alternative, an error when a test starts before the waves before its own are over, as not decided. |
| 2 | The trial was changed and not the sentence: form 7 in `notes.md`. pytest-loop, which the auditor named from memory, was looked up: 1.0.13 gives each test another node id right before it starts it. New: the case `own-loop-names`, two changes in `breaches/`, and the end of 1.1; `loop-rename` and `loop-rename-first` are no error any more. |
| 3 | Taken in: 1.4, 1.10 and 1.12. |
| 4 | Taken in: 1.12, with what a plugin does that registers its run loop when pytest is configured, as pytest-loop does: it takes the place of that of pytest-xdist. |
| 5 | Taken in: 1.12. |
| 6 | Taken in: 1.10. |
| 7 | Taken in: 1.3. New: the case `collects-twice`, and a change in `breaches/`. |
| 8 | Taken in: 1.9, where both stay, with a test. New: the case `attempts`, and a change in `breaches/`. |
| Small | All taken in (1.9, 1.12). |

## The report

**Audit of `part2-final-3.txt`: head, section 1, items 4.1 and 4.2**

I found no internal error of pytest-waves. I also found no test that runs before its wave without a word, outside the kinds of plugin that 1.12 already names. What I found are sentences that say too much, missing limits, and gaps in 1.8 to 1.10.

About 100 small runs. My scenarios are `a1.py` to `a15.py` in `$W/agents/audit-p2-i`. "Trial" is `W/p7/t`, "one" is one process. Unless noted: Python 3.15.2, pytest 9.2.0, pytest-xdist 3.9.0.

## Findings, most serious first

**1. 1.12: two limits understate what happens ("a plugin with a run loop of its own", and "a test of a later wave inside one of an earlier wave").**
- **Wrong:** they read as if only the later wave runs. In fact, once a later wave has its verdict, a failure of the earlier wave blocks nothing any more, including waves whose tests run at their regular place. `_next_verdict` in `state.py` looks only at the wave right before, and a verdict is given once.
- **Runs, one process, D3 and trial alike:**
  - pytest-asyncio-cooperative 0.40.0, `test_setup` fails: ran `test_main_async, test_setup, test_main, test_late`, exit 1, "1 failed, 3 passed".
  - A conftest wrapper runs `test_main` by the hook around `test_setup`, which then fails: "1 failed, 4 passed". Both tests of wave late ran.
  - pytest-stress 1.0.1 (`--seconds 1 --delay 2`, two loops), setup fails only in the second loop: "1 failed, 5 passed". Main and late ran after the failure.
- **Sure:** certain.
- **Repair:** "in one process, once a test of a later wave has run before an earlier wave is over, inside one of its tests or in a run loop of a plugin's own (pytest-asyncio-cooperative), a failure of the earlier wave after that blocks nothing; the same for a failure that comes only in a later loop of a plugin that runs the list several times (pytest-stress)".

**2. 1.3, "So a hook that gives each test another node id at its start is no error, wherever it stands".**
- **Wrong:** untrue for a tryfirst wrapper registered in `pytest_collection_finish`, and for a plugin's own run loop that renames each test right before running it. The first test then has the new node id at the second comparison. The last limit of 1.12 says only that such a wrapper "can come before".
- **Runs:**
  - Late wrapper, one and -n 1: `W/p7/r` "3 passed". Trial exit 4, no test ran, `test_a.py::test_setup[run 1]: a hook put this test into the run, or gave it this node id, ...`.
  - Own run loop, one: `W/p7/r` "3 passed", trial exit 4.
- **Sure:** certain. From memory only, not checked: pytest-loop renames tests like this. It is not on this machine.
- **Repair:** in 1.3, "wherever it stands among the hooks registered by the end of the collection". In the last limit add: "one that gives each test another node id then ends the run at the first test with the first error of 1.1, and so does a plugin's own run loop that does it".

**3. 1.4, "and for none while the lists of the workers are not there yet (early-report/)".**
- **Wrong:** `early-report/` has only a passed report. A failed one stops the run, because the stop takes `session.testsfailed` for collection errors.
- **Runs:**
  - Trial -n 1: exit 2, "1 failed", no test ran, "pytest-waves runs no test: a test that failed to collect has no known wave". Nothing had failed to collect. D3 gives the same exit 2.
  - Trial -n 2, report made after the first of two lists: exit 2 as well.
  - `--no-waves -n 1`: "1 failed, 3 passed".
  - One process: pytest itself stops with exit 2. With `--continue-on-collection-errors`, D3 and trial also exit 2.
- **Sure:** certain.
- **Repair:** a limit: "with -n, a failed report that a plugin makes in the controller before the tests are handed out is taken for a collection error: no test runs, exit code 2; with --no-waves the tests run". Architecture line 89 ("every failure counted by then is a collection error") needs the exception and is not in 1.10.

**4. 1.12 lacks a difference between one process and -n.**
- **Run:** a plain `pytest_runtestloop` of the root conftest adds a test. One: exit 4. -n 1: exit 0, "3 passed". pytest-xdist's own run loop comes first, so the hook is never called. With `--no-waves`: "4 passed" against "3 passed".
- **Sure:** certain for the root conftest, by reading for plugins. The docstring of `REVIEW/point-7/random/hooks.py` says it, 1.12 does not.
- **Repair:** "with -n, a plain `pytest_runtestloop` of the root conftest, or of a plugin loaded with it, is never called, so what it would change is an error in one process alone".

**5. 1.1, "also with --collect-only and with --waves-plan".**
- **Wrong:** true of the first comparison only.
- **Runs, one:** a plain `pytest_runtestloop` that renames or moves a test gives exit 4 in a run, but exit 0 with `--collect-only -q` ("3 tests collected") and exit 0 with `--waves-plan`, which prints the plan.
- **Sure:** certain.
- **Repair:** a limit: "with --collect-only and --waves-plan no test starts, so what a hook changes in the run loop after the first comparison goes unnoticed".

**6. 1.10 misses two places that 1.6 makes untrue: items lines 599 and 621.**
- **Wrong:** 599 is the limit of decision 7 of item 25 (tests that a hook adds without a file under two directories with one node id "are still taken for one"). 621 is its record, "1 failed, 3 passed". Architecture line 31 has the same sentence and is in your list.
- **Run:** D3 exit 1, "1 failed, 3 passed". Trial exit 4, "two tests have the same node id, '::check', but not the same group: the file group '' of wave 'setup' and the file group '' of wave 'late'".
- **Sure:** certain.
- **Repair:** add 599 and 621. The limit remains only where both tests are in one group of one wave.

**7. 1.3 and 1.8: the object must be registered only once, and no rule says so.**
- **Wrong:** the trial's `is_registered(self._around)` has no rule in 1.3 and no change in `breaches/changes.py`. 1.8 says a condition without an entry goes.
- **Runs without the condition:**
  - A conftest that collects twice, one: exit 3, "ValueError: Plugin name already registered". D3 and trial: "3 passed".
  - `pytest -f`: every loop ends with that internal error.
- **Sure:** certain. `tests/test_whole.py:3099` should notice its removal (read, not run).
- **Repair:** in 1.3, "(once only: a session can end its collection more than once, as pytest-xdist's --looponfail does)", and an entry for it in 1.8.

**8. 1.9 misses an entry that loses its effect: `tests/mutation_check.py:3657`, "scheduler does not note the start of an attempt ...".**
- **Wrong:** the end of a test now closes its failures (1.4), so its only known killer, `tests/test_reruns.py:410` with -n, no longer notices it. Its text still stands exactly once, so `tests/mutation_list.py` is silent. The sweep would show it as surviving.
- **Runs, that test's project with -n 2:** D3 with the entry's change, "1 failed, 2 passed, 2 rerun" (noticed). Trial with and without it, "1 failed, 1 passed, 1 skipped, 2 rerun".
- **Sure:** certain for that test. By reading, no other test needs the line.
- **Repair:** name it in 1.9. Either the entry and the line go, or both stay with a test in which a plugin repeats a test after an attempt it did not report as "rerun", and reports a later attempt so. I would keep both, since otherwise one process and -n can differ.

**Small**
- The limit `crash-shown-setup` has a mirror. If the first test has the node id of the second one from its start to its end, and the worker goes down before the second starts, the crash is reported for the second (trial -n 1, "crashed while running 'test_a.py::test_2'"). Half a sentence in that limit.
- The entry "skip on every report of a skipped test ... (the note read, not taken)" now describes the correct code of 1.5, so it needs another change, not only new text.
- `REVIEW/notes.md` line 111 still has the placeholder `@BREACHES@`.

## Checked and found right
- **Files and numbers:** `repair.patch` equals the diff of `W/p7/t`. There are 49 projects, 105 cases and 60 changes. All line numbers in 1.9, 1.10, 4.1 and 4.2 are right.
- **Mutation list:** 39 entries no longer apply with the trial (`plugin.py` 26, `scheduler.py` 7, `state.py` 4, `classify.py` 2). The list script names them all.
- **The two new wrappers:** right on the lowest versions, the development pytest and the development pytest-xdist, with a conftest below the root that renames tests and logs late reports.
- **pytest-robotframework 4.7.0:** as 1.12 says.
- **`session.items` changed while tests run:** the limit and the README and concept sentences on "a new test later" hold.
- **1.6:** right for a doctest beside a function of the same name.
- **Public sentences of 4.1:** they fit every run, except for finding 5 with the two options.

## Not reached
- The suite, the random projects, all of `cases.py` and `breaches.py` (excluded by the task).
- The count of 12 failing tests in 1.9 was not re-run.
- 1.11.
