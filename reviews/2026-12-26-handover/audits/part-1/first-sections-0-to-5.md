# Audit of bb9cd80-after-handover.txt: head, sections 0 to 5 and 7

**Section 5 is not ready to hand over.** As worded:
- 5.1 lets tests of a blocked wave run, ends some runs with an internal error, and loses a failure with reruns.
- 5.2 can make one process and `-n 2` differ.
- 5.3 does not say which existing tests fail.

The other sections have small faults only. One open point was decided by nobody (15).

I audited the file of 10:42 KST (sha256 08c2fbf2…). It changed at 10:42 while I worked. I compared both versions and left out what that change settled.

**Runs:** Python 3.15.2, pytest 9.2.0, pytest-xdist 3.9.0; other plugins as named (the runs with schemathesis on Python 3.13). Everything is in `$SP/agents/audit-a/`:
- `run.sh CODE PROJECT ARGS` makes one run; the projects named below are in `proj/`.
- `trial/src` is D3 with your point-7/changes.patch ("your trial").
- `trial3/src` is the rule of 5.1 word for word.
- `trial8/src` is my own form. Take it as evidence, not as text to use.

## Section 5, heaviest first

**1. 5.1, second change: the worker still runs the unknown test. Certain (run).**
- The block lets only the controller act. In the worker, plugin.py:288-291 and 312-314 let a test without a known wave pass. So it runs in a blocked wave, and also as a parked test that the end of the run releases.
- Real anyio 4.16.0, your trial, `-n 2`: "no tests ran", exit 4, but the body of `test_b` (wave main) ran while setup had not finished. In one process it did not run. Project `blocked` does the same, also with `-x`.
- This is against concept lines 235 and 236. No case in the list shows it, because the exit code is right.
- Words: "The worker does not run such a test: it fails at the very start of its setup, before any fixture and whatever the verdict, also when the end of the run releases it. The cases look whether the body ran, for a test of a blocked wave and for a parked one."

**2. 5.1, second change: "when a worker starts such a test" is too late for some hooks. Certain (run).**
- Some hooks run between pytest-waves' and pytest-xdist's `pytest_collection_finish`: tryfirst in the root conftest, or plain in a conftest of a subdirectory. They change the list before it is sent.
- `_plan` (scheduler.py:292, 298) then ends with KeyError, exit 3, for rename, add and replace alike (`a-first`, `a-sub`). One process gives exit 4. "After pytest_collection_finish" also has two readings.
- Words: "The controller looks at the workers' list before it hands out a test, after the stop for collection errors, and at each start after that. Each of the three hooks is a case before and after pytest-xdist's own hook."

**3. 5.1: the two changes contradict each other when a changed node id stays and the test runs again. Certain (run).**
- Project `stays`: an autouse fixture changes the id for good; pytest-rerunfailures 16.7, `--reruns 1`, your trial.
- One process: "1 failed, 1 passed, 1 rerun". Main ran although setup failed, and the second attempt has no `report.waves`. With `-n 2`: exit 4 in the middle of the run.
- The listed case only has an id that is set back.
- Words: "A start under a node id that a report of the running test had is another attempt of that test: no error, and its reports count for it, in both ways. The error is for a test's first start alone." Add the case.

**4. 5.1 speaks of reports alone. Certain (run).**
- The verdict, the stop, the parked test and the skip note are looked up by `item.nodeid` too (plugin.py:289, 312, 324, 326, 329, 357).
- `wrapsetup`: a conftest wrapper of `pytest_runtest_setup` renames the test, and a test of a blocked wave runs in both ways. Renamed in a wrapper of `pytest_runtest_protocol`: one process runs it, `-n 2` ends with exit 4.
- One rule closes this together with 1 (in the worker), 3 and 9: "The process that runs the tests knows a test by its object. At the classification it notes on each test its node id of that moment, and looks everything up by that note. An object without a note counts under its node id if that was classified. Otherwise it is the unknown test."
- `trial8` does this. My projects come out right and alike in both ways, except for 9's last point and 10b.

**5. 5.2: "before other plugins see it" does harm if done in the existing hook. Certain (run).**
- That hook is plain. Left so, a subdirectory's conftest sees the report without the attribute (`anew-sub`).
- Made tryfirst, it also counts too early. In `turned`, a conftest turns a known failure into a skip. One process then gives "2 skipped" (main blocked), `-n 2` "1 passed, 1 skipped". D3 gives the latter in both.
- The two lines also give a wrong value. The makereport wrapper has already taken the skip note, so a setup report made anew says `"skip": None` for a blocked test (`anew`), against README 84.
- Words: "The attribute is set in a tryfirst implementation of its own (`specname`, with a method name that begins with `pytest_`). The counting stays where it is. The skip note stays until the setup report has come there. Hooks that still come earlier are a limit beside that of item 19. The test runs both ways and has a skipped test."
- Item 19, answer 6 (items line 357) is the user's and rejects setting the attribute in that hook. It needs a dated note, and architecture 73, 75 and 141 change.

**6. 5.3: tests and entries that change are not named. Certain (run).**
- With the rule in a copy, all 8 cases of the tests at tests/test_whole.py:4836, 4896 and 4911 fail. The last two then test nothing. readers/whole2.txt line 59 says so; findings.md does not carry it.
- The entries at tests/mutation_check.py:6146 and 6175 lose their effect (CLAUDE.md: remove). Look at 5192 again.
- Name these in 5.3. Also say that the message gives each group's wave, since two module groups can differ by that alone.

**7. 5.1: "right in every case below" is too much, and the rule on a report outside every test has no case. Certain (run).**
- Your trial never clears the running test, does not check that it has started, and needs `report.node`. Its message does not say what to do. No record shows runs of "adds one", "renames one" or `--no-waves`.
- `outside`: one process counts such a report for the test before it. `-n 2` ends with AttributeError, exit 3.
- `crashname` (a `pytest_handlecrashitem` hook renames the crash report): KeyError, exit 3.
- The rule cannot hold for a report made in a worker. pytest-xdist's own assertion (xdist/remote.py:304) ends that run, also with `--no-waves` (`outside-worker`).
- Words: say what the trial lacks, and "no internal error of pytest-waves". Cases: one process; a plugin of the controller, whose report has no `node`; the renamed crash report.

**8. 5.1, case "with --reruns 1": your project proves nothing. Certain (run).**
- In point-7/rerun no second attempt ever comes: "2 failed, 2 passed, 1 skipped", no "rerun", and no rerun with `--no-waves` either.
- Words: "The test fails itself as well, so that it is run again. Expected: a rerun is reported and later runs."

**9. 5.1: "and its pytest_runtest_logfinish". Certain (run).**
- In the controller a test ends with its completion event, after the whole protocol. A failure reported between logfinish and that end counts with `-n 2` and not in one process (`late`, `trial3`). An id that stays changed also makes logfinish carry another id than logstart.
- Words: "from the start to the end of its pytest_runtest_protocol". The price: a check that a conftest makes in its own logfinish then counts for that test in one process.

**10. 5.1: two missing expectations. Certain (run).**
- a) A collection error beside a replaced test (`collerr`): one process exit 4, `-n 2` exit 2. README 64, concept 185 and architecture 106 let a configuration error win. Either the run ends as now in both ways, or the difference is kept and named in README 64 and item 28.
- b) A test added after the list was sent never starts with `-n 2`: exit 0, no word. The list expects the error there. Say what is expected.

**11. Section 5: places that change with it. Certain, the last one a doubt.**
- README 62 begins "Configuration errors stop the run during collection", which is not true of the second change.
- CHANGELOG: the first change needs its own "Fixed: … since 0.1.0" entry. The block asks for entries for the errors only.
- Architecture 10, 30 ("six configuration errors"), 31, 32, 61, 66, 67, 70, 90, 105 to 107, 111 to 114, and the section 4 rows of the run hooks.
- Concept: no place is named. By item 25, decision 4, both errors would need a sentence in §7.1 and in the list of line 185, in words that the user approves.

**12. 5.1, first change. Certain, low.** "In a worker for `report.waves`" leaves out the stop of the group, which the worker makes itself (plugin.py:327).

**13. 5.3 against item 25, line 603. Certain, low.** Rejected there: an error that "would come and go when a test is renamed or moves to another wave". 5.3 is such an error. Add a dated note on why tests differ from files. Items 706 and architecture 31 ("Nor is it an error where two tests have one node id") change too.

**14. Doubts on 5.1**
- "Renamed it after that" goes beyond what the user was asked. The hand-over and points.md speak of a test that "came into the run".
- With `-n` the error can cut off other tests. In `cut` it stopped a test running in the other worker about five seconds later, with no report of it. The worker knows before its first test and could tell the controller.
- How does the message know that it is anyio, and what does it say for other hooks?
- A hook that only reorders tests stays silent. In `swap`, one process runs main before setup, and `-n 2` leaves a test out. Is that a limit to record?
- With pytest-robotframework, the check in one process is probably not reached, since its run loop comes first (hand-over, section 8).
- Neither 5 nor 7.3 asks to run the sets of real plugins again, though the second change makes errors of runs that pass today.

## Sections 0 to 4 and 7

**15. Hand-over point 11, third part. Certain.** Leaving README 60 and 63 and concept §4.3 and §7.1 as they are is in neither points.md nor the block. Items 551 and 678 would go on saying "for the user to confirm" and "to decide". Ask the user, or mark it as the reviewer's.

**16. Section 2, "in place of 'Undecided'". Certain, low.** D3 has the same in other words at items 666, 667, 670 (twice), 675, 678, 700 (twice), 703, 706, 707 and 715, and at architecture 31, 39 and 55.

**17. 2.8, README 60. Certain, low.** The same sentence stands in the unreleased CHANGELOG line 6, and close to it in concept 136 (first half) and items 178.

**18. 3.7. Certain, low.**
- For entries 417, 15 and 483 findings.md gives no new change, only a new name or "out".
- For plugin.py:1106 and classify.py:704 I found no sentence in the documents, for plugin.py:1008 only records. CLAUDE.md then says "remove the code". Say that they get a sentence, or why the test is wanted anyway.

**19. 4.2, "the four sentences". Certain, low.** Five are contradicted (items 410, architecture 35, 36, 41, plugin.py:636). Items 707 is the list that lacks decision 17. Items 410 is a rejected alternative of the user's decision: a dated note, not a correction.

**20. 1.3, "The user was told of this push". Doubt.** I found no source for it in the review folder. It also replaces "do not push" (hand-over block 2.3) and "Push when 6.1 to 6.3 are done" (block in force), which the head does not say.

**21. Small, certain**
- 1.1: the implementer's plan and architecture have uncommitted waiting texts. Only plan 178 and 191 may go into the first commit.
- 7.5: "its entries by name" belong to 6.2 of the block in force, not to 6.5.
- 0.2: H4's test does not "prove nothing"; it misses the weaker repair. H11 is listed among "the smaller ones" but comes before the push.
- 6.1: notes.md says that two of the three boards run from an SD card.

**22. Not carried, low.** Hand-over section 8 (pytest-sphinx, robotframework's `--waves-plan`, suggestions.md) and the seven failures with pytest 10 dev. One sentence, "for a later round", would do.

## Checked and found right
- 2.1 to 2.9 against the end of points.md: decisions, rejected alternatives, and the wording of 2.8.
- The line numbers in 1.1, 3 and 4.2; 1,183 tests; the times and the 19 minutes; the ten jobs; the counts of H7 and H10.
- `h1/no-bytecode.patch` does what 1.1 says and does not disturb the warm-up run of 6.6.
- `anyio_mode=auto` works in both ways. `--no-waves`, and a run that pytest-waves leaves alone, stay clean with your trial.
- The check for two files comes before the place of 5.3's check, so its better message wins. `--keep-duplicates` is one group (read, not run).
- 4.1, 4.3 and 7.2 agree with decision 1. The sweep in 1.2, 2.7 and 7.3 now agrees.

## Not reached
- Section 6, beyond contradictions.
- The runs behind H2 to H10 were not repeated.
- Nothing of mine ran with pytest 9.0.0 or pytest-xdist 3.8.0.
- Only the three named tests were run against 5.3; others may change too.

Nothing of mine is running, and I wrote only below audit-a.

