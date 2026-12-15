Review of the points in block 4.2: correctness and alternatives

SP = $SP. I read the code at $SP/review (ea6c291) without changing it. I ran the records script of ea6c291 in $SP/rea6/R/repo, which is clean at ea6c291. My files are in $SP/rea6/M1:
- gi/r: a toy git repository
- pd/: the parent-death trials
- c38/ and c38b/: two cases I built from G01
- *.out: the outputs

I ran no part, no suite and no mutation check. No file of the eight names exists in /tmp or /, and none of my test processes is left.

| Point | Verdict | Reason in one line |
|---|---|---|
| P1 = 1.1 | CONFIRM | The defect is real (m3-blockmark, m-blocked) and the wanted fixes both. At a cut-off the handler must not drain a queue whose lock the main thread may hold. |
| P2 = 1.2 | CONFIRM | Real (n1-newline-dir: exit code 2 for every reading that includes it). It corrects the code to the form of the record more than it settles a reading. |
| P3 = 1.3 | CONFIRM WITH A CHANGE | Real (x3). setpriv works (tried). Say three more things: the limit ends the command's process group; setpriv becomes a dependency; the moment between fork and prctl is not covered. |
| P4 = 1.4 | CONFIRM WITH A CHANGE (stricter) | Real (tried). Under the root .gitignore alone, files in `tests/*.egg-info/` stay hidden, and pytest 9.2.0 collects them (tried). An allowlist closes this. |
| P5 = 1.5 | CONFIRM WITH A CHANGE | The window must start at the `command:` line, or 2.1 reads a failure as a cut-off. After the check has ended, end nothing. End a part only once. |
| P6 = 1.6, first point | CONFIRM | Real (x1-early). A correction; it needs no decision. |
| P7 = 1.6, fourth point | CONFIRM | Real (r1-broken), though no verdict or exit code changes. Keep the forms in one place. |
| P8 = 1.6, last point | CONFIRM | Real. tests/mutation_list.py runs git the same way and is left out. GIT_EDITOR is set in this environment. |
| P9 = 1.7 | CONFIRM | Real (c-deadlock, e-conditions line 1). Harmless in a real check; makes the scripts and the plan agree. |
| P10 = 2.1 | CONFIRM WITH A CHANGE | The criterion is right against `_control_text`. It needs 1.5 from the `command:` line on. "Nothing named for a run by name" drops the only reminder for a 3.8.0 run (tried). |
| P11 = 2.3 | CONFIRM | Real (Z07a 1, Z07b 0). The path rank at line 425 feeds every `Item.order`. The last tie-break should be content, never the path. |
| P12 = 2.4 | CONFIRM WITH A CHANGE | Real (Z04). Comparing only the arguments after `--` is looser than plan 223's "the same command": a 3.9.0 run would clear a 3.8.0 run that did not start. |
| P13 = 2.6 | CONFIRM | Real (D16, D31). It rewords a sentence tagged as the user's decision; the other direction is equivalent. |
| P14 = 2.7 | CONFIRM | (a) Z03 real; one nit of wording. (b) Z08 real. (c) T05 only changes a count, so documenting it is enough. |

**P1 (1.1)**
- Real, as described. `write` stamps the line at 565 and prints it at 571. The sample at the line is taken only after that, at 813/815, and the sampler writes meanwhile.
  - In m3-blockmark, entry 1's line is at 10:26:39 (line 38). Its run closes at the sample of 10:27:24 (line 42) and takes in the two 1023 MB samples of entry 2's run (lines 39 and 40). So entry 1 is marked (line 45), and entry 2 reads "0 s" and is not marked (line 53).
  - In m-blocked, the control is at 10:16:34 with no sample and no "this run" line. Entry 1 is lost, and "cut off" follows at 10:16:54.
- The wanted gives the right run boundaries in both cases.
- The stall trial (d) still gives the same three marks. At SIGSTOP every thread stops, and whichever thread takes the first sample after the gap, it is the one in `resumed`.
- Simpler alternative: only take the output off the record's path (a thread of its own, or writes that drop what cannot go). The same two records result. The block's version is stricter, because the time no longer depends on the main thread at all, and it costs little. Keep it.
- Two cautions for the implementer:
  - The handler must not drain a `queue.Queue`. The main thread may hold its lock at the moment of the signal, which is the reason the last round's 1.9 gave. One way: the handler only stops the loop, and the loop writes what was read. Another: the reading thread writes under the record's lock.
  - `_fail` prints at line 729 before `os._exit`. With a blocked output, a failed script never exits, although its record is complete. It should not wait either.

**P2 (1.2)**
- Real. Lines 421 and 425 write raw. Line 623 splits values on "\n" before `_plain`. See n1-newline-dir lines 29–30 and 32–33.
- The names from `git ls-files -z`, `sys.executable`, and the clone's path in the header and in the `command:` line can hold a newline too.
- The wanted fixes it. `_plain` writes "?", which loses the character but is harmless: states are compared only on one machine, and "?" is even the shell wildcard that matches the name.
- Harmless residue: a name holding ", " still splits in the reader's lists (`State.listed`). It only changes the "(the part's own …)" note.
- Optional and not needed: `_plain` could also break the text of the mark of a cut. Today a directory in /tmp named "x <<the line was cut here>>", with control/ in it, makes the state before read as none. That change would also end T05.

**P3 (1.3)**
- Real. `_command` (lines 639–642) has no time limit. In x3, the script was still running 5 s after SIGTERM, and the hung git survived SIGKILL to the group.
- Tried (pd/parent.py): `setpriv --pdeathsig KILL` (util-linux 2.41.5) with `process_group=0`. The command dies when its Python parent is SIGKILLed, whether it was started from the main thread or from another thread. The wanted is right and keeps plan 211's group of its own.
- Proposed wording to add: "The limit ends the command's process group, not the command alone (a time limit of subprocess.run kills the child only). The wrapper sets the signal after the fork, so a script killed in that moment leaves that command: the docstring says so. The plan names setpriv (util-linux) among what the machine of the check needs: without it no command of the state can be read, and no part starts."
  - Tried for the second sentence: a parent-death signal set after the parent has ended never fires.
- Also say:
  - The limit must sit well above what pip list takes under load. Otherwise a loaded machine refuses its parts.
  - A state whose three git commands all hang takes three limits.
- Alternatives:
  - The limit alone does not cover SIGKILL to the group.
  - A PID namespace (`unshare --pid --fork --kill-child`) would also end what the command starts. It is not needed while git, pip and df start nothing.

**P4 (1.4)**
- Real. In the toy repository, an untracked tests/.gitignore holding `*` plus tests/test_stray.py gives:
  - git status: empty
  - `_hidden` of ea6c291: nothing
  - the block's command: tests/.gitignore and tests/test_stray.py, but not tests/__pycache__/x.pyc
- Residual blind spot: a file below a directory that the root .gitignore ignores stays hidden from both git status and the new rule. pytest 9.2.0 (plugins off) collects tests/x.egg-info/test_egg.py and tests/sub.egg-info/…. It skips build/, dist/, .pytest_cache/, __pycache__/ and venv/.
- Proposed wording: "A clean tree has no file that git does not track, ignored or not, except those below a `__pycache__/` directory and below `src/pytest_waves.egg-info/`, which Python and `pip install -e .` make. With the new code, x4 is refused and names `tests/.gitignore` and `tests/test_stray.py`, and so is a tree with `tests/x.egg-info/test_stray.py`."
  - In $SP/x39/repo, after `pip install -e .` and runs, those two are the only untracked files.
- Cost:
  - A .venv, build/ or dist/ inside the clone then refuses a start. The procedure puts none there.
  - Plan 208's "an environment under another name than .venv" becomes "an environment".
- The block's rule is the lesser option, if the user accepts this blind spot.

**P5 (1.5)**
- Real: lines 341–349, the window 770–800, and line 833. The reading thread (792–796) has no try.
- Corrections:
  - (a) Start at the `command:` line (767), not at the start of the check (770).
    - A failure of the first sample (769) or of Popen itself (770, for example EAGAIN) reaches `main()`. The record then holds only the `command:` line.
    - The records script reads that run as started, because its arguments come from that line (636–645).
    - 2.1 ("none and no exit code") then reads it as cut off: its entries run by name, and no "find the cause" is named. 2.1 relies on the failure line, and only 1.5 can write it.
  - (b) After the check has ended (lines 824–836), end nothing.
    - A normal end ends no process: what the runs left stays for the state after, and plan 223 reports "a process of a check in a state after".
    - If a failure in the state after ended those processes, the `--state` form would then find none, and that report is lost.
    - If they are left, the `--state` form, which the reader names because there is no state after, shows them. The next start refuses beside them meanwhile.
  - (c) End a part once.
    - `_fail` does not set `ending` (line 737).
    - So a failure while the handler runs, or a signal while `_fail` runs, ends the part twice. With a state after in `_fail`, two states after get written. The reader then takes none (line 600: more states than a part writes).
- Proposed wording: "Whatever fails in the script once it has written the `command:` line (the first sample and the start of the check included), also in the reading thread, ends the processes of the part as `_fail` does while the check runs… A failure after the check has ended ends no process: what the part left stays for the state after, as at a normal end, and the `--state` form writes it. `_fail` and the handler end a part once: the record gets one state after at most. The output written at a failure waits for nothing (1.1)."
- Plan line 209, docstring lines 135–138 and architecture line 440 then say "while the check runs".

**P6 (1.6, first point)**
- Real: the early handler is set at line 408, before 410 and 412. In x1-early, line 98 is "cut off" after the previous run's state after.
- Fix: set the handler after the header is written.
- This is a correction, since runs begin at their headers (plan 221). It is no open reading.

**P7 (1.6, fourth point)**
- Real. In r1-broken, a second control line at 39 gets a sample and a "this run" line at 40–41. Under the wanted, the whole entry lines at 42 and 45 keep theirs.
- Effect today:
  - In the reader: none. The extra "this run" lines find no waiting line (649–655).
  - On the part's run boundaries: seconds at most.
- Still right: plan 211 says "at the line of the control and of each entry", and with 1.1 the reading thread has to decide which lines those are.
- Suggestion: keep the forms of the control, of an entry and of the first line once, in mutation_part.py, which the reader imports. Today the part's VERDICTS (282) and the reader's forms (163–171) are kept apart.

**P8 (1.6, last point)**
- Real: line 641, the reader's `_git` (449–458) and `part._hidden` (464). Audit 1 reproduced it in the reader.
- Taking out GIT_* costs nothing, since neither the check nor the tests run git.
- Notes:
  - GIT_EDITOR is set in this session's environment, so every record will name it among the variables taken out. Harmless.
  - tests/mutation_list.py runs git with the caller's environment too (272–286; `merge-base … HEAD` and `ls-files` read whatever repository GIT_DIR names). It is outside this commit. The plan can say the three scripts run without GIT_* variables.
  - Stricter, and not needed here: a configuration such as a `core.fsmonitor` hook can still hide a change from git status. Adding `-c core.fsmonitor=false` to the state's commands would cover it. In the global configuration I read (user, credential, includeIf) nothing of the kind is set, and there is no system configuration.

**P9 (1.7)**
- Real:
  - c-deadlock: line 1 is the helper's `deadlock`, the directory is /tmp, so lines 381–385 do not take it for a trial.
  - e-conditions: line 1 names the inner `tempdir`, not the command that was typed.
- Right and simple. A real part never runs through the helper, so it never misreads one.

**P10 (2.1)**
- The criterion matches `_control_text` (1127–1140). Tried with the script of ea6c291:
  - N05: exit code 0, with "find the cause" named for ever.
  - C14: exit code 1.
- (a) It holds only with 1.5 starting from the `command:` line (P5 a).
- (b) "For a run by name cut off before its control nothing is named" removes the only reminder for a run with pytest-xdist 3.8.0. No rule names that run's entries, because `_again` reads only runs in the rules.
  - c38/ (G01's 3.8.0 run cut off before its control): today it is named "…find the cause and run the part again", with exit code 0. Under 2.1 it would be named for nothing.
  - c38b/ (the same run cut off after its first entry): named for nothing already today, exit code 0. Only NOT CHECKED HERE points at it.
- Proposed wording: "For a run by name with the versions of the check, cut off before its control, nothing is named… A run with pytest-xdist 3.8.0, cut off before its control, stays named ('cut off before the line of its control: run it again') until a later run with the same arguments and versions has a good control."
  - Stricter, and closing an existing gap: name the after-control case as well.
- (c) Add to the docstring:
  - A crash of the script that writes nothing (SIGSEGV, or a signal it does not catch) reads as cut off; only the command's exit code shows it.
  - So does a record that filled before the control; its cut line shows it.

**P11 (2.3)**
- Real: Z07a gives 1 and Z07b gives 0, with the same contents.
- The rank by path (lines 425–427) is part of `Item.order` (204–206). Every order across records uses it:
  - in `_dealt`: line 1153, line 1202 and line 1238
  - in `_again`: lines 1294 and 1306
- Changing the rank changes all of these; changing only line 911 would not.
- The final tie-break should be content, such as the run's first line, never the path.
- The tie cannot happen in a valid check: it needs two runs at once, which the start refuses, or a clock set back. The point is determinism.

**P12 (2.4)**
- Real: in Z04, "did not start" stays. The two first lines differ only in RECORD.
- Comparing only the arguments after `--` is looser than plan 223's confirmed "a run of the same command":
  - A 3.9.0 run by name with the same words clears a 3.8.0 run that did not start, and nothing else names that 3.8.0 run.
  - A run with `--start-anyway` clears a run without it.
- Proposed wording: "Compare the first line of each run without its RECORD: the Python, the options before `--` and the arguments after it, which a run that did not start has as well." Z04 still clears under it.

**P13 (2.6)**
- Real:
  - D16: exit code 1, "reported without a verdict".
  - D31: exit code 0, listed apart.
- The block's direction keeps the script and plan 225. But it rewords plan 200, a sentence tagged "the user's decision of 2026-12-15". The user should see it as that.
- The other direction (the entry gets the verdict STALE and is also reported; 225 drops STALE from its three kinds) gives the same exit code and the same report, but changes code before the check. I recommend the block's direction.
- The second half is right: a STALE line of another commit says nothing about the commit of the check.

**P14 (2.7)**
- (a) Z03 is real (exit code 1, "no failing test is listed"). Nit: the reader ends the list at any line of the check that is not a failing test (626–627). Write "up to the next line of the check that is no failing test".
- (b) Right (Z08, per the audit).
- (c) T05 only changes the "N line(s) cut" count, so documenting it is enough. The stricter option is the one under P2.

**The points as a whole**
- Interactions:
  - P5 (a) is a precondition of P10.
  - P1 and P5 meet in the reading thread's failures and in `_fail`'s output.
  - P10 (b) and P12 both concern 3.8.0 runs, whose only reminders are items under "to be dealt with".
  - P11's rank feeds every order across records.
  - P2's optional cut-mark change would end T05 (P14 c).
- Missing from 4.2:
  1. What a failure of the script after its control means. With 1.5's state after, such a run reads like a cut-off: its earlier lines count, and nothing under "to be dealt with" names the failure (it shows only in the run's description, 1356–1357). Today the missing state after at least names the `--state` form. My recommendation: name it with a report to the user. Stricter: none of its lines count, and the part runs again.
  2. 1.6's second point accepts that a signal during the state after of a normal end is not caught (the handlers are restored at 824–825; see y8). That settles a reading. The alternative is to keep the handler until the state after is written.
- In 4.2 but no open reading: 1.2 and the first point of 1.6 correct the code to the form of the record, and the fourth point of 1.6 applies plan 211. Listing them is harmless.

**What I could not confirm**
- P1: that the drain at a cut-off can be done as I describe. I reasoned it; I did not try it.
- P3: that setpriv has no parent check. Inferred: it cannot know the original parent, and a signal set after the parent ended never fires (tried). That git, pip and df start nothing: the clone has no submodules and no fsmonitor setting, but I traced nothing (no strace here).
- P5 (a): read from the code at lines 767–770, not run.
- P12's 3.8.0 effect: read from the code and the block's wording, not run.
- P10 (b) and P4 were tried as described above.
