# Review P of `tests/mutation_part.py` and `docs/design/part_trials.py` at 322bc21

I could not save this as `$SP/r32/P/report-P.md`: the harness refuses report files from a subagent. Everything else ran as asked, with no file of the eight names created in `/` or `/tmp`.

## Verdict

I found no defect on the planned path (the path a full check takes) and no new defect off it.

- **Section 1 and 1.4:** every case gives on 322bc21 what the block asks, and on e8d91e0 the defect the block names. Where the implementer has a record of a case, it agrees with mine.
- **Beyond the cases, all four questions came out clean:**
  - (a) `wait_if_taken` never deadlocked or hung the script, whatever the order of a signal, two failures, the reader thread, the state after and `sampler.join()`.
  - (b) The bound after the kill holds, and no thread or pipe outlives a command.
  - (c) No child of the script or of the helper starts with SIGHUP, SIGINT or SIGTERM blocked. Trial (w) still writes nothing. A held signal is delivered right after its window, as the docstring says.
  - (d) The failure line stands where 4.5 puts it, and `tests/mutation_records.py` reports it.
- **What remains:** two small points on the documents, one missing trial for a change, and two nits of the helper.

## Where things are

- **Paths:**
  - `SP` = `$SP`
  - `R` = `/root/pytest-waves-review-records/r32/NAME.txt`
- **Clones** in `$SP/r32/P/`:
  - `repo`: 322bc21 with `narrow 3 4 5 18`, committed as 7562e60
  - `old`: e8d91e0 narrowed the same way, 983a683
  - `repo2`, `old2`: plain clones
  - `repo-r`: `repo` plus one printing entry, for trial (r)
  - `clone-\376-old`, `clone-\376-new`: clones whose path holds byte 0xfe
- **Python:** `$SP/x39/venv/bin/python`, with pytest-xdist 3.9.0.
- **Tools** in `$SP/r32/P/tools/`: the last lens's tools, re-pointed and extended.
  - `inject.py` gained these points: `afteralone`, `afterrefusal`, `cutoffwrite`, `failfirstcmd`, `failhalf`, `failafterrefusal`, `failalone`, `failanyway`, `bothfail2`, `bothfailsig`.
  - New tools: `sigblk.py` with `bin-sigblk/`, `bmref.py`, `fill.py`, `comma.py`.
  - `hang.py` gained the modes `escapeterm`, `escapeafter`, `afternote`.
- **Batches:** `$SP/r32/P/s1a.sh` to `s4.sh`, with logs in `$SP/r32/P/logs/`.
- Every trial ran after `mine.running` was gone, with one part-like run at a time.

## Findings, most serious first

### 1. NIT, documents: the bound is stated as 195 s, but a state in which git hangs takes about 196 s

**Place:**
- the docstring: "a state in which git hangs takes three limits and their waits, 195 seconds at most"
- plan line 212
- plan trial (u): "the start is refused within 195 seconds"

**Measured:**

| Run | Record | Time |
|---|---|---|
| Refused start | `s1-escape-new` | 195.9 s |
| `--state` form | `b-escape-alone` | 196.0 s |
| State after a cut-off | `b-escape-after` | 196 s after the signal (signal at 16.8 s, end at 212.8 s) |
| Implementer's refused start | `u-escape` | 196 s |

The three git commands take 3 × (60 + 5) s plus their starts. The state also runs `pip list` and `df`.

**How real:** off the path, since it needs a git that hangs. The bound itself holds.

**Fix:** say "three limits and their waits (195 s) and the rest of the state, about 196 s", and in trial (u) "within about 200 seconds".

### 2. NIT, documents: a process that a command of the state started in a session of its own is left alive and named nowhere

**Records:** `s1-escape-new`, `b-escape-alone`, `b-escape-after`, `b-escape-term`.

**What happens:**
- Each escaping git leaves a `sleep 612` in its own session. Three are still alive when the script ends.
- The state says "processes of a check, of its runs or of tests/mutation_part.py: none". The output says nothing.
- In the state after a cut-off they are children of the script, its subreaper, until it exits; then they go to PID 1.

**What the documents say:** the docstring only says such a process "can hold its output, which is then given up". Plan trial (u) says the trial ends them by id. Nothing says that the script leaves them alive and that no state names them.

**How real:** off the path. git, pip and df start nothing.

**Fix:** add to the docstring and to plan line 212: "such a process is not ended, and no state names it".

### 3. NOTE: the change to `cut_off` (block 1.3 (a)) has no trial

The implementer's report says `cut_off` got the change without a case. My case `cutoffwrite` (my `inject.py`): SIGTERM 2 s after the line of the control, and the write of "cut off by signal 15" raises `ValueError`.

| Script | Record | Result |
|---|---|---|
| e8d91e0 | `s1-cutoffwrite-old` | exit 143 after 14.6 s. The record ends at the control's "this run" line, with no state after. **The check, a run and a worker were left running**; my tool killed them. |
| 322bc21 | `s1-cutoffwrite-new` | exit 143 after 14.9 s. The processes are ended, and the state after "after the part was cut off" is written with processes "none". Only the cut-off line is lost, which is the injected fault. |

The change is right and it matters.

**Proposal:** add the point to the helper's `inject` (e.g. `cutoffwrite`) and to trial (v), so that both endings have a trial.

### 4. NIT, helper: `conditions` hands the part its own `sys.argv` instead of `shown`

`_conditions`, unchanged by this commit, passes `json.dumps(sys.argv)`, not the `shown` that `main` popped from `PART_TRIALS_SHOWN`.
- A `conditions` started by `blocked` would therefore name itself, not the command that was typed.
- That is not a documented use, but the helper docstring says "conditions, blocked and blockmark hand it to the command of the helper that they start".
- **Fix:** pass `shown`.

### 5. NIT, helper: a `blocked` record's first word is the inner Python

`m-blocked-pipe` begins `$SP/x39/venv/bin/python docs/design/part_trials.py blocked pipe 3 … -- $SP/x39/venv/bin/python -B docs/design/part_trials.py part …`. That is the inner `part`'s `sys.executable` followed by the outer argv. It is the same Python in every use the plan names, and the record still reads as a trial.

## The block's section 1 and 1.4: my results beside the implementer's

**y-bothfail** (my `inject.py bothfail:1`; also the helper's own `bothfail`)
- **e8d91e0** (`s1-bothfail-old`): exit 3 after 35.9 s, "running is False". One failure line and one state after, which lists the processes. The check, a run and 2 workers were left running.
- **322bc21** (`s1-bothfail-new`, `s1-bothfail-helper`): "running is True", exit 3 after 36.0 s and 36.2 s. One failure line, one state after with processes "none", nothing left.
- **Implementer** (`v7-bothfail`): same.

**e1-escape** (`bin-escape`, in the state before)
- **e8d91e0** (`s1-escape-old`): still running at 230 s, the main thread in ppoll, the record holds only its first line.
- **322bc21** (`s1-escape-new`): refused after 195.9 s. The commit, the status and the hidden files are each "not read … did not end within 60 s". The script had one thread throughout, and each command's pipes were closed after its wait.
- **Implementer** (`u-escape`): refused after 196 s.

**escunit with LIMIT 3** (`logs/escunit.log`)
- **e8d91e0:** `_command` and `_answer` were not back after 20 s each, and their pipes were still open.
- **322bc21:** both were back after 8.0 s, with no thread and no pipe left.
- **Implementer:** not run.

**The records script with the escaping git** (`out/s1-records-escape-*.out`)
- **e8d91e0:** killed at my 150 s cap (exit 137).
- **322bc21:** exit 2 after 65.2 s, with one line: "cannot read: git … status … did not end within 60 s".
- **Implementer:** 65.3 s, exit 2.

**v4-failinside** (the helper's `failinside`)
- **e8d91e0** (`s1-failinside-old`): exit 3. The record ends at the "this run" line: no failure line, no state after, nothing in the output.
- **322bc21** (`s1-failinside-new`): exit 3. The failure line is lost, which is the injected fault. The state after "after the script failed" is written, the output has the line and the traceback, and nothing is left.
- **Implementer:** same.

**A non-RecordError in `cut_off`'s writes** (my `cutoffwrite`)
- **e8d91e0 and 322bc21:** see finding 3.
- **Implementer:** no case.

**y-header** (my `inject.py`, and the helper's)
- **e8d91e0** (`s1-header-old`): −15, the first line only.
- **322bc21** (`s1-header-new`, `s1-header-helper`): 143 with "cut off by signal 15".
- **Implementer** (`w6-header`): same.

**A signal right after the last line of a state alone** (my `afteralone`)
- **e8d91e0** (`s1-afteralone-old`): 143, with "cut off by signal 15" written **after** the state. This is the e8d91e0 defect that the block found from the code; it is now reproduced.
- **322bc21** (`s1-afteralone-new`): −15, no line. With SIGINT (`s1-afteralone-int-new`): −2, no line.
- **Implementer:** no case.

**A signal right after the line of a refusal** (my `afterrefusal`)
- **e8d91e0** (`s1-afterrefusal-old`): 143, with "cut off by signal 15" after the refusal.
- **322bc21** (`s1-afterrefusal-repo`): −15, no line.
- **Implementer:** no case.

**Bytes that are not UTF-8**
- **e8d91e0:** accepts all four. Each run wrote a whole record and exited 1, with "?" in place of the byte:
  - an argument (`t-arg-old`)
  - RECORD (`t-rec-old-\377`)
  - the Python's path (`t-py-old`)
  - the clone's path (`t-clone-old`)
- **322bc21:** each of the four gives exit 2, no record and the new message. So do U+2028 and a `--state` label with 0xff.
- **Implementer:** the same for the argument, the Python and the clone.

**The first lines of `blocked` and `blockmark`** (`m-blocked-pipe`, `s-blocked-pty`, `s-blockmark`)
- **322bc21:** they name `…part_trials.py blocked pipe 3 …`, `…blocked pty 20 …` and `…part_trials.py blockmark RECORD`. All three read as trials.
- **Implementer:** same.

**`blockmark` refusals** (`bmref.py`, with nothing able to write; `logs/s1d.log`)
- **e8d91e0:** called as if inside a namespace, with writes stubbed. `/x-record.txt`, `/var/…` and `/usr/…` would create `/proc-copies-blockmark`, `/var/proc-copies-blockmark` and `/usr/proc-copies-blockmark`.
- **322bc21:** refused before anything: `/`, `/var`, `/usr`, `/tmp`, `/tmp/x`, `/var/tmp/x`, `/usr/tmp` and a symlink to `/tmp`. My records directory is taken.
- **Implementer:** same, in a namespace with a read-only `/`.

**failbefore**
- **e8d91e0** (`s1-failbefore-old`): exit 3, the first line only.
- **322bc21** (`s1-failbefore-helper`): the first line and the failure line, the traceback, exit 3.
- **Implementer:** same.

**failcmd**
- **e8d91e0** (`s1-failcmd-old`): the first line and the state before.
- **322bc21** (`s1-failcmd-helper`, `d-failcmd-new`): the same plus the failure line.
- **Implementer:** same.

**SIGINT after the handlers are given back**
- **e8d91e0 and 322bc21** (`s1-afterlast-old`, `-new`, `-helper`): −2, no line after the state after, and the KeyboardInterrupt traceback in the error output.
- **Implementer:** same.

## The implementer's decisions

**The 5 s bound (`AFTER_KILL`): confirmed.**
- Measured: 65 s per command, about 196 s for a state in which git hangs (finding 1).
- Threads: one throughout, or two in the state after a cut-off, where the second is the sampler that already existed. `communicate(timeout)` uses no thread.
- Pipes: the next command got new pipe inodes, and escunit shows no pipe left.
- In the state before, SIGTERM during a hung command ends the run at once (`b-escape-term`): "cut off by signal 15" and 143 at 10.5 s, and the hung command is killed by its parent-death signal.
- In the state after a cut-off, a second SIGTERM and a SIGHUP to the group are passed over, and the state after is whole (`b-escape-after`).
- In the state after a normal end, a SIGTERM during a hung command is noted (`b-afternote2`). The state is whole after 180 s, then the late line and exit 143.
- The `--state` form behaves the same (`b-escape-alone`).
- "Wait until the same deadline" after the 5 s is effectively 0 s. That is harmless, because the group was killed 5 s earlier.
- The process left behind is named nowhere (finding 2).

**`cut_off` without a case:** the change is right, and my case shows it is needed. A trial is missing (finding 3).

## Beyond the cases: what I tried and found right

### (a) `fail` waiting forever

- **`bothfail2`** (`a-bothfail2-new`, `-old`): the main thread fails first and holds the run 20 s while the sampler fails. Both scripts: exit 3, nothing left.
- **`bothfailsig`**: the sampler fails first, SIGTERM comes 5 s into its hold, then the main thread fails.
  - 322bc21 (`a-bothfailsig-new`): exit 3, one failure line, one state after, no cut-off line, nothing left.
  - e8d91e0 (`a-bothfailsig-old`): running False, and the check and a run are left.
- **Also all right:**
  - the reader thread (`v-reader`)
  - a failure in the state after (`v-stateafterfail`); the `--state` form then lists the stand-in (`v-stateafterfail2`)
  - `signalinfail` (`v-signalinfail2`)
  - `samplerfail` with the output blocked (`v-samplerfail-blocked2`): exit 3 in 31.3 s
- **Reading the code agrees:**
  - Whatever takes the run exits the process.
  - A handler never waits.
  - `fail` is never entered while holding the lock of the record or of the samples.
  - After `sampler.join()`, no thread can take the run.

### (c) The signal windows

**SigBlk:** `sigblk.py` polls `/proc` every 10 ms, and stand-ins of git and df log their own SigBlk. I ran seven setups (records `c-sigblk-*` and `R/sigblk.log`):
- a part
- a state alone
- a refused start
- the helper's `inject header`
- `blocked pipe none` around the helper's `part`
- `deadlock`
- `inject stateafterfail`

Every process started with SigBlk 0: the script, the check, the runs, about 50 workers per part, the helper, the stand-in, and the 4 to 8 stand-in gits and 1 to 2 dfs per run.

**Trial (w), `early`:** nothing is written (`c-early-helper` gives −15, `c-early-int-new` gives −2).

**A held signal in the first-line window** waits for the handler:

| Signal | Exit | Line written | Record |
|---|---|---|---|
| SIGTERM | 143 | "cut off by signal 15" | `s1-header-new` |
| SIGINT | 130 | "cut off by signal 2" | `c-header-int-new` |
| SIGHUP | 129 | "cut off by signal 1" | `c-header-hup-new` |

**A held signal in the other windows** (the last line of a state alone, of a refusal, and the end of a part, `c-inblock-new`): the script ends by the signal with no line after its last line.

### (d) The failure line before the `command:` line

| Where the failure line stands | Record | What `tests/mutation_records.py` at 322bc21 says |
|---|---|---|
| right after the first line | `d-failfirstcmd-new` | reported; "it did not start its check: run it again" |
| inside a half-written state before, after " <<the line was cut here>>" | `d-failhalf-new` | reported; did not start |
| after the state before | `d-failcmd-new`, `s1-failcmd-helper` | reported; did not start |
| after a refusal line | `d-failafterrefusal-new` | reported "before the command: line", named "a start that was refused" |
| after "started with --start-anyway although" | `d-failanyway-new` | not reported, as the rule says |
| in a state alone | `d-failalone-new` | reported "in a state alone" |
| in a trial | `s1-failbefore-helper` | not reported, as the rule says |

At e8d91e0 the same faults leave no line (`d-failfirstcmd-old`, `d-failalone-old`).

## The plan's trials on 322bc21

All as the plan says, and in agreement with the implementer's records in `/root/pytest-waves-check/trials/r5/322bc21/records`.

- **(b)** `timeout -k 1.5 -s TERM 30` (`b-timeout`): exit 124, "cut off by signal 15", the whole state after with processes "none". No check, run or worker held the output pipe (about 60 processes). The check's directory was left, and I removed it.
- **(c)** `deadlock` (`c-sigblk-deadlock`): 143 in 14 s, "cut off by signal 15", state after with processes "none".
- **(e)** `limits`: 18 of 18.
- **(f)** Refused as "the tree is not clean", each named:

  | What | Named as | Record |
  |---|---|---|
  | an empty `dist/` | `ignored dist/` | `f-d1-empty-dist` |
  | a `build/` that holds only `__pycache__/` | `ignored build/` | `f-d2-build-pycache` |
  | an untracked `tests/gone/` that holds only `__pycache__/` | `ignored tests/gone/` | `f-d3-pycache-only` |
  | an empty `.venv/` | `ignored .venv/` | `f-d6-empty-venv` |
  | a `.pytest_cache/` | `ignored .pytest_cache/` | `f-pytest-cache` |
  | a file hidden by `.git/info/exclude` | `ignored hidden-r32.txt` | `f-exclude` |
  | a changed file marked assume-unchanged | `h README.md` | `f-assume` |

  These started, with hidden files "none":
  - an empty directory that nothing ignores (`f-d4`)
  - a `__pycache__/` beside an empty directory (`f-d5`)
  - a `__pycache__/` at the root (`f-d7`)

  e8d91e0 refuses the same directories (`f-d1-…-old`, `f-d3-…-old`).
- **(l)**
  - A second signal to the group at 0.05, 0.3, 0.6 and 1.1 s (`l-second-*`): the state after is whole (26 keys), with one cut-off line, exit 143.
  - Without git (`l-nogit`): refused with "exit code 127: setpriv: failed to execute git".
- **(m)** `blocked pipe 3`: 143 in 0.6 s.
- **(p)**
  - RECORD as a directory, a path below a file, `/dev/null` or `/dev/full`: exit 2 each.
  - A record that filled, by `prlimit` on the running script after the control (`p-fill`): exit 3, "[Errno 27] File too large", nothing left, and the next `--state` run marked the cut line.
- **(r)** After BROKEN (`r-broken`), lines that read like the script's are written with the mark and read as output. Beyond (r), fake verdict lines with real entry names are read as lines of those entries. The records docstring documents this ("cannot be told from one"), and only a crafted change makes pytest print such lines.
- **(s)**
  - `blockmark`: only entry 2 is marked for memory, and the copies are removed.
  - `blocked pty 20`: 143 in 0.6 s.
  - `output` pipe, pty and stopped: the longest write took 8.61, 0.59 and 1.09 ms, and the shared descriptor stays blocking.
- **(t)**, in the `/tmp` of a mount namespace:
  - A directory of a check whose name holds a newline is refused as `/tmp/tmpabc?def` on one line, and the records script reads the record.
  - A hidden file whose name holds a newline is named `ignored ignored-by-trial?name.txt`.
- **(u)**
  - `u-term`: 143 after 197.8 s, three "not read", nothing left.
  - `u-killgrp`: after SIGKILL to the group, the hung git is gone.
  - `u-before`: refused after 181 s.
  - `u-nosetpriv`: refused for both reasons.
  - The escape cases are in section 1 above.
- **(v)** All points as the plan says.
- **(w)**
  - `stateafter`: 143 with the late line.
  - Five kinds of refusal with the output a closed pipe: exit 2 each.
  - A `python3.15t` stand-in: refused.
  - `GIT_DIR` and `GIT_WORK_TREE` are taken out, and the state reads `repo`.
- **(x)**
  - `conditions` with F `/tmp`, in a namespace with a private tmpfs over `/tmp`: refused, no record.
  - The function refuses `/`, `/tmp/x`, `/var`, `/usr` and the others.
  - The record of `conditions` begins with the command that was typed (`x-cond-first`).
- **(y)** (`y-comma`, in `R/fake,y/sub`)
  - Two samples and one "this run" line name `…/fake,y/pytest.ini`.
  - The 322bc21 records script names the file. The e8d91e0 one stops with "line 37: no line … in a form that it writes", exit 2.

## The diff, read in full

**Planned path:** nothing found. That covers the `UNWRITABLE` check (all 326 entry names are ASCII), the window around the first line, the `last=True` write of a state alone, and the unchanged `_part` path.

**Off the path:** findings 2, 4 and 5. I also checked these, and they are right:
- `cut_off` and `fail` now go on past a failure of any kind in each of their writes.
- `KeyboardInterrupt` and `SystemExit` are raised again, not treated as failures.
- `_end_group` copes when the first `communicate` already closed one pipe.

## Not tried

- Plan trials (a), (d), (g) to (k), (n) and (o).
- In (r), the case after a control that failed.
- `conditions` in full, which is the real path of (e).
- A state under load.
- A process in uninterruptible sleep. That is the one case in which `_end_group` leaves the group leader itself.
- A run as a user other than root.
- The full suite and the full mutation check, as instructed.

## My mistakes, each run again

| What went wrong | Superseded record or log | Rerun |
|---|---|---|
| My descriptor listing had a bug and the first `escunit` run lost its second half. | — | `logs/escunit.log` |
| My first `signalinfail` and `samplerfail` runs used `--part 1/4`, which ends before the second sample, so they are plain normal ends. | `v-signalinfail`, `v-samplerfail-blocked` | `…2` |
| My first no-git run hid `timeout` from the PATH. | — | `l-nogit` |
| My first `afternote` run armed the hang too late, so it is a plain normal end. | `b-afternote` | `b-afternote2` |

## Housekeeping, checked at the end

- No process of mine is left, and none is in another mount namespace.
- No check directory is left in `/tmp` or `/var/tmp`.
- No mount of mine remains.
- No file of the eight names is in `/` or `/tmp`.
- My seven clones are clean, and `$SP/review` is clean at 322bc21.
- I wrote only under `$SP/r32/P/` and `/root/pytest-waves-review-records/r32/`. That includes the record `t-rec-old-\377.txt`, whose name holds a raw byte; I kept it as evidence.
