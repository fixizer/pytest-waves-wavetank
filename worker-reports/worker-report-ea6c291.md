Worker's report of ea6c291 "Take in the review of 2884f2d before the full check" (relayed by the user, 2026-12-15 or 16).
The first lines are the worker's progress notes; the report proper begins at "## Review of 2884f2d".

Both reviewers stopped at the 5-hour usage limit (it resets at 15:40 KST). First I'll check whether they left processes or check directories behind, and read what they found before they stopped.

Nothing was left behind, and the limit has reset (it's 16:23 KST). I'll read what each reviewer had found so far.

Both reviewers hit the usage limit, but the part reviewer's partial results show the new script passing cases 1.1, 1.2 and 1.3. I'm reading the rest of its findings next.

Part reviewer results look right across 1.1–1.8, with the 1.7 helper refusal just a collision with the records check. I also found my own wording bug: the git-unavailable message wrongly says "the tree is not clean"; now reading the records reviewer's log.

The records reviewer flagged case F21 as a part that can't get a state, with no lines counting toward it, yet the script exits 0. I'm checking the details now.

The F21 exit code 0 is correct under the plan's rule, since the later full run in that record settles the earlier entry. The one real defect is mine: with git missing, the tree is wrongly reported as not clean, so I'm fixing it to report the tree as unread instead.

Before deciding whether to resume the reviewers, I'll rerun the records reviewer's own case sets myself. They need no parts, only its generated records, so they show its findings in full.

Two more cases differ from the reviewer's expectations: `M04` in its first set (exit 0, expected 1) and `failed-output-among-records` (exit 2, expected 0). I'll look at how each was built.

Both differences need a closer look. First `M04` from the first set, a part run again and cut off after its control: I'll read the records script's full output on it.

The `again.txt` on disk belongs to the second set, so its exit 1 is correct. The same item appears twice in both lists, which is a defect in my output, and I'm tracking down why.

The doubled lines came from overlapping ranges in my sed command, so there's no real duplication. M04 is a part run whose record was cut before its control, and my script skips it silently (exit 0) because of the rule for entries without a line; I'm checking what commit 2884f2d did with that rule.

Commit 2884f2d has the same skip condition, and the plan treats that behaviour as intended, so I'm leaving it in place. Exit 0 still can't mask failures, since unrun or failed parts are listed under "to be dealt with", and I'm now checking whether the plan mentions this exception.

The plan does not state that exception, so I'll add it, worded as the script behaves.

`control_ok` means only that the control line says `ok`, whatever its number of tests. I'll correct the plan text to match.

A reading that fails on a file can leave its output beside the records, which makes the next reading over the directory fail on it. The plan says the script leaves out its own output, and that exit-2 output counts, so this is a defect; I'm checking what the script prints on exit 2.

I'll make the script recognize the first line of each of its outputs, including those of a reading that could not do its work.

The reviewer's clone is no longer clean once the script is copied in, and the records script now refuses that, as decided. I'll try the case in a throwaway clone where the change is committed.

Failed-reading output is now omitted with a note, since exit 1 only reflects the throwaway clone's own commit. Next I'll commit locally with both fixes, verify the identity and tree, and start the test suite on that commit.

The docstring line I changed in `scheduler.py` is now longer than the lines around it. I'll re-wrap the paragraph, then check that every entry of the mutation check still applies once.

Both list checks pass: on the tree, and against 2884f2d (src/ has the same syntax trees; only the docstring of `scheduler.py` differs). I'll make sure no other document quotes the old wording.

The two documents already say it plainly ("waits for the wave of those tests"), so the docstring now agrees with them. Committing locally (not pushing yet: the trials come first).

Committed locally as f530849 (fixizer, no trailer). Now the test suite on the commit, in the background.

While the suite runs, I'll resume the two reviewers for the code reading they hadn't finished. They must run no part now, because my trials will run on this machine.

Both reviewers have resumed. Now the trial clones for f530849 (and the 2884f2d clones in a shared directory).

The clones are as intended. The clock trial (q) runs no part, so it can go now: the new helper's `limits`, and the same clock cases against the 2884f2d script.

The new script passes all 18 clock trials, while the old 2884f2d script gets the wall-clock cases wrong. I'm waiting for the suite to finish before running the part trials.

The test suite is running (about 6 minutes), and while it runs I'm fixing trial (i), since the bad-named process has to appear after the part starts or the 2884f2d script fails earlier.

I'm next running a single driver over every trial in sequence, and first I'm adding a check of what the script's main thread is blocked on during trial (m).

On f530849 the suite gives 592 passed, none skipped (pytest-xdist 3.9.0). Before the trials start, I'm checking that nothing else is running a check and that `/tmp` has room.

The trials are running in the background, about an hour in all. While they run, I'm bringing my memory note of this round up to date, in case the session is cut off.

The first trial runs behaved as planned, with exit codes 124, 143, and the state file written or listed in the expected cases. I'm now adding one records test for the unsplittable `command:` line.

Fixing a slip in case 2.4j. The first 15 characters of the exit-code line's time can stand earlier in the record, so the cut has to be placed at that line itself.

Before the cases run, I'm checking in the code how a STALE line from a run that can no longer get state is handled, since the plan doesn't settle it.

The code matches the block's intent: a STALE line from a voided run is skipped but still reported, not named. I'm correcting the expected outcomes for 2.1d and 2.12f to account for a later named run of entry 2.

Trial (d) is in its 70-second stop. Meanwhile I'm writing the step that reads each record of this round's part trials with the records script of the same commit, as last round's records trials did.

The monitor will report each step. Meanwhile I'll read in detail what the first steps wrote.

The second `left` line of (b5) repeats the first state of its record, because my helper prints from the first state in the file. I'll read the second state directly.

The check confirms the second state shows no processes, so the display glitch in my helper is cosmetic and the report will read the left-*.txt records directly. I'm leaving the scripts alone while they run.

The 70-second stop got its own gap mark (75 s, samples 71.9 s apart), and the two runs that started right after the resume are flagged as starting while the script was idle. Only the run after those two counts toward the result.

Trials (g) and (h) passed, and every refusal case for (f), including the new hidden files, now refuses as it should. Trial (i) runs next with the new script.

The part reviewer reported one defect and two smaller points, all within this commit's scope. I'm checking each against the code, starting with the Ctrl-C exit behavior.

Both D1 and D2 in the commit scope are being fixed, with D3 too, and since the test files change, I'm stopping the running trials to restart them after the amend.

Nothing is left. Now the three fixes. First D1, in `main()` of `tests/mutation_part.py`:

The plan's "128 + N after signal N" is right as it stands: a shell shows a death by signal N as 128 + N too. Now D3, in the helper's `conditions`:

Next, the document scripts and the list check, then the amend.

Before amending, I'll rerun the part reviewer's D1 reproduction against the fixed script.

Exit 130 comes from bash stopping the script after a SIGINT, which is the new behaviour working as intended. I'll run both versions under a Python launcher to compare the return codes.

The f530849 variant was never written, because bash had stopped. Writing it and running it again:

The fix is confirmed: the process now dies of SIGINT like any Python program, instead of returning 3. I'm amending the commit to add a line about that.

Amended: cc60e5f. The suite runs on it now, and the clones for cc60e5f are made in the meantime.

Clones ready. The helper changed, so the clock trial runs again on cc60e5f; it starts no part.

(q) on cc60e5f: 18 of 18, and 1 of 3 for 2884f2d as before. Waiting for the suite before starting the part trials.

The suite on cc60e5f has finished and the records reviewer's report has arrived, listing five defects outside the normal path. I'm checking the suite result first.

592 tests pass on commit cc60e5f, and since the commit will change, I'll run the suite once more at the end. Next I'm checking each defect against the code, starting with the reader's handling of the script's lines and of cut pieces of a state.

I've read the reader's code for each point. Now the record of an older script that the reviewer names, so that its first line is recognized correctly.

Records from commits 32206b2 and 696098a begin with "state before" and have no command line. Five defects are confirmed in section 2, none touching the normal path, and the reviewer's corrections on F21 and M04 agree; I'm starting the fixes with the part script.

Now the module docstring, the reason texts as constants, and `_run` using them.

`limits` still gives 18 of 18. I'll also check that the new `_run` writes exactly the same text as the old one when every reason holds at once.

The new code writes exactly the same text in all six combinations. Now the reader. First, which runs count as "in the rules":

I'm taking STALE lines from every started run of the check's commit that was neither an option-started run nor a trial, since the reviewer's fix for defect 2 is right. Next I'll apply the reader changes.

Now defect 2: lines STALE from every started run of the commit of the check, except those started with the option and trials.

The code changes are in. Now the docstrings and the plan, for each change. First, finding the sentences to update:

Both reviews found defects in the part and records scripts, and I'm fixing them before the trials run on the final commit. Code fixes are done, and I'm updating the plan, then amending, rerunning the suite, and starting the full trials.

Docs and docstring are updated and the three doc scripts pass. Next I'll set up a throwaway clone with the fixed scripts committed, then rerun the ~110 reviewer cases against f530849's reader.

Three exit codes changed as the fixes intended, and the other fixes leave theirs alone; I'll check those outputs directly next.

U3 now shows as a run started with the option instead of "no state before". Next I'm checking U3b's command line and `describe()`, since it's only described as started with the option.

The reviewer's U3b record uses a normal command line with `--start-anyway`, so only that option can be checked there, and the fix does behave as intended. I'm adding my own cases for a real helper record and for an option run whose earlier states aren't read, then I'll look at the indentation cuts, the glued state, and the record of 32206b2.

The indentation cuts now report their state through the `--state` form, and the glued state gets its own message. I'm confirming the process is reported for indent-1 and -2 next.

All five records defects are fixed and verified on the reviewer's cases. I'm next writing a small tmpfs trial for the part-script half of defect 1, run against both the new script and 2884f2d's.

The fix works and the cut line now gets its mark, but f530849 still joins the next line to it, so I need to close the descriptor before unmounting and fix the writer in 2884f2d. I'm also removing the three empty mount points it left behind.

2884f2d has no `RecordError`, because its writer lets the `OSError` through. Adapting the tool:

Here the file object was collected as soon as the old writer had taken its descriptor number. Keeping a reference to it:

The glue trial shows the defect in both earlier versions and the fix in the new one, so I'm adding it to the trial driver along with my own records cases for the five new fixes.

Now the glue trial goes into the driver, for the commit and for 2884f2d.

I'll amend with all these fixes and update the commit message to match.

Amended again: ea6c291. The suite runs on it now; meanwhile the list check and the trial clones.

The list check passes on ea6c291 and against 2884f2d. The clones are made. The clock trial (q) on ea6c291 runs now, since it needs no part:

(q) on ea6c291: 18 of 18; 2884f2d gets 1 of 3. Waiting for the suite, then the part trials start.

The suite on ea6c291: 592 passed, none skipped. The machine is free. Starting every part trial on ea6c291 and on 2884f2d, with a monitor on the steps.

While the trials run (about 70 minutes), I'll bring the memory note up to date with the new commit.

While the trials run, I'll collect the places changed in the documents, for the report, from the diff of 2884f2d and ea6c291.

The steps through (k) are done. I'll read what (j) and (k) with the new script showed.

Checks (j) and (k) behave as intended: a second run on a running part is refused with exit 2, and parts started beside the readers, editor, pathspec or shell are not refused, though a Python part started via nice, taskset or timeout still is. I'm now waiting for the base records of the records trials.

The "No space left on device" events are the expected ones, from the record-fills and glue trials. The base records are done (08:29). I'll check them before generating the records cases.

The base records are complete and the narrowed check exits 0. Case 2.4d needs a record of the full clone, which only trial (a) writes at the end, so I'm deriving it from part 1/3 of the base and the report will say so.

`ENTRY` was compiled without `re.M`, so `search` over a whole record finds nothing. Fixing the generator:

88 cases are generated. Running each with the reader of ea6c291 and, converted to the 2884f2d format, with the reader of 2884f2d:

The runner works; I'm switching the summary to a compact table per case, with exit codes, entries to rerun, entries reported, and the verdicts line for both readers.

Most rows match the rules, but my expectation for 2.12a was wrong, since that run stops before its control and belongs under "to be dealt with". I'm confirming this from its output next.

Some results disagree with my expected outcomes: 2.2c and 2.6a exit 0, and 2.2a's old reader names the entry where the review's S01 does not. I'm checking my case files to see whether they match what I intended, starting with the failing-test lines in 2.2c and 2.6a.

The test generator's failing-test pattern was off by one space, so `set_verdict` kept the old failing tests and cases 2.2a, 2.2c and 2.6a came out wrong. I'm fixing the pattern and regenerating all the cases.

The case files now say what they mean. Running every case again:

With the corrected cases, points 2.1, 2.2 and 2.6 now match the rules and confirm the old behaviour, such as S01 where the new reader exits 1 while 2884f2d exits 0. I'm working through the rest of the table next.

Two checks remain: 2.12a needs its control named, and 2.4d needs its run marked as not started. The tally fix shows in 2.2c, where the old reader double-counted entry 2. I'm reviewing the remaining details in the outputs next.

Step 2.12a matches the plan: the rerun still holds entries 2 and 3, and the missing control is still listed under open items. The exit code is 0, so my expected exit 1 was a mistake on my part. Next I'll go through the rows for the five review fixes and last round's scenarios.

All last round's scenarios (L01 to L22) match their earlier results on form-3 records, apart from the two intended changes, L14 and L16. Next I'll confirm that R3a and R3b appear among the runs started with the option and the trials.

Both entries are listed with what they are, and neither shows up as a missing state from before. Next I'll check the trials' progress.

The conditions trial (e) is running. Meanwhile, the results of (l), (p) and (m) with the new script:

The three tests (l), (p) and (m) now behave as specified: the state is complete after SIGTERM, the four non-regular files are refused with exit 2, and the cut-off script ends within half a second. Next I'll look at (o), the full-record case, the glue trial and (r).

The block checks pass: the `--state` form refuses a full `/tmp`, the filling record ends the run with exit 3, and the glue trial is next.

Pytest's output in the report is marked with `| ` so the reader treats every line as output, though one output line ending with the cut mark is counted among "lines cut"; I'll document that limit in the next commit rather than amend ea6c291 now. Checking progress next.

Run 6's `pytest.ini` didn't show up in the samples, so I can't confirm the effect of the control and runs 1 to 4, while the part trials of 2884f2d are running; I'm now going through this round's records with the same commit's records script.

All 47 readings now parse cleanly, and every record the part script wrote in these trials can be read by the records script of the same commit. The two exit 0 results are the narrowed base check, and I'm looking into what's left to handle in some of them.

Every reading still gives the exit 0 the rules call for, and I'm waiting on the 2884f2d trials and (a) before going further.

Trial (i) with the 2884f2d script has run for ten minutes, much longer than expected. I'll see where it stands.

The 2884f2d script failed with UnicodeDecodeError, as the review said, and the driver is stuck waiting on a control line. I'm checking whether that last step started at all.

The `pgrep` check missed the running old check because my driver used the link path instead of the resolved one, which also caused the later start to be refused. I'm stopping the run, cleaning up, fixing the link resolution in the driver, then rerunning only the 2884f2d steps and (a).

My `pkill -f` matched the command line of my own shell and ended it. Checking again with plain `ps`:

Now resolving the link in the driver scripts, clearing the 2884f2d records of the stuck run (the scripts append to an existing record), and writing a driver for the 2884f2d steps and (a):

The substitution matched nothing in three files, so I'll look at the exact line.

The substitutions had in fact applied: my check counted wrongly, because `grep` reads the `$` as an anchor. Starting the 2884f2d trials and (a):

While these run (about 25 minutes), I'll draft the report and collect the evidence for each point. First, the CI setup and how the last round's CI run was reported:

The branch is one commit ahead of origin; while the 2884f2d trials run, I'm gathering the variable-wording data for point 1.6 from the new script.

1.6 holds: every state of a part says "variables taken out of the environment", after a normal end and after a cut-off alike. I'll check on the 2884f2d trials.

Both checks match the review for 2884f2d: the `--state` form, a start, the cut-off handler and the normal-end state all fail with a UnicodeDecodeError (exit 1), and the second start plus the `--state` form write into the middle of the running record, three lines each. Next I'll wait for the remaining results.

Three of the four records end in a traceback, and both forms of the command crash without `git`. I'm confirming the lost `pip list` in one of those records next.

The 2884f2d record at 0.2 s shows an empty `python -m pip list:` output, and its state wording at 1.6 s is also unclear. I'm waiting on the remaining steps before drawing a conclusion.

The handler for commit 2884f2d wrote its record and stopped its processes but never exited, so my driver had to kill it after 13 seconds; the new script exits with 143 within a second. I'm now reading how the records script behaves.

The 2884f2d records script can't read these records, since it takes the output line for a new run's command. I'm going to run only option (a), the full suite by name, which takes about 12 minutes.

Waiting for (a) to finish. Meanwhile, here is how I'll check the CI run once pushed. The workflow should start ten jobs for the new head commit, and I'll watch their conclusions.

The control run passed 592 tests in 370 s, and the entry run was killed by 31 tests in 369 s, with nothing marked or left over. I'm reading its record with the same commit's records script, then pushing.

The record of (a) checks out on its line counts, and every trial has run with no change to the commit. I'm pushing the result now.

CI run 49504161198 has started with ten jobs. While it runs, I'm updating the memory note.

While CI runs, I'm collecting the last figures for the report, from steps (b) to (h) on ea6c291:

The control run isn't marked, but the run during the stop is marked for the 73.4 s gap, and the two runs that started while the script was idle are marked too, though the last run isn't. I'm checking CI next.

Nine jobs are still running. Meanwhile I'm writing the report into a file, so it is complete when CI finishes.

CI passed, ten jobs of ten. As last round, I'll confirm the test count in each job's log.

CI is complete: ten jobs, 592 passed in each, and the list check ran in the latest job. I'm recording that in memory, then the report.

Before writing, I still need the table rows for 2.7, 2.8 and 2.9, which I haven't read yet:

For 2.8 and 2.9 the exit codes agree, so the difference must be in the details. I'll read them:

The new reader rejects the `--part` run, so entries 2 and 3 go missing, while 2884f2d's reader finds all of them. Next I'll check whether the sample file is among the items being handled for 2.9.

The control's run was excluded because pytest would read /tmp/pytest.ini, and the file stays flagged until a later state no longer shows it. I'm reading part 1 alone next to see the item.

I have everything for the report. Here it is.

## Review of 2884f2d: one commit, ea6c291, pushed; CI passed; full check not started

- **Commit:** ea6c291 "Take in the review of 2884f2d before the full check", on top of 2884f2d, by fixizer, no trailer. `main` stays at 903aef4.
- **CI:** run 49504161198 passed all ten jobs, 592 tests each.
- **Local checks on ea6c291:**
  - the three document scripts pass;
  - `python -m pytest` with pytest-xdist 3.9.0: 592 passed, none skipped;
  - `tests/mutation_list.py`: exit 0 on the commit; against 2884f2d, `src/` has the same syntax trees, only the `scheduler.py` docstring differs.
- **Where the trials ran:** all trials below ran on ea6c291, compared with 2884f2d. The commit was first made as f530849 and amended twice before the push, after my own two reviews found defects (see "Differed from the block"). A first pass of trials on f530849 was stopped and redone.
- **Records:** under `/root/pytest-waves-check/trials/r3/ea6c291/`:
  - `records/` (new script) and `old-records/` (2884f2d), with the logs `trials-1.log` and `trials-2.log`;
  - `cases/` (88 records cases, each with `new.out` and `old.out`), summarized in `cases-table.txt`;
  - `read-records.txt`.

### Section 1: `tests/mutation_part.py` (each point fails with 2884f2d, passes with ea6c291)
- **1.1, a process name that is no UTF-8:** `/proc` is read as bytes. With such a process running, the `--state` form, a start, a cut-off and a normal end all write their state. 2884f2d fails all four with `UnicodeDecodeError` (`i1`–`i4`).
- **1.2, a second run on the same record:** a lock on the open record. A second run, of either form, exits 2 and writes nothing; after SIGKILL to the first run alone, the `--state` form writes. 2884f2d wrote 3 lines into the running part's record (`j-same-record`).
- **1.3, processes that only name a file:** a process counts as one of a check by what it runs. The readers, the editor, the pathspec and the `bash -c` shell are listed nowhere, and a part starts beside them; 2884f2d lists all seven and refuses. A second real part is still refused when the first was started under `nice`, `taskset` or `timeout` (`k1`–`k3`).
- **1.4, the commands of the state:** they run in a process group of their own, and one that fails is named "not read: …" and refuses a start.
  - SIGTERM to the group 0.05 to 1.3 s after the cut-off: every state after is whole. With 2884f2d, at 0.15 to 0.4 s the `pip list` came out empty.
  - Without `git` on the PATH, the start is refused with the unread reason only; 2884f2d crashes (`l-group-*`, `l-nogit-*`).
- **1.5, a blocked output:** the handler no longer writes to the output. The script was blocked in `write`; after SIGTERM it ended its processes and exited 143 within 1 s. 2884f2d never exited until killed (`m-blocked`).
- **1.6:** every state of a part says "variables taken out of the environment"; the state after of 2884f2d does not.
- **1.7, `/tmp` full (in a mount namespace):**
  - a part is refused, naming `/var/tmp`, and a record below `/tmp` is refused;
  - the `--state` form writes and says it did not look where the check works;
  - the helper's `tempdir` still starts a part.
  
  2884f2d started a part that worked in `/var/tmp` (`o1`–`o4`).
- **1.8, a record that is not a regular file, or that fills:**
  - A directory, a path below a file, `/dev/null` and `/dev/full` are refused with exit 2, without a traceback. 2884f2d gave tracebacks with exit 1, and ran a whole part into `/dev/null`.
  - A record that fills during a part: the script ends the processes, says in one line what failed, and exits with 3; the next run marks the cut line. 2884f2d gave a traceback, the check ran on, and the next line continued the cut one (`p2-record-filled`, and the glue trial).
- **1.9, the clock:** `part_trials.py limits` gives 18 of 18; 2884f2d gets 1 of 3 (−75 s for a clock set back, a false mark for one set forward). Files hidden by `.git/info/exclude`, assume-unchanged or skip-worktree now refuse a start (`f7`–`f9`).
- **1.10, a mark on every line of the check:** every line of the check is written with the mark `| `, including pytest output that reads like the script's own lines. The new records script reads them as output. 2884f2d's records script cannot read those records at all (`r1`, `r2`).
- **(a) to (h) again:** all as the plan says.
  - (a): the control reported 592 passed in 370 s, the entry was killed by 31 tests in 369 s, and nothing was left.
  - The stall (d) and the conditions trial (e) mark exactly the runs the plan names.

### Section 2: `tests/mutation_records.py`
The 88 cases were made from real records in form 3, plus last round's 22 scenarios. 2884f2d's reader got the same cases rewritten into its own format by a converter.
- **2.1:** a line STALE counts. STALE followed by killed is reported (2884f2d: killed, exit 0). A line STALE in a marked run, or without its "this run" line, gives the verdict STALE and is reported, not named.
- **2.2:** S01 and S01b give exit 1 (2884f2d: 0). E07 stays reported.
- **2.3:** R03 and R04 read as two runs (2884f2d: exit 2). A04, A05, N07 and N08 give exit 2.
- **2.4:**
  - no `git`, a line in no form the script writes, and an older record: exit 2 with one line (2884f2d gave tracebacks);
  - a `command:` line cut inside or outside a quote, or that cannot be split: the run "did not start its check";
  - Q04: the entry is named (2884f2d: exit 0);
  - a cut inside a time is read (2884f2d: exit 2 for ever);
  - output after a BROKEN line, R07 included, is read as output.
- **2.5:** a name that the list lacks, in a run with 3.8.0 or another `pip list`: exit 1 (2884f2d: 0).
- **2.6:** a line "killed" that lists no test does not count and is named (2884f2d: 0).
- **2.7:** strict states: R05, F28, F15, N06 and a state with an unread answer each void their run (2884f2d: exit 0). Trials and the helper's state alone are told apart; a state alone outside `/tmp` is reported.
- **2.8 to 2.10:**
  - 2.8, Q13: the run holds no entry (2884f2d: part 2/3).
  - 2.9: the control's run is shown with its reasons, and the file is named while no later state clears it.
  - 2.10, D11: not named, verdict SURVIVED.
- **2.11:**
  - the run with the option is not the measure (Q08: exit 0, 2884f2d 1);
  - a checkout that is not clean gives exit 2;
  - Q12 gives 0, while M04 and F16b stay 1.
- **2.12:**
  - B08 is reported;
  - I03 gives the same exit code in both orders (2884f2d: 0 and 1);
  - F21, the u1 pairing and a run started before its state alone behave as the block says;
  - the script's own outputs are left out.
- **2.13:** the tally fix, the label of a state alone, an impossible time (exit 2) and R12.
- **Last round's 22 scenarios:** same results on form-3 records, except the two changes this round intends (L14's tally, L16's verdict STALE).
- **This round's trial records:** read with the reader of the same commit: 47 readings, none unreadable, each as the rules say.

### Places changed in the documents
- **Plan §6:**
  - the history entry and the "How the full check runs" heading;
  - the bullets on SURVIVED/BROKEN, STALE, the configuration file, the clone, the command and the record of a part, stray files, which line counts, between two parts, and the script of the records (including the new "How it reads a record");
  - the end of the check, the records kept, and trials (b), (e), (f) and the new (i) to (r).
- **Architecture §7:** the header and the record of this review.
- **Open items:** item 9 (environment pointer), item 27 (wording), the header.
- **Elsewhere:** CLAUDE.md line 19; the docstrings of both scripts and of `part_trials.py`; the `remove_node` docstring.

### Decisions I settled myself
The 4.7 points are recorded as the user's decisions of 2026-12-15.
- **Formats and exit codes:**
  - the record format: the header names "form 3", the check's lines carry the mark `| `, and a cut line ends with " <<the line was cut here>>";
  - exit 3 for a failure of the script itself, and 4 when the check ends otherwise;
  - a signal the script does not catch ends it by the signal.
- **What the part script looks for:**
  - hidden files are searched for, not only documented;
  - error output from `git status` counts as "not read";
  - an early handler covers the time before the check starts;
  - arguments with control characters are refused.
- **The records script:**
  - it leaves out its own outputs, including those of a failed reading;
  - a sample and a "this run" line count only in their whole form;
  - the reason texts are shared constants of both scripts.
- **Wording:** a tree whose `git` could not be read is "not read", not "not clean".
- **Helper runs:** runs made through `docs/design/part_trials.py` are documented as not told, rather than counted as runs of the script. Counting them is the stricter alternative; say if you want it.

### Differed from the block
- **Two more rounds of fixes before the push.** I had the two scripts reviewed again. Fixed:
  - **part script:** Ctrl-C was reported as the script's own failure (exit 3); the helper runs were undocumented; a race let trial (e) see run 6's file in about 1% of runs;
  - **records script:** a line continued by a later write, which needed a fix in the part script as well; a line STALE in a 3.8.0 run was lost; a run with the option or a trial was not told when its state before was unread; a state cut inside an indentation read as whole; the wrong message for 32206b2/696098a records.
  
  The plan says in one more sentence that entries without a line are named only when the run's control is `ok`, as 2884f2d already did.
- **Trial (m):** the pipe was filled but for 424 bytes, so that the script blocks during the part; the plan's text says so.
- **My own ways to the conditions:**
  - (e) uses the new `conditions` helper;
  - 2884f2d's reader got my cases through a converter rather than records written by its own part script;
  - case 2.4d was built from a narrowed record, with the commit and paths of the full clone.

### Observation for the next commit
A line of pytest's output that ends with the text of the cut mark is counted as a cut line in its run's description. It is read as nothing either way, so no rule changes, but it is not documented yet.

The monitor that just expired was watching trial steps that had already finished. Nothing is still running, and the report above stands: ea6c291 is pushed, CI 49504161198 passed all ten jobs, and the full check has not started.
