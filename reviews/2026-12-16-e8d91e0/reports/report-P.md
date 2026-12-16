# Review P of `tests/mutation_part.py` and `docs/design/part_trials.py` at e8d91e0

**Verdict.** Items 1.1 to 1.7 and the 4.2 decisions are carried out. Every section-1 case the block names gave, on e8d91e0, the same result the implementer reports. Going beyond the cases, I found:
- one defect that leaves processes running (a race when two threads fail, reproduced by fault injection),
- one hang (no limit on the wait after the kill of a state command),
- one wrong refusal (a directory holding only `__pycache__/`),
- five nits.

No lost record, wrong mark or wrong state was found.

Paths used below:
- `SP` = `$SP`
- Records: `R` = `/root/pytest-waves-review-records/re8/NAME.txt`
- Tools: `$SP/re8/P/tools/`; outputs: `$SP/re8/P/out/`
- Clones:
  - `$SP/re8/P/repo`: `narrow 3 4 5 18`, commit 5aa01e0
  - `repo2`: plain e8d91e0
  - `repo-r`: repo plus the crafted (r) entry
- Python: x39 (3.15.2, pytest 9.2.0, pytest-xdist 3.9.0)

Line numbers are those of e8d91e0.

## Findings, most serious first

### 1. Two failures at once: the second ends the first's ending of the part — LEAVES PROCESSES
**Place.**
- `_Ending.fail` returns at lines 1002–1003 when another thread has taken the run.
- `_part` then goes on as if the check had ended (lines 1100–1109): it sets the handlers to `note` and sets `ending.running = False`.
- The first `fail`, in the sampling thread, reads `running` only at line 1012. When it reads False, it skips `_ending_processes()`.

**Reproduction.** `python -B tools/injrun.py y-bothfail bothfail:1` (my `inject.py`; the real script, two moments injected):
- After the control, the sampler's `_sample` fails. Its `fail` takes the run and is held 20 s before line 1012.
- Meanwhile the main thread fails at its next line of the check.
- Output: `the sampler's fail goes on: running is False`; exit 3 after 36 s.
- `R/y-bothfail.txt`: `failed: a sample cannot be taken …`, then `state after the script failed`, whose processes are the check 2607070, a run 2607502 and two workers.
- `injrun` found the check, the run and both workers still running after exit 3 and killed them.

**Rules broken.**
- Block 1.5: "The handler and `_fail` end a part once: whichever starts first does it, and the other does nothing"; and whatever fails "ends the processes of the part".
- Docstring lines 188–201, the `_Ending` docstring, plan line 210.

**How real.** For real, the window is the few microseconds between `_take()` and line 1012 (one record write if a "this run" line is held). It needs a second, independent failure of the main thread in that window, for example a persistent `_sample` failure hitting both threads. It is not silent: the state after lists the processes, and the records script reports that.

**What differs from the real order, and why it does not matter.** The main thread's failure is injected in its write of a line, not in `samples.take()`. Both reach the same `except BaseException` → `ending.fail` (line 1103).

**Suggested fix.** In `fail`, when `_take()` fails, call `wait_if_taken()` instead of returning; or clear `running` only when this thread took the run.

### 2. The time limit is not a bound once the command's group is killed — HANGS
**Place.** `_command` line 827: after `os.killpg` there is a second `process.communicate()` with no timeout. The same code is in `tests/mutation_records.py` `_answer`, line 554.

**Reproduction 1, a real start.** `python -B tools/hang.py e1-escape escape`, using `bin-escape/git`, which runs `setsid sleep 612 &` and then `exec sleep 613`.
- At 61 s the limit killed `sleep 613`. `sleep 612` (a session of its own) still held the command's output pipe and error pipe.
- At 230 s the script was "STILL RUNNING", main thread in syscall 73 (ppoll). The start neither started nor refused.
- `R/e1-escape.txt` holds only its header. I killed the group.

**Reproduction 2, unit.** `tools/escunit.py` with `LIMIT = 3`: both `_command` and the records script's `_answer` were "NOT BACK after 20 s".

**Rules broken.** Block 1.3: a command not ended within the limit "is ended with its whole process group … and is named 'not read: … did not end within N s'"; docstring lines 155–156.

**How real.** git, pip and df start nothing, so I know no real trigger. A process in uninterruptible sleep would do the same. In the handler, a SIGTERM to the script alone would never end.

**Suggested fix.** Bound the second wait and name the command "not read" when it runs out.

### 3. A directory whose only content is `__pycache__/` refuses the start — WRONG REFUSAL
**Place.** `_hidden` line 855 passes `--directory`. Git then lists an untracked directory whose contents are all ignored as one entry (`tests/gone/`). `_made_by_python` (lines 862–864) finds no `__pycache__` component in that path.

**Reproduction.**
- `tools/fcases.sh` case f15, `R/f15-pycache-only-directory.txt`: with only `tests/gone/__pycache__/test_gone.cpython-315-pytest-9.2.0.pyc`, the state lists `ignored tests/gone/`, then `start refused, exit code 2: the tree is not clean`.
- Unit (`tools/unit.py hidden`): `foo/__pycache__/x.pyc` alone gives `ignored foo/`; 20 directories holding only `__pycache__/` are each listed.

**Rule.** Block 1.4 and docstring lines 99–103 except everything below a `__pycache__/` directory.

**How real.** A checkout that removes a package or test directory leaves its `__pycache__/`, for example a run again in a reused clone. The error is on the safe side and loud.

### 4. NIT — DOCSTRING SAYS OTHERWISE: `blocked` and `blockmark` records name the inner `part` command
- Helper lines 17–20, and plan line 234 ("whose records name the command of the helper that was typed"), say otherwise.
- `R/s1-blockmark.txt` line 1 names `…/part_trials.py part RECORD --`. `R/m-blocked-helper.txt` and `R/s3-blocked-pty.txt` name `part_trials.py part …`.
- They are still read as trials (the records script lists all helper runs as trials and names nothing to run again).
- The helper's own line 40 ("blocked and blockmark start their parts with it") contradicts lines 17–20.

### 5. NIT — HELPER UNSAFE: `blockmark` accepts a RECORD in `/`
- The refusal at lines 684–688 covers only "in or below" a temporary directory. `conditions` also refuses `/` and directories above.
- With RECORD `/x-record.txt` it would make `/proc-copies-blockmark` (line 695). I showed this by calling `_blockmark` with `mkdir` stubbed and the namespace check satisfied.
- The copies are removed at its end, but not on SIGKILL.

### 6. NIT — inconsistent exception handling in `fail` and `cut_off`
- `fail` line 1016 and `cut_off` line 980 catch only `RecordError` around record writes; the held-line write and the state catch `BaseException`.
- In `inject failinside`, the injected `ValueError` skipped the state after and the output: `R/v4-failinside.txt` ends at the "this run" line, with no failure line and no state after. The implementer's own v4 record is the same.
- So the relayed summary "Every case exits 3, with the failure line and one state after" overstates; their `report-e8d91e0.md` line 40 is accurate.
- In `cut_off`, such an exception would skip `_ending_processes()`.
- No real trigger: `write` raises only `RecordError`.

### 7. NIT — a few-bytecode window between the header and the early handler
- `inject.py header` (`R/y-header.txt`): header only, exit −15.
- Docstring lines 141–143 say a signal from the first line on writes "cut off by signal N".
- The records script reads the run as "did not start its check: run it again", which is right. Blocking the signals across the header write and the handler install, as `give_back` does, would close the window.

### 8. NIT — non-UTF-8 bytes in arguments are not written "as they are"
- `_arguments` (line 552) accepts lone surrogates (bytes that are not UTF-8).
- The header and the `command:` line then show `?` for them (UTF-8 "replace"), against docstring lines 48–51.

## The block's section-1 cases: my result beside the implementer's

| Case | Mine (e8d91e0) | Implementer |
|---|---|---|
| m3-blockmark (my tool, real run) | Entry 2's run marked for memory, entry 1 not; entry 2's line stamped at its real end + sleep; main thread in futex, not write; records script names entry 2, counts entry 1 | same |
| s1 (helper's `blockmark`) | same marks; header names `part` (finding 4) | same |
| m-blocked (my tool, 424 bytes of room) | Entry 1's line, its 2 tests and its "this run" stand before "cut off"; exit 143 in 0.65 s | same |
| m-blocked via `blocked pipe 3` | exit 143 in 0.6 s | — |
| s3 `blocked pty 20` | same as m-blocked, 0.6 s | same |
| `output` pipe / pty / stopped | longest write 1.00 / 8.55 / 1.65 ms, exit 0 | 8.5 ms / ~1 ms |
| v5 (`fail` with blocked output) | exit 3 in 31.3 s | 31 s |
| n1-newline-dir | Refusal names `/tmp/tmpabc?def` on one line; reads | same |
| t2 hidden newline | `ignored tests/hid?den.txt`, refused | same |
| t3 U+2028 (argument, Python path, clone path) | exit 2, nothing written | same (argument, Python) |
| x3 / u1 hung git, SIGTERM to the script | State after 3 min later with 3 "not read … did not end within 60 s"; exit 143; nothing left | same |
| u2 SIGKILL to the group | hung git gone | same |
| u3 hang in the state before | refused after 181 s | 183 s |
| u4 no setpriv | refused with its own reason | same |
| x4 / f11 untracked `.gitignore`; f12 egg-info; f13 `.pytest_cache/` | all refused | same |
| f14 install-like leftovers | starts | same (a real install) |
| x1-early | record unchanged, exit −15 | same |
| y8 / w2 signal in the state after | state after, then the late line, 143 | same |
| r1-broken | extra samples and "this run" lines after BROKEN, as documented | same |
| 1.5 betweenloop / reader / signalinfail | each exit 3, one failure line, one state after | same |
| 1.5 stateafterfail | exit 3; the `--state` form lists the stand-in | same |
| 1.5 failinside | exit 3, processes ended, no failure line, no state after | same in their record |
| closed-pipe refusals (6 kinds) | 2 each | 2 |
| python3.15t stand-in | told, refused | same |
| `GIT_DIR` / `GIT_WORK_TREE` | taken out; the state reads my clone | same |
| helper refusal (x) | `/tmp` in a namespace refused, nothing written; `/`, `/var`, `/usr`, below `/tmp`, a symlink to `/tmp` refused by the function | same |

Plan trials I re-ran, all as the plan says:
- (b) once, `timeout -k 1.5`: exit 124, state after whole
- (c)
- (e) limits, 18/18
- (f): exclude, assume-unchanged, skip-worktree
- (l) at 0.1, 0.5 and 1.1 s: state whole
- (m)
- (p) via `prlimit --fsize`: exit 3, processes ended, next run marks the cut line
- (r), (s), (t), (u), (v), (w), (x)

The plan and the repository are enough to redo (s)–(x). (t), (u) and the closed pipe of (w) need a few ad-hoc shell commands.

## Tried beyond, and found right
- **Output never waits.** Tried a closed pipe, a pipe whose reader exits, a full Unix socket and one with an 8 KB send buffer, `/dev/null`, `/dev/full`, a hung-up terminal, a 5000-byte line with 100 bytes of room, and a full pty. No write waited, and fd 1 stayed blocking. Whole parts with output to `/dev/full` and into a pipe whose reader exited ended with 0 and whole records.
- **No descriptor leak.** Across 54 check, run and worker processes, none held the output pipe.
- **Line order kept:** line, sample, failing tests, "this run".
- **Signal storm** (INT, TERM, HUP, INT, TERM in 0.75 s): one "cut off by signal 2", one state after, exit 130.
- **Late signal:**
  - at the "exit code" line or right after the state after: line and 143
  - in the block window, or after unblocking: −15, record whole, no line
  - SIGINT after the end: −2
- **Other failures:**
  - check killed: exit 4 with the "ended otherwise" line
  - a failure in the state before, or at the `command:` line: exit 3 with a traceback
  - a failure at the "exit code" line: 3, failure line, state after
- **Helper:**
  - the watchdog exits 5 and writes `RECORD.stacks` (hung git in the state after)
  - `part` and `inject` are refused beside a part
  - every helper run reads as a trial
  - `conditions` names the command that was typed and writes no `__pycache__/`
- **Units:**
  - `_runs_a_script`: 19 cases right
  - `_arguments` refuses `\x85`, U+2028 and U+2029
  - `_hidden` takes 0.02 s with 20,000 ignored files and 0.08 s with 20,000 untracked
  - a file or symlink named `__pycache__`, `src/pytest_waves.egg-info.bak/`, a `.mypy_cache` with its own `.gitignore`, a nested repository and a global excludes file all refuse
  - with descriptors 0–2 closed, nothing of the output reaches the record
- **A state command that forks and exits:**
  - if the child keeps the pipes, it is named "did not end" and killed
  - if the child closes them, the child is left, as documented

## Not tried
- A state under load; a process in uninterruptible sleep; a non-root run or another user's terminal; TCP-socket output.
- An environment whose PID 1 is in another mount namespace: the namespace check of `conditions` and `blockmark` compares with PID 1's.
- Trials (a), (d), (g)–(k), (n), (o), and `conditions` in full.

## Housekeeping
One error of mine: my SIGTERM to the `conditions` header trial hit the wrong process group. While it still ran, I removed its directories (`R/F` and its check directory in `/tmp`). Its part then failed by itself 15 s later (FileNotFoundError on the given temporary directory: it ended its processes, wrote its state after, exit 3). The helper raised on writing `F/tox.ini`. Nothing was written into `/tmp` or `/`.

I checked at the end:
- no process of mine is left (by my clone paths, the stand-ins, `sleep 61x`, `unshare`)
- no check directory is in `/tmp` or `/var/tmp`
- no mount of mine remains
- no file of the eight names is in `/` or `/tmp`
- my three clones and `$SP/review` are clean

I wrote nothing outside `$SP/re8/P` and the records directory.
