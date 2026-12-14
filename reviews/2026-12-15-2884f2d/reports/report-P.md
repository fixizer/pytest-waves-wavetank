# Review P: `tests/mutation_part.py` at 2884f2d

**Verdict.** Items 1.1 to 1.7 are carried out as the block asks. Every trial of 1.8 that I repeated (all but (a)) gave what the block wants and what the implementer reported. Beyond 1.8 I found five defects with reproductions. None changes a verdict silently in the planned use (parts as background commands of this harness, one record each). Two can leave a part running after the record says "cut off", and two can make a record unusable for `tests/mutation_records.py`. There are also docstring mismatches, gaps in the plan's description of the trials, and nits.

Paths used below:
- `SP` = the scratchpad; `P` = `$SP/r288/P`; `PY` = `$SP/x39/venv/bin/python`
- `R` = `/root/pytest-waves-review-records/r288` (113 records; 6673 lines)
- `T` = `$P/tools` (my tools)
- `$P/repo` = my narrowed clone (commit 70f9ee0 on 2884f2d, tree clean; `tests/mutation_part.py` byte-identical to the review copy)

Line numbers are those of `tests/mutation_part.py` at 2884f2d.

## Findings, most serious first

### 1. A process whose name is not valid UTF-8 breaks every state and the handler — LEAVES PROCESSES, LOSES THE RECORD

- **Place:** `_table()` line 594 and `_running()` line 657 read `/proc/PID/stat` with `read_text()`. The `except (OSError, IndexError)` at lines 597 and 658 does not catch `UnicodeDecodeError`.
- **Trigger:** the kernel cuts a process name to 15 bytes. A script named `run_테스트실행기.sh` (`$P/bin/`, three lines, sleeps) has the name `run_\xed\x85\x8c\xec\x8a\xa4\xed\x8a\xb8\xec\x8b`, cut inside a character. Any such process on the machine is enough; mixed ASCII and Hangul file names give this in two of three cases.
- **Reproductions**, each while that script runs:
  - `$PY tests/mutation_part.py $R/u1-state.txt --state x`: traceback, exit code 1; the record holds only the command line.
  - A part started (`$R/u2-part.txt`): the same.
  - `$PY -B $T/badname.py u4-cut-off term-script` (process started during a part, then SIGTERM to the script alone): the record ends with `cut off by signal 15`. The traceback runs `cut_off:444 → _end_processes:682 → _family:641 → _table:594`, and the script exits with 1. The check and its run went on for 6.2 s, starting new workers, to the end of the run in progress; then the check ended and removed its directory.
  - `$PY -B $T/badname.py u5-normal-end end`: the record ends with `exit code: 0`, no state after; the script exits with 1.
- **Why it matters:** the `--state` form that the docstring names as the remedy fails the same way while the process lives.
- **Block:** 1.1 ("the handler ends the check and what is below it … Then the state is written") and 1.7.
- **Direction:** read bytes or `errors="replace"`, as line 595 does for the command line.

### 2. A second run of the script with the same RECORD writes into the middle of a running part's record — LOSES THE RECORD

- **Place:** `main()` lines 236 to 249. The record is opened for appending and written before anything is known about another writer.
- **Reproduction:**
  ```
  cd $P/repo; NARROW_ENTRIES=4,5 $PY tests/mutation_part.py $R/z1-same-record.txt --nice -10 --cores 4-7 -- &
  # after the control line: the same command again (exit code 2), then --state "..." on the same record
  ```
- **Record `$R/z1-same-record.txt`:** lines 35 to 70 are the refused start and lines 71 to 102 the state alone. The part's own lines follow: line 103 `killed blocked tests not skipped`, line 112 `killed reports not counted`, line 121 `exit code: 0`, line 122 `state after`.
- **How `tests/mutation_records.py` of the same commit reads it** (`$P/out/rec-z1.txt`, exit code 1):
  - Run #1: "ended: no exit code; no state after; last line 21:52:36".
  - Both entries: "holds it and has no line of it".
  - For the process ids of the running part: "its state before shows a process of a check: end it by its id before the next part".
- **Likelihood:** the same command line issued twice (a retry after a tool hiccup), or a `--state` on the record of a part that still runs.
- **Block:** 1.3 ("A refused start and the `--state` form append to RECORD, as now") is done as asked. 3.4 and 3.10 assume the runs in a record can be told apart.

### 3. A process that only names one of the two files counts as "a process of a check" — WRONG REFUSAL, false process in a state

- **Place:** `_processes()` line 620, `any(Path(argument).name in names …)`.
- **It happened unprovoked.** My first stall trial was refused because of another session's command. `$R/d-stall.txt`:
  ```
  1684899 git grep -n -o -E .{0,160}mutation_part.{0,200} -- . :!tests/mutation_part.py :!tests/mutation_records.py …
  start refused, exit code 2: a process of a check, of its runs or of tests/mutation_part.py: 1684899
  ```
- **Reproductions**, each refused with exit code 2:

  | Record | Process |
  |---|---|
  | `n1-tail.txt` | `tail -f tests/mutation_check.py` |
  | `n2-timeout-tail.txt` | `timeout 60 tail -f tests/mutation_part.py` (two processes listed) |
  | `n3-editor.txt` | a process with the file name as an argument, as an editor has |
  | `n4-pathspec.txt` | the pathspec `:!tests/mutation_part.py` |
  | `n5-elsewhere.txt` | a file of that name in another directory |
  | `n6-bash-c.txt` | `bash -c 'sleep 30; : tests/mutation_check.py'` |

  Not matched (`n7-not-matched.txt`): `tail -f tests/mutation_records.py`, `tail -f` of a record, the name in the middle of a `bash -c` string.
- **In a state alone:** `$R/n8-state-with-reader.txt` lists `1783141 tail -f tests/mutation_check.py`, and `tests/mutation_records.py` says "end it by its id before the next part".
- **Unconfirmed by a run:** the same in a state after a part. It is the same function.
- **Block:** 1.3 asks for "a process of a check or of its runs", and for the list to name a running `tests/mutation_part.py` except the script and its ancestors.

### 4. A second signal to the group during the handler's state ends the state's own commands, and the state does not say so — WRONG state

- **Place:** `_output()` lines 693 to 695 ignores how the command ended. `state()` line 352 prints "empty" for an empty answer. The commands run in the signalled process group.
- **Reproduction:** SIGTERM to the script alone, then SIGTERM to its group D seconds later (`$PY -B $T/second.py t4-sweep D …` and `$T/drive.py NAME worker term-script-then-group:D`).

  | Record | D | State after the cut-off |
  |---|---|---|
  | `t4-sweep-0.105.txt` | 0.105 s | line 41 `git status …: empty`; the state before of the same record (lines 4 and 5) has `NOT EMPTY` / `?? untracked-file.txt` |
  | `t3-dirty-second-group-0.13.txt` | 0.13 s | `commit: ` with nothing after it |
  | `t2-second-group-0.30b.txt` | 0.30 s | `python -m pip list:` followed by an empty line |

- **Consequences in `tests/mutation_records.py`:**
  - The empty commit: "cannot read: a state of … without its commit, its Python or its pip list", exit code 2.
  - The empty pip list: "its state after differs from its state before (another pip list): no line of it counts", with a report to the user.
- **What does hold:** a second signal to the script alone is passed over, as the implementer says (`i3-second-term`, `i4-second-int`, `i5-second-hup-after-int`).
- **Likelihood:** under this harness and under `timeout` no second signal comes at that moment. A second Ctrl-C or a repeated `kill` does it.
- **Block:** 1.1 ("Then the state is written").

### 5. With the standard output blocked, the handler never ends the processes — LEAVES PROCESSES

- **Place:** `cut_off` line 443 writes with `show=True` (`_say`, a blocking write to descriptor 1) before `_end_processes()` at line 444. `_Writer.write` holds the lock during `_say` (lines 336 to 339).
- **Reproduction:** `$PY -B $T/blocked.py y2-blocked-output 424`. The output is a pipe nobody reads, with 30 bytes of room after the first two lines; SIGTERM goes to the script alone.
  - The record got `cut off by signal 15` and nothing more.
  - The script stayed (main thread in `write`).
  - The check ran both entries to the end, unrecorded.
  - With room for the handler's own lines (`y1-blocked-output`, 700 bytes) the handler finished normally.
- **Likelihood:** under the harness the output is a file, so this needs a pipe or a terminal that is held. The last review could not check it.
- **Block:** 1.1 ("a signal that reaches the script alone").

### 6. DOCSTRING SAYS OTHERWISE

- **a. Lines 83 to 85**, "the names of the variables taken out (for a state alone, those of the list that are set in the environment of the command)". The state after a part, and after a cut-off, uses the wording of a state alone, because lines 355 to 360 key on `part`. In `$R/g h quoted.txt` the state before reads `variables taken out of the environment: CI, FORCE_COLOR, …` and the state after reads `variables of the list that are set in the environment of this command: CI, FORCE_COLOR, …`. The implementer's `g-color.txt` shows the same. Block 1.6 asked for the other wording for `--state` only.
- **b. Lines 25 to 28**, "the temporary directory of the system, /tmp" (also plan lines 208, 210, 211). The script takes what `tempfile.gettempdir()` answers (line 218). With `/tmp` full that is `/var/tmp`. Shown with `unshare -m bash $T/tmpfull.sh` (a full tmpfs over `/tmp` in a private mount namespace):
  - `$R/q1-tmp-full.txt` has `temporary directory: /var/tmp`.
  - A record below `/tmp` was accepted, and then failed with `No space left on device`.
  - In `$R/q3-part-tmp-full.txt` the samples say `temporary directory 819315 MB free` while `/tmp` had 0 KB, and the check worked in `/var/tmp/tmpqvg_s_ff`.
  - Only the state's line shows it. The limit of 500 MB cannot mark then.
  - Unconfirmed: the script taking `/var/tmp` while the check, a second later, takes `/tmp` again.
- **c. Lines 74 to 76**, "After every other cut-off the check's directory … is left". Not when the cut-off comes after the last entry (`i6-verdict`, `i7-pending`, `i8-wait`, `s5-term-group-norun`, `s6-term-script-norun`: "directories of a check: none").
- **d. Lines 53 to 54**, "another run of this script". It is told only by the file name among the arguments.
  - Two parts started 0.2 s apart with `python -m mutation_part` both ran (`w2-a.txt`, `w2-b.txt`).
  - Two started the usual way refused each other (`w1-a.txt`, `w1-b.txt`), which is the safe side.

### 7. The held "this run" line is written before failing tests that still wait — NIT with a consequence in the other script

- **Place:** lines 441 to 442.
- **Reproduction:** `$T/inj.sh i7-pending pending:2`, which injects only the moment of the signal. The record has `killed … tests failed: 16`, then `this run: …`, then `cut off by signal 15`, with no failing test listed; five lines waited in the queue.
- **Consequence:** `tests/mutation_records.py` reads it as "(16 failing): counts". Its rule of the five tests needs `bool(line.listed)` (its lines 598 to 602), so for an entry with at most five failing tests such a line would count without the rule.
- **Likelihood:** the window is under a millisecond for each entry.

### 8. TRIALS NOT REPRODUCIBLE (plan section 6 and `docs/design/part_trials.py`)

- **The helper does what the plan says:** `limits` 15 of 15; `narrow` (refuses a second time); `deadlock` (exit 143 after 15 s, state, processes none); `tempdir` (refusals for a file and a directory).
- **The plan's figures hold:** with `narrow 3 4 5 18 19 27`, entries 3, 4, 5, 18, 19 are killed (2, 16, 8, 8, 11 tests) and 27 survives, at 12 to 13 s a run. Records `pt1` to `pt4` in `$R`.
- **Safety:** the helper puts nothing into `/tmp` or `/`.
- **Gaps:**
  - **Trial (b):** "no process of the part is left … (`pgrep -af -- '--no-waves'` and `pgrep -af mutation_`)" cannot see a leftover worker of pytest-xdist. Its command line is `python -u -c import sys;exec(eval(sys.stdin.readline()))` (`$R/o1-kill-check.txt`, state after, process 1714056). The `--state` form finds it by its TMPDIR.
  - **Trials (b) and (d):** the plan does not say how "the script alone" and "the whole group" are addressed. The group needs the script in a group of its own, for which I used a new session.
  - **Trial (e):** "the copy of /proc/meminfo written back from the real file". After the bind the real file is hidden in that namespace, so a second copy taken before the bind is needed. The moments ("one run at a time") have no helper.
  - **Records of `deadlock` and `tempdir`:** they name a command line that was not typed (`pt2-deadlock.txt`, line 1).

### 9. Nits

- **Exit code 1** is both an unhandled exception in the script and the check's "not every entry killed". Seen with RECORD a directory (`IsADirectoryError`), RECORD below a file, and `/dev/full`. Exit code 2 is both a refusal and whatever the check's Python returns.
- **A record that fills during the part** (`unshare -m bash $T/full.sh`, a one-page tmpfs): the last line is cut in the middle (`$R/v1-record-full-copy.txt`), and the script ends with a traceback and exit code 1. In my run this came at the last line. That the check then goes on to the end of its run is unconfirmed for this case; it is what happens after any death of the script alone.
- **RECORD `/dev/null`** is accepted, and the part runs with no record.
- **A clean tree is `git status` alone.** A tracked file marked assume-unchanged and a test file hidden by `.git/info/exclude` start a part with "empty" (`$R/x1-hidden-changes.txt`).
- **Gaps are measured with the wall clock.** At unit level a clock stepped back gives "-85 s" and no mark.
- **Record layout:**
  - One run under `timeout` shows as three processes (`a2-state-beside.txt`).
  - There is a trailing space after "…mutation_part.py: " when processes follow.
  - After a stall, the sampler's sample can stand between a verdict line and the sample taken at that line. The counts in "this run" are right.

## Items of the block

| Item | Done as asked? |
|---|---|
| 1.1 | Yes. The script ended 0.5 to 0.7 s after the signal. The state was written under the real limit and under `timeout -k 1.5`. See findings 1, 4, 5. |
| 1.2 | Yes. Reentrant lock; no deadlock in (c) or in ten injected moments. |
| 1.3 | Yes: four reasons, exit code 2, reasons in output and record, option in the usage and in the state, ancestors passed over. See findings 2, 3, 6d. |
| 1.4 | Yes. |
| 1.5 | Yes. |
| 1.6 | Yes for all six points. The `--state` wording now also appears in the state after a part (6a). |
| 1.7 | Each point is taken in. Remaining mismatches: 6a to 6d. |
| 3.5 | Yes: the mark of 1.5, what the limits miss, the sentence on SURVIVED. |
| 3.12 | The plan has the trials and a helper. Gaps: finding 8. |
| 4.5 (the option) | Yes. |

The implementer's additions:
- **Subreaper:** works on aarch64. `prctl(37)` reads 0 before and 1 after.
- **Handler runs once:** yes.
- **Unbuffered record:** all 6673 lines of my 113 records are whole and in time order, except the deliberately filled one.
- **Grace:** a process ignoring SIGTERM was killed after 1.11 s.

## Trials of 1.8

| Trial | My command | My result | Implementer's records |
|---|---|---|---|
| (a) | skipped, as told | — | control 370 s, entry 366 s, 31 tests, nothing marked |
| (b) harness limit | background command, limit 40 s, `$R/b1-harness.txt` | "cut off by signal 15" and the state in the same second; processes none; only `/tmp/tmpjrkmeigl` left | the same (`b1-harness.txt`) |
| (b) `timeout` | `timeout -k 1.5 -s TERM 25 $PY tests/mutation_part.py $R/b2-timeout.txt --nice -10 --cores 4-7 --` | exit 124 after 25.49 s; cut off, state; only the directory left; not refused for its ancestors | the same |
| (b) SIGTERM, script alone | `drive.py b3-term-script worker term-script` | check, run, worker ended within 0.09 s; exit 143 after 0.6 s; state; directory left | the same |
| (b) SIGKILL, group | `drive.py b4-kill-group worker kill-group` | record stops; `--state` wrote the state; directory left | the same |
| (b) SIGKILL, script alone | `drive.py b5-kill-script worker kill-script` | check went on 10 s with new workers, ended, removed its directory | the same |
| (c) | `inj.sh c-deadlock held:1` | exit 143; cut off, state; no deadlock | exit 143 after 15 s |
| (d) | `drive.py d-stall2 control+5 stop-script:70`, NARROW_SLEEP=15, four entries | "75 s … more than 60 s apart"; "0 s … first sample less than 1 s after"; "7 s" (really 27.9 s), the same mark; fourth "28 s", no mark | the same pattern (75, 0, 6, 26 s) |
| (e) | `unit.py`; `unshare -m bash limits.sh e-limits` | boundaries right; file, space, memory and kill each marked their run; the run after the kill not marked; 8-second `pytest.ini` not seen. The `tox.ini` marked the control and the first entry | 15 of 15; the same, with the `tox.ini` marking the control only |
| (f) | records `f1` to `f5`, `f4-*` | each reason alone and two at once refused with exit 2; `--start-anyway` started with and without a reason and said so | the same |
| (g) | `$R/g h quoted.txt`, 12 variables set | all named, no value; entry killed by 8 tests | FORCE_COLOR named, killed by 8 |
| (h) | the same record; `--cores 9`, `4-`, `4-9`, `7-4` | name with `'` and spaces read back; exit 2 and no record each | the same |

## Beyond 1.8: tried and found right

- **Orphans.** With the check killed and the script signalled at once, the run and its worker went to the script and were ended (`o2-kill-check-term-script`). Without a signal, the state after lists them and they end within 0.8 s (`o1-kill-check`).
- **Zombies.** No zombie child of the script at any time, polled every 0.2 s, in a part on `tests/test_parallel.py`:
  - control and entry 4: 144 s (`z-parallel`);
  - control and entry 177, whose run hung for 207 s against 73 s (`z-hang`).

  So nothing piles up. Limits looked up: `pids.max` 18815 for the session's scope, 41394 for the user slice, `pid_max` 4194304.
- **Signal moments.**
  - Between handlers set and check started (`i1-subreaper`); right after the start (`i2-popen`).
  - Right after a verdict line (`i6-verdict`: the line has no "this run").
  - After the last line, with handlers still set (`i8-wait`).
  - During the state after a normal end (`i9-stateafter-term`: record ends with "exit code: 0"; `i10-stateafter-int`: exit 130).
  - SIGINT and SIGHUP to the script or the group (`s1` to `s4`: 130 and 129, directory left).
  - While the check has no run (`s5b-term-group-norun`, `s6b-term-script-norun`); at the command line (`s7-term-script-command`, `s8-term-group-command`).
- **Two parts.** A second part beside a first with `--start-anyway`, then cut off: the first was untouched.
- **A stubborn process.** A process of the run outside the tree that ignores SIGTERM was found by its TMPDIR and killed. The state came at 1.71 s (`k1-stubborn`). With a kill at 1.5 s there was no state, as documented (`k2-stubborn-kill-1.5`).
- **Priority and cores.** Script (three threads), check, run and worker were all at niceness -10 on cores 4-7. `--nice -30` is recorded as -20; the calling shell stays at 0.
- **Stalls.** Before the control line (`g1-stall-before-control`) and during the last run (`g2-stall-last-run`): marked. 50 s (`g3-stall-50`): no mark, as the limit says. Whole group for 70 s (`g4-stop-group`): marked.
- **Record paths.** A link into `/tmp`, a linked directory and a relative path below `/tmp` were refused with nothing created. Missing directories were made.
- **Unit level.** `_run`, `_cores`, `_arguments`, `_hindrances`, `_configuration_files` (`$P/out/unit.txt`).

## Not tried

- Trial (a) and anything on the full suite.
- An offline core.
- A real load of 16 (unit level only).
- A real memory shortage or out-of-memory kill (copies of the `/proc` files only).
- A fork storm, and the scan of `/proc` in `_end_processes`, which is not atomic (read from the code only).
- A container restart.

## Housekeeping

Checked at the end:
- No process of mine is left, by command line and by TMPDIR.
- No directory with `control/` is in `/tmp` or `/var/tmp`.
- No file of the eight names is in `/` or `/tmp`.
- No mount of mine remains.
- My two clones are clean.
- The review repository's index is older than my session.

Outside my two directories I touched three things, all undone:
- `/dev/shm/r288-r7.txt`, made by one record trial and removed.
- The check's own directory in `/var/tmp` during the full-`/tmp` trial, made and removed by the check.
- Private mounts inside `unshare -m` only.

Scratch stays in `$P` (`repo`, `repo2`, `tools`, `out`, `bin`, `faketmp`, `fakeproc`) and the records in `$R`.
