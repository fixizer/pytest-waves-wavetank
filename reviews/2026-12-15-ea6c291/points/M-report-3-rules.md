## Review M3 of the 14 points in 4.2: rules, necessity, attribution

**Summary**
- None of the 14 points adds a public name or touches the README. I grepped README, CHANGELOG and CONTRIBUTING, and none of them names the scripts.
- None of them contradicts a settled rule.
- Three points change the wording of a sentence the user confirmed, and 4.2 rightly asks about them: P4 makes it stricter, P9 makes it wider, and the second half of P13 makes it looser.
- Five points are plain corrections under rules the user already decided, and they need no answer: P2, P6, P7, P14, and the first half of P13. The records-script half of P8 is the same kind.
- Two points need their 4.2 wording to name a real alternative:
  - P10: a script failure that happens before the control line.
  - P13: the STALE line of another commit, where the wording loosens a confirmed sentence.
- P12 needs a small tightening.
- Only P10 and P12, and P5 through a bug in the script itself, can occur in the planned path. The other points guard against off-path conditions.
- P1, P4 and P8 would be silent and on the unsafe side if their condition occurred. For them a code change is the honest answer, not a limit sentence.
- Two things outside 4.2 should be in it:
  - The implementer's rule that `git status` writing to its error output counts as "not read".
  - The helper not being told in the process list. This is the looser of two variants, and the stricter one is recorded nowhere.

| Point | Basis | Can it occur in the planned path? | Verdict |
|---|---|---|---|
| P1 (1.1) | plan 215, 211, 199; docstring lines 20–22 | No. A background command's output here is a regular file (checked). If it occurs, it is silent and unsafe. | CONFIRM |
| P2 (1.2) | plan 221, 232; the existing `_plain` | No. If it occurs, it is loud (exit 2). | NOT A 4.2 POINT |
| P3 (1.3) | plan 211 ("not read", own process group), 209, trial (b) | Practically no. If it occurs, it is loud. | CONFIRM, with the limit value and the mechanism marked as the implementer's |
| P4 (1.4) | plan 208, 209 | No. If it occurs, it is silent and unsafe. | CONFIRM, plus one docstring sentence |
| P5 (1.5) | plan 209 as written, arch 440, last block's 1.8 | Yes, through a bug in the state code (the class of u5) | CONFIRM |
| P6 (1.6, first) | plan 221, 211 | No (a window of microseconds) | NOT A 4.2 POINT |
| P7 (1.6, fourth) | plan 211, 221 | No, and harmless | NOT A 4.2 POINT |
| P8 (1.6, last) | plan 209, 217, 220 (4.4) | No. Only `GIT_EDITOR` is set here. | CONFIRM for the command of a part; the records-script half is not a 4.2 point |
| P9 (1.7) | plan 216, 222, 233, 228 | No. Trial records are never given to the script in a check. | CONFIRM |
| P10 (2.1) | 4.1; plan 199–201; plan 200; 4.6 | Yes: a restart during the control's run | CONFIRM WITH A CHANGE |
| P11 (2.3) | plan 225 | No | CONFIRM |
| P12 (2.4) | plan 223, 216 | Yes, rarely | CONFIRM WITH A CHANGE |
| P13 (2.6) | plan 200 against 225; plan 223 | No | First half not a 4.2 point; second half CONFIRM WITH A CHANGE |
| P14 (2.7: first, second, last) | plan 221, 223 | No | NOT A 4.2 POINT |

## Per point

**P1 (1.1)**
- **Basis.** Each rule is consistent with the change:
  - Plan 215 (decided 2026-12-12 and 2026-12-14): "The entry of a line runs again by name when, during its run, a sample shows …".
  - Plan 211: "A sample … at the line of the control and of each entry". For the handler, plan 211 says "it writes to the record only, never to its output, which could be blocked (since 2026-12-15)".
  - Plan 199: a part that is cut off "keeps the lines that it printed".
  - The script's own claims are false under a blocked output: docstring lines 20–22 ("with the time at which the line came") and the `_Writer` docstring ("an output that is blocked keeps nothing waiting").
  - m3-blockmark breaks plan 215 on the unsafe side: entry 2 was killed while memory was at 1023 MB, and its line counts.
- **Attribution.** The goal is a correction. Two things are the review's, and they rightly sit in 4.2:
  - A line's time is the moment the reading thread reads it.
  - The loss documented in plan 211 ("its failing tests that still wait to be read are lost") is narrowed. That sentence describes a consequence; it was never a user decision.
- **Necessity.** The defect cannot occur in the planned path:
  - I checked a background command here: `/proc/self/fd/1` and `fd/2` point to `…/tasks/<id>.output`, a regular file.
  - `_say` writes with `os.write` and swallows OSError.
  - It occurs only with a paused terminal or a stalled pipe, which is the plan's own trial (m).
- **Why a code change and not a limit.** A limit sentence would be honest only with a guard that refuses a pipe or terminal output. That guard is a new refusal reason, which is the user's to decide. The block's fix needs no new rule.
- **Caveat.** This rewrites the on-path loop to fix an off-path defect. Trials (a), (b), (d), (m) and (r) on the new code are what protect the planned path; section 5 already includes them.
- **Verdict:** CONFIRM.

**P2 (1.2)**
- **Basis.** Plan 221 (2026-12-15): "Every line of a record is a line of the script in a form that it writes … a file with any other line … is no record". Plan 232 commits the records "as the script wrote it", with nothing edited.
  - A writer that breaks its own lines makes the record unreadable.
  - `_plain` is already the script's way of writing values (lines 623, 726, 812, 989).
- **Attribution.** A plain correction. The block itself names the means.
- **Necessity.** None in the planned path. `TemporaryDirectory()` names use only `[a-z0-9_]`. The failure is loud.
- **Verdict:** NOT A 4.2 POINT. Keep the fix.

**P3 (1.3)**
- **Basis.**
  - Plan 211 (2026-12-15): a command that cannot be started, ends otherwise or is ended by a signal is "not read: …", and "the commands of a state run in a process group of their own, so that a second signal to the group of the script does not end them".
  - Plan 209: the command is "not detached …, so that the stop reaches every process of the part".
  - Trial (b): "afterwards no process of the part is left".
  - The own-group decision missed a condition: in x3, a hung command survives SIGKILL to the group.
  - The block keeps the own group and ties the command's end to the script, so plan 209 and plan 211 both hold.
  - The time limit adds a fourth way of being "not read", in line with the principle "a state never says what it has not read".
- **Attribution.** The review's, so 4.2 is right. The value N and the mechanism are the implementer's and should be marked as such, as 3.1 does for the other choices.
- **Necessity.**
  - Practically none: git runs on a local clone, pip runs with the version check and input off, and df reads a tmpfs.
  - If it occurs, it is loud: the part or the `--state` form hangs until the 2-hour limit. It also leaves a process that no state tells, which is harmless to the verdicts.
- **What I checked.**
  - `setpriv` (util-linux 2.41.5) is on the machine.
  - `setpriv --pdeathsig KILL` ended a child in its own group when the child's Python parent got SIGKILL.
  - Without it, the child survived; I killed it.
- **Risks for the trials to cover.**
  - The wrapper stands in front of every state command on the planned path.
  - `git status` counts any error output as "not read" (`errors_matter`), so a wrapper that writes to stderr would refuse every part.
  - With 1.5, a state after may be started from the reading or sampling thread, which then becomes the parent for the parent-death signal (prctl(2)). This is fine as long as the script exits as a whole.
- **Verdict:** CONFIRM.

**P4 (1.4)**
- **Basis.**
  - Plan 208 (2026-12-15, "what a clean tree does not see"). Its purpose: "an edit or a checkout during a part would change what the later entries run, and no line would show it".
  - Plan 209 refuses a file "ignored other than by a `.gitignore` file". That wording is the implementer's, and an untracked self-ignoring `.gitignore` meets it literally.
  - Narrowing it to the tracked `.gitignore` files is stricter and serves the purpose.
- **Attribution.** The review's: it changes the wording of a confirmed point toward the strict side, so 4.2 is right.
- **Necessity.**
  - None in the planned path, because nothing writes into the clone.
  - If it occurs, it is silent and unsafe: a stray test or conftest under `tests/` would change the runs while both states read clean.
- **Toy repository (in `$SP/rea6/M3/gi`).**
  - ea6c291's two lists give the same set, so nothing is reported.
  - `--exclude-from=.gitignore` names `tests/.gitignore` and `tests/test_stray.py`. It does not name `tests/__pycache__/` or `.pytest_cache/`.
  - It also names a tool cache that has its own `*` `.gitignore` the root file does not cover: `.mypy_cache/` in the toy, and ruff's `.ruff_cache/` would be the same. A part would then refuse in a clone where such a tool ran. That is the safe side.
- **Verdict:** CONFIRM. Add one docstring sentence on tool caches.

**P5 (1.5)**
- **Basis.**
  - Plan 209 (tagged 2026-12-15): "3 a failure of the script itself, such as a record that cannot be written, after which it has ended the processes … and said what failed without a traceback". Arch 440 says the same.
  - The decision behind it (last block's 1.8) asked this only for a record that cannot be written, "without a traceback where the cause is the file of the record" (report-D F7).
  - So ending the processes on every failure after the start extends the user's rule to what plan 209 already claims.
  - Printing a traceback for failures before the start agrees with 1.8.
  - Writing the state after a failure, and the order of the lines, are new.
- **Attribution.** The review's, so 4.2 is right. Correcting plan 209's over-statement is itself just a correction.
- **Necessity.**
  - Yes, through the class of a bug in the state code; the last round found one (u5).
  - Today such a bug gives a traceback, exit 3 and nothing ended. The next start then refuses on the leftover run's TMPDIR: loud, but an unclean end.
- **Verdict:** CONFIRM.

**P6 (1.6, first point)**
- **Basis.** Under plan 221, runs are told apart by their command line, so a "cut off" line written before a header belongs to the run before it. Plan 211 makes the mark of a cut line the only exception.
- **Attribution.** A plain correction.
- **Necessity.**
  - None: the window is microseconds.
  - It is harmless if it occurs. `cut_off` is read only where the control is missing (line 1131) and for a directory in a state after (line 1168), and a normal end leaves neither.
- **Verdict:** NOT A 4.2 POINT.

**P7 (1.6, fourth point)**
- **Basis.** Plan 211 says "a sample … at the line of the control and of each entry". Plan 221 reads those lines "by the forms that the check prints". The writer's test at line 814 is looser.
- **Attribution.** A plain correction.
- **Necessity.**
  - None: pytest's raw output after BROKEN does not start with a verdict word padded to nine columns. r1-broken needed a crafted entry.
  - It is harmless if it occurs. The reader takes only the first "this run" line after a line (lines 648–655), and the next window starts a few milliseconds later.
  - A limit sentence would be just as honest. The fix rides on the loop that 1.1 rewrites, under the same trials, so keep it.
- **Verdict:** NOT A 4.2 POINT.

**P8 (1.6, last point)**
- **Basis.**
  - Plan 209 (since 2026-12-14) takes out the variables "known to change the runs". The `GIT_*` variables change what the state reads, so the stated reason has to widen.
  - Plan 217 compares the state after with the state before.
  - Plan 220 (4.4) says the records script reads its checkout "as the command of a part reads it".
- **Attribution.**
  - For `tests/mutation_part.py`, the wider list is the review's, so 4.2 is right.
  - For `tests/mutation_records.py`, the change follows from 4.4 and is a plain correction.
- **Necessity.**
  - None in the planned path: only `GIT_EDITOR` is set here (I checked names only). It changes nothing git reads, and it will now be listed as taken out in every state.
  - No test calls git (checked), so the runs do not change.
  - If `GIT_DIR` or `GIT_WORK_TREE` were set, both scripts would be silent and unsafe.
- **Verdict:** CONFIRM. The records-script half is not a 4.2 point.

**P9 (1.7, every run of the helper is a trial)**
- **Basis.** Three confirmed statements disagree for `deadlock` and `conditions`, and the block widens plan 216 to every run of the helper:
  - Plan 216: "A run whose temporary directory `docs/design/part_trials.py` gave is a trial".
  - Plan 222: a trial "which it tells by the command line … as well".
  - Plan 233: records "name the command of the helper that made them".
- **Attribution.** It widens the wording of a confirmed sentence, so 4.2 is right.
- **Necessity.**
  - None for the check: plan 228 says the records of trials are not given to the script.
  - It does fix the reading in the trials of the records script: today c-deadlock read alone names entries 1–4.
- **Verdict:** CONFIRM.

**P10 (2.1)**
- **Basis.**
  - 4.1, plus plan 199: "A part that is cut off, by the limit of two hours or by a restart, keeps the lines… Its entries without a line run by name". Plan 201 rejects running a cut part again whole.
  - Plan 200: "find the cause and run the part again".
  - 4.6 for runs by name.
- **The block makes four readings:**
  - (a) Cut off means the check has no exit code. That is exactly plan 199's two causes: the time limit leaves "cut off by signal 15", and a restart leaves nothing.
  - (b) An exit code before the control is treated as a failed control (C14), as plan 200 says. A check killed on its own, for example "exit code: -9", falls here too, and "find the cause" fits it.
  - (c) A script failure before the control is treated as a failed control. This one is the review's own extension.
  - (d) A run by name that is cut off names nothing, as 4.6 says.
- **Attribution.** These readings are needed to carry out 4.1, so 4.2 is right. Only (c) has a real alternative: treat the failure as a cut-off and run the entries by name. None of the part's entries ran, so both re-run the same entries. (c) only adds "find the cause", which is the stricter choice. 4.2's parenthesis does not name it.
- **Necessity.** Yes: a restart during the first ~6 minutes of a part, while the control runs. The 2-hour limit cannot come before the control.
- **Side note.** If the failure line itself could not be written, for example because the record filled, the run reads as cut off. The command's exit code 3 still shows the failure, and plan 219 already has whoever starts the parts look at the exit code.
- **Change to the wording of 4.2:** "2.1 (when a control is missing because the part was cut off: the check has no exit code; and that a run whose script failed before the line of its control runs again as a part once the cause is found, like a control that failed, rather than its entries by name)".

**P11 (2.3)**
- **Basis.** Plan 225 (confirmed 2026-12-15): "ordered so that the order in which the records are given decides nothing". The code keeps the letter, but renaming a file changes the result (Z07a/Z07b), which defeats the purpose.
- **Attribution.** The review's reading of that purpose, so 4.2 is right.
- **Necessity.** None. Two lines of one entry in the same second need two runs at once, which the start refuses and the procedure forbids.
- **Note outside the block.** Across runs the order is the wall clock's (plan 211). A clock set back between two runs would put lines of one entry in the wrong order, not just tie them. The sentence that 2.3 asks for could say the order assumes the clock does not go back between runs.
- **Verdict:** CONFIRM.

**P12 (2.4)**
- **Basis.**
  - Plan 223 (confirmed): a run that did not start is named "until a run of the same command has started its check".
  - Plan 216 puts every run again into a record of its own.
  - The code compares the whole command line, record path included (line 1203), so the item can never clear.
- **Attribution.** The review's reading of "the same command", so 4.2 is right.
- **Necessity.**
  - Yes, rarely: a restart within the ~0.5 s of a part's state before, or a record that filled at its `command:` line.
  - The item then never clears. It does not change the exit code.
- **Why change it.** Comparing only the arguments after `--` lets a run in the other environment, a run with `--start-anyway`, or a trial clear the item. The check of a failed control (lines 1236–1241) excludes those, and 4.3 says a run with the option is used in no rule.
- **Change:** "Compare the Python and the arguments after `--` in the script's command line (the first line of the run), which a run that did not start has as well, and only with a run neither started with the option nor a trial."
- **Optional, same reasoning.** Today a run with the option that did not start is itself named: line 1201 comes before the `continue` at line 1207. Under 4.3 it should not be.

**P13 (2.6)**
- **First half.** Plan 200 says "alone it gives the entry the verdict STALE". Plan 225 says such an entry "gets no verdict". Both are confirmed text from the last block's 2.1. The new wording keeps both, and keeps the report and exit code 1. It is a wording fix that keeps the meaning, so per the user's standing instruction (2026-12-08) it needs no answer. NOT A 4.2 POINT.
- **Second half.**
  - By the letter of plan 200 ("only those of a run started with `--start-anyway` and of a trial are only listed") and plan 223 ("With a report to the user: a line STALE"), a STALE line of another commit would be reported. The script only lists it (lines 916–920).
  - The block changes the plan to match the script, which loosens a confirmed sentence.
  - The reading is sound. When that commit was the commit of the check, the reading after each part (plan 228) reported the line. `tests/mutation_list.py` also checks each commit before its runs.
  - 4.2 should still say plainly that it loosens the wording, and name the alternative: report the line, which is one condition in the script.
- **Change to the wording of 4.2:** "2.6 (that a line STALE of a run of another commit is only listed, where plan lines 200 and 223 would report it; it was reported when that commit was the commit of the check)".

**P14 (2.7: first, second and last points)**
- **(i) A "this run" line before the failing tests.** Plan 221 reads "the failing tests that follow the line of an entry 'killed'", and the script's own lines are read "wherever they stand". The reader stopping the list at a "this run" line (line 655) is in no rule, so the fix is a correction. It cannot occur: the check prints the line and its tests and flushes once (`mutation_check.py` line 2556). If it did occur, the line would list no test and run again, which is the safe side.
- **(ii) The first line.** Plan 221 reads the first line by the form the check prints, and plan 223 reports a first line of another split. Taking any first marked line silently skips that guard, so the fix is a correction. It cannot occur in the planned path, because the `PYTHON*` variables are taken out.
- **(iii) T05.** This follows from plan 221's own definition of a cut line ("one that ends with the mark of a cut"). Only the count of cut lines changes. Documenting it needs no decision.
- **Verdict:** NOT A 4.2 POINT. Keep the changes and the sentence.

## 4.2 as a whole

- **Over-scoped.** P2, P6, P7, P14, the first half of P13 and the records-script half of P8 are corrections. Listing them does no harm, but it buries the real choices. Split 4.2 into:
  - readings with an alternative: P1, P3, P4, P5, the part-script half of P8, P9, P10 with (c) named, P11, P12, and the second half of P13;
  - corrections, listed separately as needing no answer.
- **Missing from 4.2: `git status` stderr counted as "not read".**
  - This is the sixth point of 1.6 (part lines 588 and 650, `errors_matter`).
  - It widens the user's list of "not read" in plan 211, and with it a refusal reason in plan 209.
  - It is the implementer's choice, documented nowhere. The block has it written into sentences that carry the user's tag, without marking it.
  - The 3.1 list also lacks the control-character refusal and the early handler (second point of 1.6).
  - Add all three to 3.1, and put the `git status` point into 4.2, because it changes the meaning of a user rule, toward the strict side.
- **Missing from 4.2: the helper not told in the process list (3.1).**
  - The block only asks to mark it as the implementer's.
  - CLAUDE.md asks that such a choice be recorded "together with the alternatives", and the user has chosen the stricter variant every time.
  - Record the alternative (a Python that runs `part_trials.py` is told as a process of the script) and put it to the user.
  - Its reach is small. The trial's check and its runs are already told, so only the helper's own state before and after are not.
- **Also missing.** The time limit N and the parent-death mechanism of 1.3 should be marked as the implementer's.
- **A sentence of 4.2 to correct.** "What else this block asks corrects … by the rules already decided" does not hold for the `git status` point above.

## Not confirmed

- I ran none of the review's cases (x3, m3-blockmark, m-blocked, n1, x4, Z01–Z08, W11, c-deadlock). The defects come from reports P and R and the audits, checked against ea6c291's code by reading.
- I did not check whether the user has already answered any of these points.
- The planned-path verdicts rest on three things: one check of a background command's output, the names of the variables set here, and the procedure's prohibitions. None rests on a run of a part.
- I tested the parent-death signal once, with a single-threaded parent only.
- For P14 (ii), the claim that no warning comes before the first line rests on report R's readings of the real records, not on my own.

Nothing was written outside `$SP/rea6/M3/`, which holds only the toy repository `gi`. No process was left running, and no configuration file was created in `/` or `/tmp`.
