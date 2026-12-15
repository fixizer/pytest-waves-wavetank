# Review P: `tests/mutation_part.py` and `docs/design/part_trials.py` at ea6c291

**Verdict.** Items 1.1 to 1.10 of the block are done as asked. All nine findings of the last review are fixed or documented. Every plan trial I ran, (b) to (r) except (a), behaved as the plan says.

I found five new defects, each reproduced. None shows in the planned path, where a part runs as a background command whose output goes to a file. The most serious silently lets a line count when it should not: if the script's standard output blocks, lines are stamped late and the marks land on the wrong runs.

Paths used below:
- `SP` = `$SP`
- `P` = `$SP/rea6/P`; tools in `$P/tools`, outputs in `$P/out`
- `R` = `/root/pytest-waves-review-records/rea6` (69 records)
- `PY` = `$SP/x39/venv/bin/python`
- My clones, each committed and pushed nowhere:
  - `$P/repo`: `narrow 3 4 5 18`, commit a10e29d
  - `$P/repo6`: `narrow 3 4 5 18 19 27`, commit 4832a18
  - `$P/repo-r`: repo plus a crafted entry for (r), commit 7eab386

Line numbers are those of ea6c291.

## Findings, most serious first

### 1. Blocked output stamps lines late, puts marks on the wrong run, and loses lines at a cut-off — WRONG MARK, LOSES THE RECORD, DOCSTRING SAYS OTHERWISE

**Place:**
- The reading thread (`read()`, lines 792–796) queues bare lines, with no time.
- The main thread stamps a line when it takes it (`_Writer.write`, line 565) and then prints it (`_say`, line 571). The print blocks when the output blocks.
- The sample "at the line" is taken only after that print returns (lines 813 and 815).
- The sampler thread goes on meanwhile, so no gap appears and no "stood still" mark is set.
- Docstring lines 20–22 say "every line that the check prints, with the time at which the line came". Lines 167–169 say a run goes "from the sample at the line before … to the sample at that line".

**Reproduction (mark), in a mount namespace so that memory can be faked:** `cd $P && unshare -m $PY -B tools/blockmark.py m3-blockmark`
- After the control's "this run" line, the tool stops reading the script's output pipe and fills it.
- During the run of entry 2 it sets `MemAvailable` to 1048000 kB for 20 s, in a copy bound over `/proc/meminfo`.
- After entry 4's run has started, it reads the pipe again.
- Real run times: entry 1 ran 10:26:18–10:26:29, entry 2 ran 10:26:39–10:26:50, each followed by a 10 s sleep.

Record `$R/m3-blockmark.txt`:
```
38: 10:26:39Z | killed    blocked test skipped after other setup hooks …: tests failed: 2
39: 10:26:41Z sample: … memory available 1023 MB
40: 10:26:56Z sample: … memory available 1023 MB
45: 10:27:24Z this run: 66 s, 6 samples …; DOES NOT COUNT: less than 1024 MB of memory available
46: 10:27:24Z | killed    blocked tests not skipped: tests failed: 16        (it came at about 10:27:00)
53: 10:27:24Z this run: 0 s, 2 samples at most 0.1 s apart …                (not marked)
```
`tests/mutation_records.py` on it (`$P/out/m3-records.txt`, exit 1):
- `killed 'blocked tests not skipped' (16 failing): counts`, although its run had 1023 MB available.
- Entry 1 is named to run again "its run is marked: less than 1024 MB of memory available", a condition its own run never had.

**Reproduction (lost lines), trial (m) itself:** `$PY -B tools/blocked.py m-blocked 424`, record `$R/m-blocked.txt` lines 33–37.
- The control line is in the record at 10:16:34, but its "this run" line never comes.
- Entry 1 ended at about 10:16:46 while the output was blocked. Its line and its failing tests never reach the record.
- Then come "cut off by signal 15" at :54 and the state.

**When it happens:** only when the output blocks, for example a terminal paused with Ctrl-S, a stalled ssh session, or a pipe nobody reads (the plan's trial (m)). With the documented background command the output is a file.

**Block:** 1.5 asked only that the handler is not kept from ending the processes, and that is done. The plan's rule of a mark relies on each run's samples, which this breaks without any sign in the record.

**What would fix it:** take the time and the clock of a line when the reading thread reads it, and choose the run's samples by that clock. Or never let the main thread wait on the output. Either way, the docstring should say what a blocked output does.

### 2. A directory name with a newline breaks the record and falsifies the state — LOSES THE RECORD, WRONG STATE

**Place:**
- `_hindrances` line 680 joins directory names raw.
- The refusal line (421) and the `--start-anyway` line (425) are written without `_plain`.
- `_Writer.state` line 623 splits every value on `\n` before `_plain`, so a value holding a newline becomes a continuation line.

**Reproduction:** `cd $P && unshare -m bash tools/nldir.sh`. In that namespace `/tmp` is a private tmpfs holding `/tmp/tmpabc\ndef/control`. Record `$R/n1-newline-dir.txt`:
```
29:     directories of a check in the temporary directory: /tmp/tmpabc
30:     def
32: 2026-12-15T10:33:29Z start refused, exit code 2: a directory of a check: /tmp/tmpabc
33: def
```
- The reader says `cannot read: …n1-newline-dir.txt, line 33: no line of tests/mutation_part.py` and exits 2.
- That failure covers every record given with it, until the file is edited by hand, which plan line 230 rules out.

**Not run, from the code:** names from `git ls-files -z` in `_hidden` would split the same way in the state.

### 3. A state command that does not come back hangs the handler and outlives the stop — HANGS, LEAVES PROCESSES

**Place:** `_command`, lines 639–642: `subprocess.run` has no timeout and runs with `process_group=0`.

**Reproduction:** `$PY -B tools/hang.py x3-hung-git`. A `git` first on the PATH (`$P/bin-hang/git`) sleeps once a flag file exists; then SIGTERM goes to the script alone.
- Record `$R/x3-hung-git.txt` ends with `cut off by signal 15`, and 5 s later the script still runs.
- After SIGKILL to the script's group, as the time limit does, the hung `git` (pid 2169044, group 2169044, parent 1) is still alive. My tool then killed it.

**Docstring:** "a second signal to the group of the script does not end them". Nor does the stop that is meant to end the part. A timeout on the state commands would name the command as not read instead.

### 4. An untracked `.gitignore` hides files from both checks — WRONG STATE (the tree reads clean)

**Place:** `_hidden`, lines 655–670. An untracked `.gitignore` that ignores itself (`*`) hides files from `git status` and from both `ls-files` lists.

**Reproduction:** `tests/.gitignore` containing `*` plus a stray `tests/test_stray.py`. `$R/x4-untracked-gitignore.txt` reads `git status …: empty` and `hidden …: none`, and the part started. Also shown at unit level (`$P/out/unit.txt`).

The docstring's "ignored other than by a .gitignore file" covers this literally. A hidden file that changes the runs, such as a config file inside `tests/`, would then pass unseen.

### 5. A signal between taking the lock and writing the header belongs to the previous run — WRONG STATE (nit)

**Place:** the early handler is set at line 408; `end_cut_line` (410) and the header (412) come after it.

**Reproduction:** `$PY -B tools/injrun.py x1-early early --state "after the part"` on `$R/x1-early.txt`, a copy holding one complete part. The record gets `cut off by signal 15` right after that part's state after. The reader then reports the old part as `ended: cut off by signal 15; exit code 0; last line 09:58:43Z`, 3 minutes after it ended (diff of `$P/out/x1-before.out` and `x1-after.out`). The window is microseconds.

### 6. Docstring says otherwise (small points)

- a. **Handler sentence, lines 104–111:** it says the handler writes the state after. Before the check starts it writes only "cut off by signal N" and exits 128+N (`$R/y1-statebefore-git.txt`, `y2-statebefore-pip.txt`).
- b. **Signal during the state after a normal end** (`$R/y8-stateafter.txt`): the record ends at `exit code: 0` with no state after. The reader names the `--state` form, but neither the docstring nor plan line 211 says to run it in that case.
- c. **Exit codes:**
  - A refusal whose output is a closed pipe exits 120, Python's failed flush, three runs out of three (`$P/out/pipe-err.txt`).
  - Exit 2 for "the priority or the cores cannot be set" is not named in the usage.
- d. **Extra samples:** samples and "this run" lines also follow lines of pytest's output that read like a verdict (`$R/r1-broken.txt`: three extra, after the line BROKEN).
- e. **"A program whose name is python, with a version or without" (line 89; regex at line 948):** `python3.15t` and `python3.15d` are not told (unit).
- f. **`GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE`** in the caller's environment change what the state reads. Unit level: a changed tree read as clean with another repository's commit. These variables are not taken out.

### 7. The helper and the plan's trials — TRIALS / NIT

- a. **`conditions F`** writes `F/tox.ini` on the real file system (part_trials.py line 241). Only `F/sub` and `/proc` are private, and nothing refuses `F=/tmp` or `F=/`. Plan (e) says "nothing is put into /tmp, into / …", which holds only for an F outside them. Not run, by the hard rules.
- b. **Record names:** the record of `conditions` begins with the inner `tempdir` command, not the one typed (line 239; `$R/e-conditions.txt` line 1).
- c. **"The check that the script starts still uses /tmp"** (helper line 28) is false when `/tmp` cannot be used. In (o4) the helper's check worked in `/var/tmp`.
- d. **Bytecode:** run without `-B`, the helper writes `tests/__pycache__/mutation_part.cpython-315.pyc` into the clone. So does the inner `tempdir` of `conditions`, even when the outer command has `-B`. It is ignored by `.gitignore`, so the tree stays clean.

## The last review's findings now

| # | Finding at 2884f2d | Status at ea6c291 |
|---|---|---|
| 1 | A process name that is not valid UTF-8 | Fixed: (i) state form exit 0, a cut-off exits 143 after 0.46 s with its state, a normal end has its state after |
| 2 | Second run on the same record | Fixed (j): the same command, `--state`, a symlink, a hard link and `/proc/self/root` each exit 2 and write 0 bytes; after SIGKILL to the first run, `--state` writes at once |
| 3 | Processes that only name a file | Fixed (k): only a Python running `elsewhere/mutation_check.py` is listed, as designed |
| 4 | Second signal to the group during the state | Fixed (l): 10 delays from 0.05 to 1.3 s, states identical to the state before; a signal to a state command's group gives "not read: … ended by signal 15" (`$R/x8-…`) |
| 5 | Blocked output kept the handler from ending the processes | Fixed (m), exit 143 in 0.7 s. New consequences: finding 1 |
| 6a | Variables worded as in a state alone | Fixed (n) |
| 6b | `/tmp` full fell back to `/var/tmp` | Fixed (o) |
| 6c | "after every other cut-off the directory is left" | Fixed in the docstring |
| 6d | How another run is told | Documented; `-m mutation_part` is not told |
| 7 | Held "this run" line written before waiting tests | Documented (y6) |
| 8 | Trials not reproducible | Fixed, but for 7a and 7b |
| 9 | Nits | Fixed: exit 3, record fill, `/dev/null` refused, hidden files, `CLOCK_BOOTTIME`, `timeout` not listed, no trailing space. The untracked `.gitignore` hole is finding 4 |

## Trials: my result beside the implementer's

| Trial | Mine | Implementer's |
|---|---|---|
| (a) | not run, as told | control 370 s, entry killed by 31 tests |
| (b) background time limit, 40 s (`b1-harness`) | cut off and whole state within 1 s; no processes; directory left | not run (no b1 record) |
| (b) `timeout -k 1.5 -s TERM 25` | exit 124 after 25.38 s; state; directory left | same |
| (b) SIGTERM to the script alone | exit 143 after 0.59 s | same |
| (b) SIGKILL to the group | exit -9; `--state` wrote | same |
| (b) SIGKILL to the script alone | check went on about 11 s, then removed its directory; `--state` clean | about 8 s, same |
| (c) `deadlock` | exit 143 after 14.5 s; processes none | 143 after 14.7 s |
| (d) stall | 75 s, 0 s and 4 s runs marked; 26 s run not | same pattern |
| (e) `limits` and `conditions` | 18/18; four conditions marked; run after the kill and the 8 s `pytest.ini` not marked | same |
| (f) refusals | all refused, plus skip-worktree; `--start-anyway` runs | same |
| (g)+(n) 12 variables | all named, no values; entry killed by 16 tests | same |
| (h) | name with a quote and spaces splits back right; `--cores` 9, `4-`, `4-9`, `7-4`, `4,,5` exit 2 with no record | same |
| (i) to (r) | as in the table above and the findings; (o) also refuses a record below `/var/tmp`; (p) refuses a FIFO; record fill ends with exit 3, from the main thread and from the sampler (`prlimit`, `p3-fsize`); cut marks of 10 bytes, a mark without its end, two cut lines in a row all read right | same results where comparable |

## Tried beyond the plan and found right

- **Signals at every phase** (y1–y8, x1, x6): before the header, during the state before, after the subreaper, right after the check starts, right after a verdict line, while "this run" is held back, at `check.wait()`, during the state after, and Ctrl-C during the `--state` form (that form is skipped and the next one is paired).
- **SIGINT to the group:** exit 130, directory left.
- **Check killed by SIGKILL:** exit 4, "ended otherwise" line, the state lists the orphans, which ended 0.4 s later.
- **Processes:** a part under `timeout nice taskset` is listed once and `timeout` is not; a process of user nobody is listed by a root state.
- **Locks and files:** the lock leaves no files; the script writes nothing into the clone; every one of my records but `n1-newline-dir` is readable by the reader.
- **Speed:** `_hidden` with a 2538-file `.venv` takes 0.06 s.
- **Unit level:** `_runs_a_script` (38 cases), `_arguments` (control characters refused; `\x85`, `
` and `
` accepted, harmless to the reader, which splits on `\n`), `_plain`, `_record_refused`, `_run`.

## Not tried

- A file system without `flock`: none here. From the code, any `flock` error is refused with "another run is writing".
- `F=/tmp` for `conditions`, by the hard rules.
- Records under `/proc/sys` or `/sys`: they are accepted by the code; not written to.
- A non-root script.
- A real out-of-memory kill or a load of 16.
- A container restart.

## Housekeeping

Checked at the end: no process of mine (by clone path, by a TMPDIR beside a `control/`, and the `sleep 611` git); no check directory in `/tmp` or `/var/tmp`; no mount of mine; no file of the eight names in `/` or `/tmp`; all three clones clean.

Two errors of mine, both within my own trials:
- My cleanup matcher (`rea6/P/repo` also matched `repo6`) killed my own first run of (e). Its partial record is `$R/e-conditions-cut-by-my-tool.txt`; (e) was run again.
- One run of blockmark hung on a refusal caused by a directory left by my (m) trial. I killed it and ran it again.

Outside my two directories I touched only the check directories my parts made in `/tmp` and `/var/tmp`, now removed, and private mounts inside `unshare -m`.
