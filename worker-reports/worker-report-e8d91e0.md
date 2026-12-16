Worker's report of e8d91e0 "Take in the review of ea6c291 before the full check" (relayed by the user, 2026-12-16).
The first lines are the worker's progress notes; the report proper begins at "The commit is in".

I'll fetch the wave tank at e1d87d8 and read the block.

I'm saving a memory note for this round, then reading the review's reports and the user's points.

Section 3 of the block makes report-D's wording the measure for the documents, so I'll read that report in full first.

Next, report-P, the review of the part script:

Now report-R, the review of the records script:

I've read through the block, the three reports and the user-accepted recommendations, and I'm now starting on the part script, beginning with its main function and argument handling.

Before writing the output part of 1.1, I'll read the risk review's toy for a non-blocking output, since the block points to it.

I've worked out the design for this round: one shared `_say` for output, a single `_Ending` object to settle how each part finishes, and commands run under `setpriv` with a 60-second limit that kills their whole group on expiry. Next I'll write the constants, `main` and `_main`.

Now `_main`. The early handler moves after the header, every output goes through `_say`, and a command line or path that holds a control character is refused:

Next, `_say`, `_plain`, the writer's state, `_command`, `_hidden` and `_hindrances`. Here is their current text:

The old `_plain` holds the two line-separator characters literally, which I can't type into the pattern. I'll replace it by position instead:

That patch stopped before writing anything, so I'll run it again with `_plain` replaced by position:

Next, `_fail` and `_part` become the shared `_Ending` and the new part loop. Here are their current text:

Now the new `_Ending` and `_part`:

The new code parses, and no call to the old `_fail` is left. Next, the module docstring, which has to say all of this. Here it is as it stands:

I'll write the whole docstring anew, so that it says what the script now does.

Two spots need fixing: "Such an entry runs again" now follows the wrong paragraph, and the early phase ends at the `command:` line rather than when the check starts.

Before the records script, a quick smoke test of the new part script, in a scratch clone with the working tree's scripts committed and the check narrowed:

The new part script works, with the record in form 4, the new hidden-files key, and GIT_EDITOR removed from the variables. I'm reading the records script's data classes and run logic next.

Now the records script. I'll view its reading of runs and lines, the parts that 2.1, 2.2, 2.3 and 2.7 change:

I'll apply the records script's changes for 2.1, 2.3, 2.5 and 2.7, plus form 4 and the new line of a late signal:

Next `_twice` (2.2), the control classification and naming (2.1), "did not start" (2.4), and `git` without the `GIT_` variables and with the limit:

`os` isn't imported in the records script yet; adding it. Then `_hidden` in the part script takes the command runner, so that the records script can use its own, without `setpriv`.

The two-line `if` needs parentheses:

I'm dropping the extra 3.8.0 exclusion from the control rule, since cut-off runs are already left out, and having `_control_text` report when the script failed before its control.

Now the records script's docstring and usage. Here they are as they stand:

Now `tests/mutation_list.py`, which runs `git` in two places:

The new sentence left a ragged line break; I'll reflow that paragraph:

Now the helper, `docs/design/part_trials.py`, for 1.7. Its current text:

Record writes still go through `_write_all`, so the deadlock trial's hook keeps working. The watchdog's exit code 3 collides with the script's own failure, so I'm changing it to 5 and then editing `_conditions`.

The command handed to the inner run should be the outer `sys.argv` exactly as typed:

The helper refuses `/` and `/tmp` and takes other directories. Next, a smoke run of the current code: a whole narrowed check in parts, a cut-off, and the records script reading the result.

The new scripts run a whole narrowed check and read it with exit 0. Two quick checks of new behaviour: a cut-off, and a start with no `setpriv` on the PATH.

Both cut-off and no-setpriv cases now behave as intended, with the plan's section 6 next: I'll print its lines and edit them one at a time against report-D's wording.

I'll go through the plan's lines one at a time: read each in full, then rewrite it. First lines 196, 199, 200 and 201 (the git variables, the cut-off rule of 4.1, and STALE):

Rewriting lines 196, 199 and 200: the git variables for the list check; the cut-off rule of 4.1 with its rejected alternative; and STALE as the block's 2.6 corrects it.

Next, lines 207 and 208: the heading of the procedure and the clone of the check.

I'm rewriting items 207 and 208: the review decisions for ea6c291, the naming rule for records, the environment and ignore-file items, the clean-tree rule, and `setpriv`.

Next, line 209, the command of a part:

Line 209 is next: I'm fixing the GIT_ variables, the clean-tree rule and the setpriv refusal, along with the attributions and the corrected description of exit 3.

Next, line 211, the record of a part:

I'm rewriting line 211 to cover form 4, the state's commands with their attributions, what the handler does in each phase, the output that is never waited for, the cut-mark attributions, and how the helper gets its directory.

Next, lines 212, 216, 217, 219 and 220:

Rewriting 212 (when the temporary directory is not `/tmp`, N4), 216 (every run of the helper is a trial, 2.5), 219 (the measure, report-D F4), and 220 (how the records script reads its checkout):

Next, lines 221 to 228, about the script of the records:

Rewriting lines 221 to 228 for points 2.1 to 2.7, and for report-D F2e, F3, F4, N2 and N6:

Next, lines 231 and 232, the end of the check and the records kept:

I'm rewriting the plan's trials next: the `python -B` helper, the watchdog's exit code 5, the `conditions` directory refusal and kill, the assume-unchanged and skip-worktree cases, the new trials (s) to (x), the `GIT_DIR` check, and the records-script cases.

Next, the plan's history entries, lines 74 to 77, for report-D N1 and an entry for this round:

Correcting my last message: section 4 records no user decision, so the new entry must not claim one or list a rejected alternative.

The document scripts pass. Before moving on, I'll confirm the decision I just cited for the 2884f2d entry, against how architecture §7 records it:

The architecture already records that decision, so the plan's 2884f2d entry now agrees with it (report-D N1). Next, architecture §7 and its header. Here are the lines that report-D names:

I'm updating architecture §7 and its header to fix the report-D items, the N-series notes, and the exit-code record for ea6c291, plus a new review record for that commit.

One awkward phrase in the bullet of N7 needs rewording. Then open item 27, for report-D F9:

For report-D F9, the 3.8.0 ending moves under the endings without an end (648), with a dated note, and 652 points to it. Here is the end of the open items' introduction:

The document scripts pass, and I'm searching for every place that states Report-D's remaining nits next.

The docstring paragraph now has a ragged line; reflowing it:

Next, the three document scripts and the list check, on the tree and against ea6c291:

Two slips turned up in the records script while re-reading my changes: a cut line is compared with its raw text, including the `| ` mark, and runs whose command lines can't be split both get the key `None`. I'm fixing both now.

Better still, `_twice` should compare physical lines, so that a copy cut inside a continuation line of a state is handled the same way:

`run.raw` is used only by `_twice`. Now the full test suite in the background, and meanwhile a fresh smoke clone with the current scripts.

A state whose continuation line was cut also had its header marked `cut`, so the whole state looked like one partial line. I'll separate the two by the time field, since a cut piece is the only item without one.

Still exit 0, so I'll look at the two runs' raw lines directly:

With equal line counts, sorting by length kept the original as the "shorter". So the whole last line was compared against the partial one. I'll make the test symmetric, trying both orders:

The records script's cut-copy detection is fixed, so an equal-length copy now exits with 2. The full test suite is still running, and I'll commit locally next and then run the section 5 trials against ea6c291 and the new scripts.

The records-script fix is done and the full test suite is still running. Next I'll run the document checks, commit locally, and set up the trial clones (old ones at ea6c291, new ones at the commit).

Now I'm collecting the reviewer's tools and case generators from the wave tank so I can set up this round's trials.

592 passed, none skipped, with pytest-xdist 3.9.0. Before committing I'll check that each point of the block is in the code.

The docstring's three mismatches are the switch timing for the cut-off handler, its lack of a guaranteed exit, and the missing handler restore after a run's last line. I'm fixing all three next.

I fixed three small mismatches in the part script between the signal handlers and the docstring. Now I'm hardening the handlers' failure paths before a quick smoke run and the commit.

The smoke run of the new script passed across all five cases, so I'm committing it locally now.

I've committed the change as 792bed2 on top of ea6c291, and I'm now starting three independent read-only reviews of it along with setting up the trial clones.

While the three reviews run, I'm setting up this round's trial clones: the new commit's clones, and ea6c291's clones from the last round reused as the "old" ones.

The three reviews are still running. I'm writing this round's trial scripts: one tool per point of block section 1, each run with ea6c291's script and with the new one.

I've set up both clones and am writing a fault-injection harness for the failure and signal cases, which will run against the old and new scripts.

The points 1.1, 1.2, 1.3, 1.5 and 1.6 tools are done; I'm writing the helper's refusal, the new refusal reasons and the (a)–(r) drivers, then starting the trials in the background.

The old-script trials are running in the background for about 25 minutes. Meanwhile I'm correcting a stale sentence in plan trial (m) that wrongly says the script blocks on writing its output.

The old-script trials (section 1, about 25 minutes) are running now, and I'm preparing the section 2 records-script cases in forms 3 and 4.

I'm generating the reviewer's 310 records cases, form 3 for ea6c291 and form 4 for the commit, and checking the few files the converter skipped.

The old-script trials are about half done, and I'm starting the records-script runs alongside them on separate cores: 310 reviewer cases plus my roughly 80, each read by ea6c291's script in form 3 and by the new one in form 4.

The old-script trials have finished points 1.1 and 1.2 and are now on 1.3 (the hanging git). Here is what the old script did in 1.1 and 1.2:

The old script fails each defect listed in section 1: the memory mark sits on the wrong entry, a line is lost, a newline in a directory name splits the record, and U+2028 is accepted. The 1.3, 1.5 and 1.6 cases are still running.

The old-script trials are on point 1.5 (failures). The case runs have done 42 of about 400. Here are the old results of 1.3:

Old-script trials and records-case runs are still going, along with three reviews; I'll hold the new-script trials until those results are in, so any amendment comes first.

The old-script trials are at point 1.5: the reader-thread failure, which hangs the old script by design until my harness's watchdog ends it. I'm checking that this is what happens.

The old script hangs after the reading thread dies, since its main thread waits on the queue forever, so I'm waiting out the harness watchdog while the remaining old cases and three reviews finish.

The old-script trials are nearly done; the remaining step is the old helper's deadlock trial (c). The records cases have reached about a quarter. The three reviews of the commit are still running.

Two failures in the old script's failure path showed up: one exited 4 with no failure line, and a signal there exited 143 and lost the line. One case didn't run because of a syntax slip in my trial script, so I'm fixing that and will run it on its own.

The old script's closed-pipe case returned exit 2, not 120; the 120 comes from its other refusals, so I'm extending the trial to those and rerunning it.

The old script exits 120 on every refusal that prints its message, per the review, and only 2 on the "start refused" path. All old-script cases are done; I'm checking the three reviews before starting the new-script trials.

The machine is clean, with no stray processes and a clean clone. I'm starting the first half of the new-script trials, (b) to (r), plus the base records, in the background.

The named cases so far agree with the block: A04 and A05 stay at 2, C14 is unchanged, and D16 and D26 are reported. I'm reading the old deadlock record next.

The old records script names entries 1 to 4 to rerun from the deadlock trial, which is the review's 2.5 defect. All case runs are done, and I'm now comparing old and new across the whole table.

The first half of the new-script trials is running, and the records cases so far only changed in their intended exit codes. I'm now checking the cases whose summaries differ.

The new script now reports a failure after the control as the user decided, and I'm checking the trial (b) results next.

The documents review found real fixes, including a significant one about trials that must go through `docs/design/part_trials.py` per the user's 2026-12-14 decision, since my tools for (s), (u), (v) and (w) sit outside the repository. I'll gather the other two reviews and make all the changes in one amendment, then report the first half of the new trials.

The deadlock trial (c) was stopped by signal 15 as planned, exited 143 within 15 s, and left nothing running. I'm now preparing the document fixes, starting with architecture line 433 (A1) while the other two reviews finish.

The documents review is in; I'm preparing its fixes and waiting for the code reviews of the two scripts. The first half of the new-script trials is still running.

The documents review turned up about twenty clear fixes, which I'm holding so they can go into one amendment once the part-script and records-script reviews land. Meanwhile the stall trial (d) of the new script has finished, and I'll share its result next.

The stall trial (d) matches the plan, with the stopped run and the two that waited behind it marked and the run after them not. Next I'm applying the documents review's fixes to the plan and the architecture document.

The part-script review found two real defects: `_say` can still block on a terminal whose reader stalls, and a sampling-thread failure can drop the "this run" line. I'm halting the first half of the new trials and will rerun all of them on the amended commit.

The stopped trials left nothing behind, so I'm now amending tests/mutation_part.py: the terminal and pipe handling, the line written before the processes end, the signal-timing line, and the usage and docstring fixes.

Now the helper, `docs/design/part_trials.py`. First I'm reading its docstring and its `deadlock` command, whose pattern the new trial commands will follow.

I'm adding four trial tools to `docs/design/part_trials.py` (fault injection, blocked output, memory marks, and stand-in processes) and widening the `conditions` refusal to cover directories below a temp directory.

The helper's new commands parse and refuse correctly. Next I'm making the records script count `git status` errors as "not read", as the part script does, and adding the 3.8.0 and did-not-start conditions to the docstring.

Only open item 27 changed in this round, so "open items 9 and 27" becomes "open item 27" (B8). I'm applying the plan's corrections now.

I'm amending the commit with fixes from two finished reviews, and the third review of the records script is still running.

I'm now applying the architecture document's corrections, A1, B3, B4, B5 and B8, and recording this amendment's changes in section 7.

The document scripts pass with 1355 references, and I'm now updating the trial drivers so the new-script trials run through the helper's commands while the old-script runs keep my tools. Trial (k) gets a reader of `part_trials.py`.

The remaining cases are running again, and I'm smoke-testing the amended scripts in a scratch clone.

A short run never filled the terminal, since 1237 bytes got through. I'm making `blocked pty` fill the terminal first, as `blocked pipe` does, then retesting.

The records-script review found two real errors: a copy made before its check started, or cut mid-character, isn't treated as the same run, and git status error output was read as clean (my amendment already fixes that). I'm reporting to you a mismatch where the approved plan says a failed control is cleared "until the part has run again", while the code clears it only after a later run with a good control, and I'll fix the output nits before the new trials.

I'm fixing `_twice` to also count a copy cut before the start, plus `_beginning`, and then I'll handle the output nits.

Now I'm applying the records fixes: the copy rule, the multi-byte cut, and the descriptions and texts the review named.

The document scripts and the list check pass. To test the records fixes, I'm checking how the reviewer's cases for the new findings can be run against the amended script.

The amended records script now gives exit 2 for the cases cut before the check started (22a to 22c, 22f, 22g) and for 22j, which is cut inside a character, while 22e keeps 1 and the rest are unchanged. I'm checking the reworded lines next.

The records output now reads correctly, with the late signal showing in the "ended:" line. I'm untangling a nested parenthesis, then measuring pseudo-terminal room so `blocked pty` blocks a waiting script.

A filled terminal frees room only in large chunks, so the ~1.2 KB a narrowed part outputs can't block it alone. I'm now checking how the reviewer made the real loop block on a terminal.

The reviewer's blocking concern is real only with a fake check, so I'll test the never-wait property directly with a new `output` command in the helper, and `blocked pty` will now cap its wait.

The amended output function never blocks: the pipe, the unread terminal and the stopped terminal all get through without stalling the shared descriptor. I'm now running the same trial against 792bed2's and ea6c291's output functions for comparison.

The 792bed2 terminal case printed nothing because an unflushed print was lost before os._exit, so I'm fixing that and rerunning; ea6c291's _say takes no descriptor, so a plain blocking write will show the wait directly.

The earlier commit's output waited on a terminal that nobody reads after 18,000 bytes, while the amended version never waits. I'm adding the `output` trial to the plan and section 7 record, then amending the commit.

The checks pass. I'm updating the commit message for the amendment, which adds the helper's trial commands, the output's own descriptor and the widened copy rule.

I amended the commit as 814f760, and I'm now running the full test suite, a fresh review of the amendment, and the trial clones in parallel.

Pytest and the amendment review are running, and the 814f760 clones are ready. I'm adding the /tmp and /var/tmp directories to the helper-refusal trial, then starting the first half of the new trials.

The first half of the new trials is running on 814f760, and I'm regenerating the reviewer's records cases on that commit while keeping the 792bed2 results set aside.

The 4 cases for 814f760 are ready, and I'm running them with the new script only, since the old results on ea6c291 still stand in the 792bed2 tables. I'll compare against those next.

The records cases are running on 814f760. While the trials run, I'm saving this round's progress to memory, in case the session is interrupted.

The list script's trials all give what the plan says, with `GIT_DIR` and `GIT_WORK_TREE` pointing at another clone included. I'm running ea6c291's list script under those variables for the before:

The two old outputs match, since both clones share the same `tests/` setup, so I'm adding a new untracked test file to see whether the scripts behave differently.

The list script misses the new test file when the git variables point at the other clone, and commit 814f760 is the one that names it. The first half of trial (b) is still running, and I'm reading its new results next.

The second state of (b5) shows "none": the check had ended and nothing was left. The earlier display showed the record's first state, an artifact of my log filter; the record itself is right.

The test suite and the case runs are still going, and the new trials are at (d). I'll wait for results rather than poll.

The records cases on 814f760 have finished. I'm comparing them with the 792bed2 run and with the reviewer's expectations.

All 400 cases ran on 814f760 with no exit-code changes from 792bed2, while against ea6c291 the named cases moved: Z01/Z02 went 0→2, Z03, W11, Z07a and I03a/b went 1→0, My 2.12a went 0→1, and W04 now reads.

Section 2's named cases all match the block's request on 814f760, as the records reviewer confirmed. The (f) results from the first half of the trials are now in.

Every new refusal reason now uses the new script, covering untracked ignore files, egg-info, settings, helper stand-ins, running trials, and pytest caches. A clone after `pip install -e .` with `-p no:cacheprovider` starts, and I'm checking the test suite next.

The test suite is still running; it shares cores 0–3 with the case runs, so it's slower this time. I'll wait for it, the trials and the amendment review.

Trial (k) failed because my script let the second iteration wait on a record the first had already written to, so both parts ran under taskset. I'm giving each iteration its own record and will rerun (k) in the second half.

Trial (l) exposed a gap: its "git not on the PATH" directory contains only `df`, so `setpriv` is also missing and the state names `setpriv` instead of `git`. Here are the (l) results.

The (l) delays left a whole state behind. Without git on the PATH, the start is refused, and setpriv is missing from it too, so I'm copying setpriv into the trial's directory and rerunning (l) with (k).

My last command broke on a sed delimiter and on a PATH I set in the shell; nothing in the trials was affected. I'm redoing it with a Python edit and testing setpriv properly.

The pipe took only 336 bytes of the new script's output, and SIGTERM ended the part in 0.5 s with "cut off by signal 15" recorded. I'm moving on to the first half at (o).

The first half of the trials is still running. Meanwhile I'm drafting the report in the scratchpad with what is settled so far.

With /tmp unusable, the --state form wrote to /var/tmp and the helper's tempdir still ran a part there, so I'm now chaining the second half of the trials (k and l) and reading every new record.

All the trials are queued, with about 1.5 hours to run, and the test suite and amendment review are still going.

All 592 tests passed on 814f760 (none skipped), though the run took 968 s because it shared cores with the case runs. Next I'll compare the new (p) results with the writer case and (r).

The part ended with exit 3 and the next run marked the cut line, so the writer case now marks one before writing again. Pytest's output lines in (r) carry the check's mark, and the base records (e), (q) and (x) are next.

The first half is done. Here are the base records, (e) conditions, (q) clock and (x) the helper's refusal:

The first condition's run is marked with its reason only, and the 18 of 18 cases came out right. The `/tmp` refusal and the other blocked paths are confirmed; I'm waiting on the second half and the amendment review.

That matched the first pass of (l) in the log. I'll wait for the second pass instead.

Second pass: (k) now refuses a second part beside a first started under nice, taskset and timeout, and (l) leaves a whole state after at every delay. I'm moving on to (s) through (w) and (a) next.

The trials pass on 814f760, and the review of the amendment turned up nine points, which I'm folding into a second amendment; all trials will run again on the final commit, and I'm fixing the `_twice` records issue first.

Fixes for the shell script's remaining issues are in: a closed descriptor gets /dev/null first, the held line is written before removal and on any failure, the run's end blocks the three signals while handlers are restored, and a terminal that can't be reopened gets no output. I'm making the wording tweaks next.

The part script is done, and I'm moving on to the helper's review: a `part` command, the blocked and blockmark fixes, the watchdog change, and smaller fixes come next.

I'm giving a progress update, then finishing `blockmark`: a simple refusal for a record in or below a temporary directory, the part started through `part` in its own group, and its copies removed at the end.

The helper is done. Next, the documents for this second amendment.

That stopped background task was only a waiter for the test suite, which had already finished (592 passed); nothing is lost. I'm applying the plan's changes for the second amendment now.

The document scripts pass, and I'm now quickly checking the copy rule, closed descriptors 1 and 2, and the `part` command and `output` trial in the scratch clone before amending.

Closed descriptors are handled, and the usage text wraps unevenly, so I'm rewrapping it next.

Now I'm checking the copy rule against the amendment reviewer's killed-then-retry record and the copy cases:

Every case gave exit 0, which can't be right: 22d should give 2 and 22e 1. I'm looking at one output.

That was my loop's slip: `$?` was read after `$(basename ...)` had already reset it. Read directly, 22d gives 2. Here is the loop again, done right:

The second amendment gives the same exit codes as the first on every copy case, and my display line was garbled though the numbers are right. Next I'll check the reviewer's killed-then-retry record.

Every copy case now matches the rule, and the killed-then-retry record reads as two runs. I'm updating the commit message for the second amendment and amending.

Second amendment is committed as 3409401; next I'll stop the remaining 814f760 trials and rerun everything on 3409401, but first I'm sharing the (u) results from 814f760 in case they need another change.

The block's behavior checks passed on 814f760: SIGTERM and SIGKILL each ended the hung git commands, and the start was refused when setpriv was missing or the state was hung. I'm stopping the rest of the 814f760 run and starting the full trials on 3409401 from fresh clones.

Stopped trials left nothing behind and the 814f760 clones are clean; the only ignored files are bytecode under tests/__pycache__/, which the rule allows. Setting up the clones of 3409401 next.

The trials on 3409401 are running, all but (a), which comes after. Meanwhile, on cores 0–3: the test suite on 3409401, then the records cases regenerated for 3409401.

Both background jobs are running. Meanwhile I'm running the list script's trials on 3409401; they take about a minute.

The list script's trials on 3409401 match the plan, the git-variables case included. I'm updating the memory with the state.

The memory is updated. While the final trials run, about 1.5 hours, I'm drafting the report in the scratchpad.

I have the changed places of the documents. I'm writing the draft report with the parts that are settled; the final trial numbers get filled in when they arrive.

The final trials are at (d) and the test suite is running. I'll wait for the results.

While the final trials run, I'm checking one assumption of the held-line fix: that the records script reads a "this run" line written twice as none, rather than misreading the entry.

My test edit didn't find its line and wrote only part 1, hence the exit 1; that says nothing about the records script. I'm fixing the edit:

The entry still counts with its "this run" line written twice, and the reading is unchanged. I'm writing the before (ea6c291) results for section 1 into the draft while the final trials run.

The draft holds every "before" result. I'll wait for the final trials to fill in the "after" ones.

The trials are at (l) and the test suite at about 72%. I'll wait for the notifications.

592 passed on 3409401, none skipped (972 s on four shared cores). The trials are at (e). I'm scanning the first half's results on 3409401 for anything unexpected.

Commit 3409401 matches the plan on (b), (c), (f), (i), (j) and (k), but (h) exited with code 1, so I'm checking whether that means what it did last round.

The quoted name still comes back as one argument and matches no entry, which is why the check exits 1. I'll wait for the second half of the output before going further.

All 400 cases now run on 3409401 with the same exit codes as before, and only the nine intended cases changed against ea6c291. W04 is the one case that differs from the reviewer's expectation, and I'm chaining the remaining checks next.

(e), (q) and (x) on 3409401 match the plan again. The second half — (s), (t), (u), (v) and (w) through the helper's new commands — is running.

The test suite passes on the latest commit, and the `blockmark` record now lives apart from the rules as the review asked. But `blockmark` printed an exception in its watching thread, which I'm looking into next.

The helper's watcher crashed with a key error because it read the process table without checking that a process still existed, and my port dropped that guard. All runs were already recorded, so the result stands; I'm restoring the guard in the workspace and will rerun only (s1) on the amended commit.

The refusal for the directory containing a newline and the hidden-file record are now confirmed, and an argument or Python path with U+2028 gets refused before anything is written. Next I'll check the remaining case, (u).

Checks on the hung-git cases are mostly done: SIGTERM to the script alone left the hung commands unread after 60 s, SIGKILL to the group cleared them, a hang in the earlier state was refused at 183 s, and a missing `setpriv` was refused with each command named. Still to come are (v), (w), (a), and reading the records.

Exit-3 handling is now confirmed for the failure cases on 3409401 (meets 1.5): between the command line and the loop, in the reading thread, after a normal end, inside a failure's ending, on a signal during failure, and with a blocked pipe. I'm moving on to the remaining blocked cases.

Checked the run against 1.6 on 3409401: a signal before the header writes nothing, while a signal after a normal end still writes the full state and exits 143. python3.15t is refused at start, and the GIT_DIR and GIT_WORK_TREE variables were removed so the part could start.

Every refusal with a closed pipe now exits 2, and with GIT_DIR and GIT_WORK_TREE pointing at another clone, the state reads the part's own clone. I'm running trial (a) and reading the records, and amending the commit with the blockmark fix in the helper.

The final commit e8d91e0 differs from the trials' commit 3409401 only by one line of `blockmark`. After (a) and the readings finish, I'll rerun (s1) on e8d91e0 and make its narrowed clone.

Trial (a) and the run on e8d91e0 are going for about 20 minutes, and I'm drafting the rest of the report in the meantime.

Nearly done: trial (a) is in its entry run, after a control of 373 s. Then come the reading of every new record and (s1) on the final commit e8d91e0, about 10 minutes, followed by the push and CI.

The control passed 592 tests in 373 s and the entry was killed by 31 tests in 368 s, with nothing marked or left behind. Next I'll read every new record with the commit's records script.

All 75 readings ran without a traceback, with the narrowed three-part check passing 0 across the base runs; a single record gives 1. I'm pulling up the failure and deadlock records that section 2 names next.

The (v) records came from part_trials.py inject, so they're trials that the records script correctly leaves out of every rule. I'll read copies with only the first line changed to a plain part command, so section 2.1 can be shown on real failure records.

The copies are now checked as section 2.1 asks: the v1 failure before the control needs its cause found and the part rerun, while the v2, v3 and v6 failures after the control are being reported to you. I'm rerunning (s1) on e8d91e0 next.

Entry 2 is the only run marked for memory, and the trials are finished; the exit 1 was only my cleanup loop finding nothing to remove. Next I'll run the checks on e8d91e0 before pushing.

All checks pass on e8d91e0, with 592 tests passing and none skipped. I'm confirming no stray files remain before pushing.

Pushed: ea6c291..e8d91e0 on stage-8-whole-group-selection; main stays 903aef4. Watching CI:

CI run 49591520352 is running; meanwhile I'm checking states (n) and (p) on 3409401 against the report records.

All 143 parts in the records name their removed variables, except four states set by the `--state` form, which are meant to list only the variables that are set. Exit-code checks on bad paths (a directory, a file path below a file, /dev/null, /dev/full) all returned 2; CI is still running, and I'm writing the final report beside the trials meanwhile.

The report is on disk beside the trials. While CI finishes, I'm re-reading it once for accuracy.

A few phrasings in the draft need tightening, and I'm looking up where the approved sentence of point 1 stands in the plan.

CI is still running. I'll wait for it.

CI passed: all ten jobs succeeded. I'm confirming the test count in each job and the list step.

The list step ran in its job (latest, Python 3.15, ubuntu) and is skipped in the others, as designed. My count filter cut the numbers short, so I'm counting again:

CI run 49591520352 passed: ten jobs, 592 passed in each, with the list step in its job. I'm filling that in and finishing the report and the memory.

The commit is in: **e8d91e0** on stage-8-whole-group-selection, parent ea6c291, by fixizer, with no trailer; main is still 903aef4. CI run **49591520352** passed in all ten jobs, 592 passed in each, with the list step in its job. The full check is not started. Two points need your decision, at the end.

The full report, with every record path, is also on disk at `/root/pytest-waves-check/trials/r4/report-e8d91e0.md`.

## Checks on e8d91e0
- **Document scripts:** all three pass. There are 1355 references, two fewer than before, because "open items 9 and 27" became "open item 27".
- **Tests:** `python -m pytest` gives 592 passed, none skipped, with pytest-xdist 3.9.0 (370.6 s).
- **List script:** `python -B tests/mutation_list.py` gives exit 0 on the commit, and the same syntax trees against ea6c291.

## How the commit came about
I made four reviews of my own before the push, which led to three amendments.

- **792bed2** was my first local version. Three read-only reviews of it found real defects:
  - With `select` alone, the output still waited on a terminal that nobody reads, after about 18 KB. So 1.1 was not met for a terminal.
  - A failure in the sampling thread could lose the held "this run" line.
  - When git hangs there are three limits, not four.
  - A copy cut before its check started, or cut inside a character, was not taken for the same run.
  - The records script read `git status` with error output as clean.
  - The helper accepted a directory below /tmp.
  - About twenty points in the documents, among them architecture line 433 (F8) and plan trial (m).
- **814f760** fixed those. A fourth review of that amendment found more:
  - Runs made through the helper's new `blocked` and `blockmark` were not trials, and were detached from the helper's process group.
  - The held line could still be lost, in a window of a few bytecodes.
  - `_twice` now took a killed run and its retry, at two places of one record, for the same run.
  - Terminals that cannot be opened anew, closed descriptors 0–2, and smaller points.
- **3409401** fixed those. Every trial below ran on it.
- **e8d91e0** adds one guard line to the helper's `blockmark`. (s1) ran again on e8d91e0, and so did the checks above.

The comparison runs with ea6c291's scripts don't depend on the new commit.

## Section 1: before (ea6c291) and after
Old records are in `/root/pytest-waves-check/trials/r4/792bed2/old-records/`; new ones in `/root/pytest-waves-check/trials/r4/3409401/records/`.

- **1.1, the output.**
  - The change: a terminal or a pipe is written through a descriptor of the script's own, opened anew with O_NONBLOCK; the shell's descriptor stays blocking. Any other output is written after `select`. A line the output can't take is left out of the output, never out of the record.
  - **m3-blockmark.** Before: entry 2's line was stamped 34 s late ("0 s", not marked), and entry 1's run was marked for memory it never lacked. After: entry 2's run is marked for memory and entry 1's is not; the same on e8d91e0.
  - **m-blocked.** Before: entry 1's line was lost before "cut off". After: entry 1's line and its two failing tests stand before "cut off", with a full pipe and with a full terminal.
  - **A terminal nobody reads, through the `output` trial.** 792bed2's output function waited after 18,000 bytes. Now no write waits: the longest took 8.5 ms on a pipe and about 1 ms on a terminal.
  - **`fail` with a blocked output.** Before: still running after 200 s. After: exit 3 in 31 s.
- **1.2, names with newlines.**
  - Before: the refusal split the record, and the records script gave exit 2. Lines with U+2028 were accepted.
  - After: the directory appears as `/tmp/tmpabc?def` on one line, the hidden file is named on one line, and a line with U+2028 is refused with exit 2 before anything is written.
- **1.3, a git that hangs.**
  - Before: the cut-off handler hung, and the hung git survived SIGKILL to the group.
  - After:
    - SIGTERM: the state after comes 3 minutes later with three "not read: … did not end within 60 s" lines, exit 143, nothing left.
    - SIGKILL to the group: nothing of the hung git is left.
    - A hang in the state before: refused after 183 s.
    - No setpriv: refused with its own reason.
- **1.4, a clean tree.**
  - Before: the untracked `.gitignore`, `tests/x.egg-info/` and a stand-in of the helper all started.
  - After: all are refused, and so are `.claude/settings.local.json` and `.pytest_cache/`. A clone after `pip install -e .` and a test run with `-p no:cacheprovider` starts.
- **1.5, failures of the script.**
  - Before:
    - A failure before the loop: a traceback, and no failure line.
    - The reading thread failing: the script hung for ever.
    - A failure inside the failure path: exit 4, no failure line.
    - A signal during a failure: exit 143, with the failure line lost.
  - After:
    - Every case exits 3, with the failure line and one state after.
    - Nothing is ended once the check has ended; the `--state` form shows the process that was left.
- **1.6, smaller points.**
  - A signal before the header: nothing of the run is written.
  - A signal during the state after: the whole state after is written, then "signal 15 came after the end of the check …", exit 143.
  - Refusals into a closed pipe: exit 2, where ea6c291 gave 120.
  - python3.15t is told as a Python.
  - `GIT_DIR` and `GIT_WORK_TREE` are taken out, so the state reads the part's own clone. The list script now names a new untracked test file that ea6c291's missed under those variables.
- **1.7, the helper.**
  - `/tmp` is refused inside a namespace, and nothing is written there. `/`, directories below `/tmp`, and `/var/tmp` with what lies above and below it are refused as well.
  - The record of `conditions` begins with the command that was typed.
  - A part is refused beside a running trial, and the refusal names the helper's process.

## The trials of plan section 6
Every trial, (a) to (x), gave what the plan says. The details are in the file.

The list script's trials match the plan. The records script read all 75 trial records with no traceback; the narrowed check in three parts gives exit 0, also with every other run beside it.

## Section 2: the cases
I ran 400 cases: the reviewer's 310 and its 2 extras, plus my 88. Each was read in form 3 by ea6c291's records script, and in form 4 by the new one, changing only the header's form and the hidden-files key.

Exactly the intended exit codes change:

| Case | ea6c291 | new | Point |
|---|---|---|---|
| Z01, Z02 | 0 | 2 | 2.2 |
| Z03 | 1 | 0 | 2.7 |
| W11 | 1 | 0 | 2.5 |
| Z07a, I03a, I03b | 1 | 0 | 2.3 (now equal to Z07b) |
| my 2.12a | 0 | 1 | 2.1 |
| W04 (a form 4 record) | 2 | 0 | form 4 is now current |

- A04, A05, N07, N08 stay 2; C14 and M04 are as before.
- N05 and Z04 have nothing left to deal with. D31 is only listed. Z08 reports a first line of another split.
- A deadlock record, read alone, names nothing to run again by name.
- Copies of the failure records of trial (v) read as 2.1 asks: a failure before the control is a control that failed; one after it is reported. I read copies because runs through the helper are trials and used in no rule.

## Decisions I settled myself
- **The limit of 1.3:** 60 s per command of the state. When git hangs that means three limits, because the hidden-file check stops after its first command fails.
- **How setpriv is started:** `setpriv --pdeathsig KILL -- CMD` runs through `Popen(..., process_group=0)`, started by the thread that then waits in `communicate(timeout=60)`. setpriv executes the command, so the command itself carries the parent-death signal.
- **How the group is ended:** `os.killpg(pid, SIGKILL)` at the limit.
- **1.1:** both of the block's ways together: a descriptor of the script's own for terminals and pipes, `select` for files and sockets. A terminal that cannot be opened anew gets no output.
- **The late signal:** it gets its own line, and the signals are blocked while the handlers are given back.
- **The handlers** are given back after the last line of every run, refusals and states alone included.
- **The held "this run" line** is written, then taken off the queue. At worst it stands twice, which I tried: it reads as one.
- **Robustness:** closed descriptors 0–2 get `/dev/null`, and the handler and `fail` go on writing when ending the processes fails.
- **The watchdogs** of `deadlock` and `inject` exit with 5.
- **The helper gained `part`, `inject`, `blocked`, `blockmark`, `output` and `standin`**, under the plan's rule of 2026-12-14 that trials taking more than a few commands live in the helper. The ea6c291 comparisons used my own tools, outside the repository, as the block allows.

## What differed from the block
- 2.2 also covers copies cut before the check started and copies cut inside a character.
- The records script reads `git status` error output as "not read", as the part script does.
- Trial (k) gained a reader of `part_trials.py`. Trial (l)'s directory without git now holds `setpriv`, so that only git is missing.

## For you to decide
1. **When a failed control stops being named.** The approved plan sentence (line 223 of ea6c291, 224 now) says "A control is named until its part has run again with the versions of its run and not with the option". The code clears it only once the part has run again with a good control. So if part 2's control failed, and its run again was cut off before its control, the failed control stays named even after its entries were killed by name; the exit code is 0 either way.
   - (a) Keep the code and say "until its part has run again with a control that reports every test of the suite". **I recommend (a).** It is the stricter reading: a run cut off before its control shows nothing about the cause.
   - (b) Clear it whenever the part has run again.
2. **A script failure with no control line.** When the check ended with an exit code before any control line and the script then failed in its state after, the run reads as a failed control, but the failure itself isn't reported. The same failure after a control line is reported.
   - (a) Report it whether or not a control line stands. **I recommend (a),** since the same script runs every part.
   - (b) Leave it to the failed control's "find the cause".
