# The audit of section 1, 4.1 and 4.2 of the form of 16:00 (2026-12-26)

## What became of the findings

| | What became of it |
| --- | --- |
| 1 | Taken in: the repair, as the auditor has it, and 1.3; the projects `same-id-shown/` (also with a group that stops). |
| 2 | Taken in: 1.8, and a case for each rule that no case showed: the names that end in `like-380` (1.2, 1.3), `first-*-n1` (`_plan`), `report-id/`, `inner/`, `parked/`, `crash-shown/`, `report-of-other/`, `other-id-back-later`. 47 changes of the new form that break one rule each (`../../point-7/breaches/`): the cases notice every one. The condition for a start with an unknown node id is out of the trial, and so are two more that no case could show (that the controller reads the error only from a worker that ended without one, and that the setup of a test drops an older note of a skip). |
| 3 | Taken in: 4.1 and 1.12, with the auditor's words but for small changes. |
| 4 | Taken in: the repair, as the auditor has it, and 1.3; the project `copy/`. |
| 5 | Taken in: 1.12. |
| 6 | Answered by the words of 3. |
| 7 | Taken in: 1.7 and the message of the trial. |
| 8 | Taken in: 1.2, 1.12 and 4.1. |
| 9 | Taken in: 4.1 (line 184). |
| 10 | Taken in: 1.12. |
| 11 | Taken in: 1.12; the case `other-id-back-later` shows it. |
| 12 | Taken in: 1.12; the case `crash-shown-setup` shows it. |
| 13 | Taken in: 1.3 ("around another test") and 1.12. |
| 14 | Taken in: 1.10. |
| 15 | Taken in: 1.6. |

Beyond the findings the reviewer changed one rule of 1.4 after this audit: in one process a failed report of something that is no
test counted for the test that ran, and so could block the later waves, while with -n it counted for none. Now it counts for none in
both ways, as at bb9cd80: only a report that pytest made for a test, which `report.waves` shows, counts for the test that runs when
its node id says nothing. `outside/` shows it in both ways and is no limit any more.

## The report

AUDIT of $W/rev/part2-new.txt: section 1, 4.1, 4.2

**Result.** Nothing makes the worker build the whole thing wrong. Two points in section 1 need a change before sending (findings 1 and 2), and two public sentences are untrue (finding 3).

**How to rerun.** A = $W/agents/audit-p2-d (my folder, kept).
- `cd A && python3 -B mine.py cases/X.py WORD --codes D3,Q,F,F2 --modes one,n1,n2`
- "one" = one process; Q = the trial.
- Unless said otherwise, my projects have wave setup (test_a1 passes, test_a2 fails) and wave main (test_b1, test_b2).
- Everything was run on pytest 9.2.0 + pytest-xdist 3.9.0. I am sure of each finding unless I say otherwise.

## FINDINGS

**1. (serious) 1.3, "An item without a note counts under its node id if that was classified": the trial loses such a test when its node id changes after its start.**
- Shape: a hook puts a new `pytest.Function` with the same node id in each place, and an autouse fixture then changes the id.
- `cases/b.py object`, Q one: "1 failed, 3 passed", so b1 and b2 run though setup failed. Q -n 2: "1 failed, 1 passed, 2 skipped" (right).
- With `stop_on_failure=True` the group does not stop, in either way.
- Cause: the wrapper keeps the item, and `_test_of(self._running)` reads the present node id again.
- In random projects with a change before the first test, this was the only kind that broke a rule (`before.py 200 560 main Q`).
- No case of expected.txt shows it, so a worker who takes the trial's code never learns it.
- Repair (code F, `A/fix/src`), after the raise in the wrapper: `if test is not None: setattr(item, _TEST, test)`. It is right in all of these cases and in both ways, and the review's 73 cases stay as they are.
- Words: "An item without a note gets one when it starts, under its node id if that was classified, since a fixture can change the id afterwards." Name the shape in 1.8, once with `stop_on_failure`.

**2. (serious) 1.8, "from expected.txt each kind of case, in both ways" and "One entry at least for each rule of 1.1 to 1.6": some rules have no case there, so their entries survive.**

I broke the trial in 47 ways, one at a time, and ran the 73 cases without the four racy ones (`mut.py`, `mutlist.py`). These breaches went unnoticed:

- **1.3, the text in `config.workeroutput`.**
  - Not noticed with 3.9.0, where the output of start/ is the same with and without it. Noticed with 3.8.0.
  - The full check runs with 3.9.0, so this entry is SURVIVED there, and by plan line 200 the user must decide during the check. Your 2.4 names only the two entries of plan line 204 for 3.8.0.
  - Way out (tried on start/, start-waves/, start-inner/, own/): the test's conftest has `def pytest_testnodedown(node, error): if error is None: node.workeroutput["exitstatus"] = 0`, as a stand-in for 3.8.0. With 3.9.0 the trial then gives exit 4; without the rule it gives exit 3, or a hang for start-waves/.
- **1.2, the error of `_plan`.** Seen only with `-n 1` (exit 3 KeyError, 12 of 12 runs). With `-n 2` it was noticed in 0 of 160 runs, on 3.9.0 and 3.8.0.
- **1.4, "or one that was not classified", in the test's own process.**
  - Only outside/ shows it, which 1.12 wants without a test.
  - The likely real shape is missing: a `pytest_runtest_makereport` wrapper that sets `report.nodeid`, the known recipe for names that are not ASCII. `cases/u.py`, and `cases/v.py` with pytest-html 4.2.0.
  - One process: D3 "1 failed, 3 passed", Q "1 failed, 1 passed, 2 skipped". With -n it is limit 1.
- **Four more in `cases/t.py`, each right on Q and wrong without the rule:**
  - "afterwards the one that ran around it": `inner-then-renamed`, one process.
  - The parked test goes by the note: `parked-renamed-x`, `-n 2 -x`.
  - `report.waves` goes by the note when the id is another test's: `other-id-waves`.
  - A report marks its test as started: `crash-call-renamed-before`, with -n.
- **1.4, "with any other node id it counts for the test that was classified under it", in one process:** `report-of-other` in `cases/t.py`.
- "A start with an unknown node id is ignored" cannot be shown at all: without the condition nothing changes.

Also, 1.8 and 1.12 contradict each other. "Each kind of case" includes outside/, outside-worker/, own-loop/ and gone-after/, which are limits "without a test".

Words: "from expected.txt each kind of case but those of 1.12, and for the rules that no case there shows: ..." with the list above.

**3. (serious, untrue public sentences) 4.1, README 62 "and so is one that a hook adds while tests run"; concept 263 "A test that a hook adds only while tests run is the same error, and the run ends before that test".**
- `cases/j.py`, `session.items.append(new)` during the first test: with -n 1 and -n 2, exit 0, "4 passed", and the new test never runs, without a word. In one process, exit 4 comes only after all four tests.
- Random projects (`late.py 0 700 Q`), 44 runs per mode in which the hook did add a test:

| Outcome | one process | -n 2 |
|---|---|---|
| configuration error | 30 | 3 |
| internal error of pytest-xdist | 0 | 14 |
| exit 0 without the new test | 5 | 11 |
| exit 1 without the new test | 9 | 16 |

- A test put in again under a classified id is no error (`cases/a.py late-again`; swap and copy are alike). One process: order a1 b1 a2 b1 b2. -n 2: exit 0, "3 passed", and the failing a2 is left out. D3 does the same.
- README words: "A test that a hook adds, gives a node id that no test of its group has, or puts in a place that is not its group's, after pytest-waves has put the tests in order at the end of the collection, is a configuration error as well, reported before the first test runs, and so is a new test that a hook adds while tests run, when it starts."
- Concept words: the same condition in the second sentence, then "A new test that a hook adds only while tests run is the same error when it starts, and the run ends before it."
- New limit for 1.12: a change of `session.items` while tests run. pytest and pytest-xdist go by the place in the list, so tests can run where they stand, run twice or be left out. With -n, a test added at the end is never run, and one put in at or before the running place ends in an internal error of pytest-xdist.

**4. (serious in a rare case, worse than D3) 1.3: the note travels with `copy.copy`.**
- `cases/a.py late-copy-renamed`, a copy of b1 with a new id put in while a1 runs. Q -n 2: exit 0, "3 passed", a2 never runs (D3: exit 3). Q one: "1 failed, 4 passed" (D3: "1 failed, 2 passed, 2 skipped").
- Architecture line 138 already knows that a copy has the attributes.
- Repair (F2, `A/fix2/src`): the note is `(item, nodeid)` and counts only if it holds this very item. That gives exit 4 in all three modes, and the 73 cases are unchanged apart from a race in gone-after.
- Words: "The note belongs to that one item: a copy made by `copy.copy` has the attribute but does not count as noted."

**5. (small; the present README words are untrue for it) 1.12, third limit: more run loops than named, and more than moved tests.**
- A plain `pytest_runtestloop` in a conftest comes after ours (`loop-plain-*` in `cases/a.py` and `cases/s.py`). A reversed list runs as b2 b1 a2 a1 without a word. An added test gives exit 4 only after all the others in one process, and exit 0 without it with -n.
- pytest-asyncio-cooperative 0.40.0: exit 4 only after every test ran.
- pytest-robotframework 4.7.0 in one process with an added test: exit 3, its own internal error, which quotes ours.
- Words: "a run loop of its own, or a hook of the run loop that comes after ours, such as a plain one in a conftest, pytest-asyncio-cooperative or pytest-robotframework: the comparison is not made or sees the list before the change. A moved test runs where it stands without a word. An added one ends the run only when it starts, with pytest-robotframework as its internal error; with -n it may not run at all."

**6. (small) 4.1, README 62, "gives another node id ... between `pytest_collection_modifyitems` and the first test": no error in two cases.**
- The id is that of a test of the same group (`cases/d.py plain-id-of-mate`).
- The hook is a `pytest_collection_finish` that comes before ours (`wrap-before-*`, and `sub-finish-*` in `cases/s.py`, a tryfirst one in a conftest below the root).
- The README words of finding 3 cover both.

**7. (small) 1.7, second message: it can name a test that no hook touched.**
- a2 gets the id of b1: the message names b2. a1 put in beside itself: it names a2.
- Words: "this test is not in a place of its group: after pytest-waves had put the tests in order, a hook moved a test, put one in once more, or gave one the node id of a test of another group".

**8. (small) 1.2, "With collection errors the run ends as now, exit code 2, in both ways".**
- With `--continue-on-collection-errors` plus `--collect-only` or `--waves-plan`: D3 exit 1, Q exit 4 with the new error (`cases/e.py`).
- With a collection error in one worker only, Q can end with exit 4 (`cases/n.py`, a race).
- So README 64's "except the one for ..." and concept 185's "looked for only when the tests begin to run" are not quite true.
- Words for concept 185: "which is looked for only in a run that the collection errors do not stop".

**9. (small, public) 1.10 does not name concept lines 184 and 187.**
- In start/ the run ends with "2 passed" and test_c has no outcome. Line 187 says every selected test has one apart from two cases.
- Words for 184: "or because a configuration error ended the run while tests ran (§7.1)". Line 187 follows from it.

**10. (small) 1.12, limits 1 and 4, "with --no-waves as well": there the run can also pass without a word.**
- `cases/c2.py`: outside-worker with --no-waves gave exit 0 in 1 of 6 runs. A report with a changed id gave exit 0 "no tests ran" in 1 of 6. gone-after with two tests gave exit 0 in 12 of 12. With the waves, the first two and gone-after itself always gave exit 3.
- Words: "... with --no-waves as well, where it can also pass without a word".
- Limit 1 can name real shapes: pytest-rerunfailures `--reruns` when a fixture changes the id and gives it back, the recipe of finding 2, and a test run inside another (own/).

**11. (small, as D3) 1.4, "with any other node id it counts for the test that was classified under it": a limit that is missing.**
- A fixture gives a2 the id of b1 and gives it back; pytest-rerunfailures 16.7 `--reruns 1`, one process: "1 failed, 3 passed, 1 rerun", so main runs (`cases/m.py other-back-reruns`).

**12. (small, as D3) A crash in the setup of a test that got another id before its start.**
- With -n: "worker gw0 went down with no test running on it", against README 76 and architecture 90. It follows from ignoring the start. Record it as a limit.

**13. (small) 1.3, "also when a plugin runs it inside another test by the hook": not from inside a phase.**
- pytest takes the error as that phase's failure (`cases/a.py own-in-*`). One process: exit 1, and a2 still runs. With -n: exit 4 only at the end.
- Say "around a test, not inside one of its phases", or record a limit.

**14. (small) 1.10, places.**
- The decisions on points 7 and 8 stand in new text of item 28, and "that word goes" is said only for 357, 603 and 706.
- Also not named: architecture 98, 137, 138 and the list of tests in its section 6.

**15. (very small) 1.6, "for both groups, the kind".** The trial's `title()` says the kind only for named and file groups ("the group 'test_m.py' of wave 'setup'").

## RIGHT
- **Places:** those of 1.9, 1.10, 4.1 and 4.2 are at bb9cd80 as named.
- **"Bugs since 0.1.0":** v0.1.0 and v0.2.1 behave as D3.
- **Limits:** 2, 5 and 6 are true; 1, 3 and 4 as qualified above.
- **1.8:** it can be done with pytester as the existing tests are.
- **Options, Q as it should be:**
  - all `--dist` values, several `--tx`, -n 0/1/5
  - -x, --maxfail, --stepwise, --ff, --nf, --lf, --setup-plan, --keep-duplicates, junitxml
  - shouldstop, Ctrl-C, and crashes apart from finding 12
- **About 25 real plugins:** Q equals D3 where nothing changes the tests.
- **No run hung on Q.** In 200 random projects Q was worse than D3 in none.

## NOT CHECKED
- The whole suite and the mutation check; sections 2, 3 and 4.3; Windows.
- My shapes on the lowest versions, and most of them on 3.8.0 and the development version.
- pytest-forked 1.7.5, which fails with pytest 9.2.0 even with --no-waves.

I read the outcomes of the earlier audits only at the end. None of these findings is answered there.

**Limits outside these points, on D3 too:** pytest-asyncio-cooperative runs its async tests outside the waves and with -n ends in a KeyError of pytest-xdist; pytest-retry 1.7.0 ends in a KeyError of its own when a node id changes. Both happen with --no-waves as well.
