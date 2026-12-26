# The fifth audit of section 1 and 4.1 (2026-12-26)

## What became of the findings

| | What became of it |
| --- | --- |
| 1 | Taken in: the words for the README and the concept document say that a wrapper or a tryfirst hook of `pytest_runtestloop` can still come before the first comparison. The change of the code was not made, for the reason that the auditor gives. |
| 2 | Taken in with the auditor's words: 1.1 and 1.12. |
| 3 | Taken in: 1.1 and 1.12. |
| 4 | The user was asked before this was published, and decided as recommended: for the node id alone the error holds for what comes before the run loop (4.1). |
| 5 | Taken in: the words for concept line 263. |
| 6 | Taken in: the case `loop-anew` and two more changes in `breaches/`. |
| Small | Taken in (1.9, 1.12, the words for README line 62), but for the line that resets the second comparison: a test that a plugin starts before the run loop is the first test that starts, so what a hook moves after it falls under the limit on changes while tests run, which says so now. |

## The report

Second reading of section 1 and of 4.1, trial W/p7/u. About 160 small runs, none left running, nothing written outside of my folder A = $W/agents/audit-p2-i (projects and changed copies of the trial are there: b1.py to b12.py, src-*).

**The changed rule holds.** I found no case in which p7/u runs a test before its wave or in another wave, blocks wrongly, hangs or ends with an internal error of pytest-waves where p7/t did it right. The findings are about sentences, two of them in the README and the concept, and about one missing case.

## Findings

**1. README line 62, concept line 263 and 4.1 ("what comes before the run loop") are untrue for two of the three kinds of hook on the run loop itself. Certain.**
- "a node id that changes once the run loop has begun is none" holds for a plain hook of `pytest_runtestloop` only. A wrapper (before its yield) and a tryfirst hook come before our comparison.
- b1.py, a hook of `pytest_runtestloop` that gives test_main another node id:
  - Root conftest, one process: plain "3 passed"; tryfirst and wrapper exit 4, no tests ran, "a hook put this test into the run, or gave it this node id ...".
  - sub/conftest.py with -n 1: the same.
- Your random/hooks.py already counts a wrapper as "before the run loop". The public words do not say so.
- Repair, README: "... or when, before the run loop begins, it gives one a node id that no test of its group has (a wrapper or a `tryfirst` hook of `pytest_runtestloop` can still come before that). A new test that a hook adds to the list of tests later is one when it starts; a node id that a plain hook of `pytest_runtestloop` changes, or that changes while tests run, is none."
- Repair, concept: after "before the run loop begins" add "(a wrapper or a tryfirst hook of `pytest_runtestloop` can still come before that)". In 4.1: "to what comes before the comparison at the start of the run loop".
- The code could be changed instead: make the first comparison, with the stop for collection errors before it, in a tryfirst wrapper of `pytest_runtestloop` on the object of 1.3.
  - Tried in A/src-wrap: tryfirst hook, wrapper and tryfirst wrapper then give "3 passed" (one, n1), and moves stay exit 4.
  - 37 runs of your cases (collerr, after-, first-, own-loop) ended the same, but for the race in gone-after-no-waves.
  - It has a trap: with --waves-plan, a test that a tryfirst hook renamed was left out of the plan without a word, so the plan would have to go by the notes too. I would change the words.

**2. 1.1 ("when the conftest lies below the root") and 1.12 ("of the root conftest"): the line is whether pytest loads the conftest at its start, not whether it lies below the root. Certain.** A worker's test of loop/ in a directory `tests/` would show nothing.
- Plain hook that adds a test, with -n 1:
  - sub/conftest.py: exit 4.
  - tests/conftest.py, `pytest sub`, and `testpaths = sub`: each exit 0, "3 passed", hook never called. In one process tests/conftest.py gives exit 4.
- The list of loops that take the place of pytest-xdist's is incomplete too. A plain run loop of its own in sub/conftest.py with -n 1 runs no test, exit 3 "Unexpectedly no active workers available", with --no-waves as well. The same loop in the root conftest is never called.
- Repair, 1.1: "in a worker too when pytest loads the conftest only while it collects (loop/: its directory is not named test*, and neither the command nor `testpaths` names it)".
- Repair, 1.12, own loop: "a tryfirst one, a plain one of a conftest that pytest loads only while it collects, or one that a plugin registers in `pytest_configure` ...".
- Repair, 1.12, plain hook: "of the module of a plugin, or of a conftest that pytest loads at its start (that of the root, of a directory that the command or `testpaths` names, of a directory test* right in one of these)".
- In the same limit, "what it would change is an error in one process alone" should be "what it would add or move", since a node id given there is no error any more.

**3. "and the run is right all the same" (1.1) and "so such a run is right, and pytest-loop has such runs" (4.1) are too strong. Certain.**
- pytest-loop has the limit that 1.12 gives for pytest-stress alone. pytest-loop 1.0.13, pytest 9.0.0, `--seconds 0.3 --delay 0.6`, setup passes in the first loop and fails in the second: "1 failed, 5 passed"; main and late ran after the failure.
- Repair, 1.12: "(pytest-stress, and pytest-loop with --seconds)". In 1.1 and 4.1 add "but for a failure that comes only in a later loop (1.12)".

**4. 4.1 tells the user of a changed decision instead of asking. The two texts contradict each other; whether you want to ask is yours.**
- 4.1 says that the user decided the error "for all that comes before the first test" and that the review made it narrower. Some runs that were to be refused now pass.
- The project memory (no-reconfirm-for-wording-fixes.md) says: "Still ask when a correction changes what was decided".
- Repair: ask before publishing, with your recommendation, and write the answer into 4.1. Otherwise write "not yet decided by the user" in place of "the user is told so with this block".

**5. Concept line 263, "when a hook adds or moves a test", says too much. Certain.** A move inside the group is no error (loop-in-group "5 passed"; 4.1 says it itself). Repair: "when a hook adds a test or puts one in such a place before the first test starts".

**6. A rule of 1.1 and 1.3 has no case: a test without a note at the second comparison goes by its node id and gets its note there.**
- Two changes break it, and by my reading of the projects no case notices either (I did not run all cases with them):
  - (a) `if not begun:` before the setattr at the end of `compare`;
  - (b) `begun and getattr(item, _TEST, (None, None))[0] is not item` added as a further reason for the first error.
- This case notices both in all three ways, tried in a copy of your project loop (b12.py): the trial gives "1 failed, 1 passed, 3 skipped", both changes exit 4.
- In sub/conftest.py, before the `add` branch:
```
    elif WHAT == "anew":  # another object in the place of each test, which has no note yet
        items[:] = [pytest.Function.from_parent(item.parent, name=item.name, callobj=item.obj) for item in items]
```
- At its end:
```
def pytest_runtest_setup(item):
    """With anew: gives all tests other node ids when the first one runs."""
    if WHAT == "anew" and not item.nodeid.endswith(" - shown"):
        for one in item.session.items:
            put(one, one.nodeid + " - shown")
```
- In cases.py: `"loop-anew": ("loop", MAIN, {"WHAT": "anew", "FAIL": "1"}, [], ["one", "n1", "n2"]),`
- `compare-own-group-at-the-start-too`, NOT NOTICED in breach-3.txt: your new loop-take does notice it. I ran it: exit 4 in all three ways, against "1 failed, 1 passed, 3 skipped" with the trial.

**7. Small**
- A test that a plugin starts by the hook before the run loop uses up the second comparison.
  - Started in a trylast `pytest_collection_finish`, with a plain run loop hook that then reverses the list: "4 passed" in the order late, main, setup, without a word; p7/t does the same. I know no plugin that does this.
  - Repair: `run._compared = False` after `run.compare(session.items, config)` in `pytest_runtestloop` (tried: exit 4), or a limit.
- README line 62 opens with "Configuration errors stop the run during collection"; the added errors end it later. Repair: "It is a configuration error as well, which ends the run after the collection, when a hook ...".
- 1.12, "so a test to which a hook gave another node id before it runs by its note" can be read as "before it runs". Repair: "so a test that got another node id before that loop runs by its note, without the error".
- 1.9: attempts/ notices the entry at 3657 only with -n (in one process nothing changes). Write "(attempts/ with -n 2)".
- 1.12, "the node id of the next one ... the crash is reported for that one": by reading, not run, with -n 2 it can also be the next test of another worker. Repair: "of one that has not started".
- expected.txt and the outputs in W/p7/u-out have no loop-take yet.

## Checked and found right
- **Plain run loop hook, right blocks and right `report.waves`:**
  - node ids of a setup and a main test swapped (either one failing), in one process, n1 and n2; all ids rotated, with a stopping group;
  - all tests with one and the same id, also with -x (one, n2);
  - copies in place of all tests with the originals renamed (one, n2), and a copy under the id of another group's test (one, n1).
  - Ids and places swapped together: the second error.
- **Other moments:** a wrapper outside of ours that renames each test at its start; an own loop of two passes with rotated ids; an own tryfirst loop after renames in `pytest_collection_finish`, as 1.12 says; pytest-rerunfailures 16.7 with swapped ids.
- **Crash:** a worker that goes down in the call of a renamed test is reported for the right test (n1, two forms).
- **pytest-loop 1.0.13, setup fails:** D3 "3 failed, 6 passed"; p7/t exit 4; p7/u "3 failed, 6 skipped" with right `report.waves`. With -n no test runs, with --no-waves as well.
- **Limits:** the plain hook of a plugin's module (one: exit 4; n1: never called). The limits on waves that are over and on a failed report in the controller agree with the code and my runs of the first round.
- **1.8 to 1.10:** 52 projects, 65 changes that each apply once, 39 entries that do not apply; repair.patch is the present one; items lines 599 and 621 and architecture line 89 say what the text says of them. Your outputs for the other versions differ from the main one only where a plugin is missing, in pytest 10's words for subtests, and in one race.
- **For the worker (your point 3):** nothing else is missing in 1.8 to 1.11 but what findings 2 and 6 and the attempts/ remark name.

## Not reached
- Sections 2 and 3, 4.2 and 4.3.
- The other architecture lines of 1.10.
- README lines 63 and 64: only read again, not run.
- The suite, the random projects and the whole of cases.py and breaches.py, as you asked.
