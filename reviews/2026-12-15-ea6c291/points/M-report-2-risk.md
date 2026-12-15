## Review of the 14 points (block 4.2): implementation risk and testability

**Scope.** I read `tests/mutation_part.py`, the relevant parts of `tests/mutation_records.py`, `docs/design/part_trials.py` and plan §6 at ea6c291. I ran no part, no suite and no `mutation_check.py`. The evidence comes from small toys in `$SP/rea6/M2/`; several import the real `_Writer`, `_Samples`, `_fail` and `_part` of ea6c291 (read only, `python -B`). For `_part` the toy used a stand-in check (`fake_check.py`) and pointed `REPO` at my throwaway clone `M2/gi-clone`. Nothing was written outside M2. The review clone is still clean, no stray configuration file is in `/` or `/tmp`, and no process of mine is left.

| Point | Risk | Verdict | Reason |
|---|---|---|---|
| P1 (1.1) | high as worded | REPLACE | The block's mechanism (the reading thread stamps, samples and writes) rewrites the loop that every line of the planned path goes through, to fix a path the plan never uses. Making the output non-blocking meets both of the block's Wanted cases with about 10 lines. |
| P2 (1.2) | low | CONFIRM WITH A CHANGE | Apply `_plain` to each item of a multi-line value, and keep the command lines exact. |
| P3 (1.3) | medium | CONFIRM WITH A CHANGE | The time limit is worth having. The wrapper adds a dependency and has traps (TimeoutExpired, the thread that starts it, the records script). The block's case does not reach the parent-death signal. |
| P4 (1.4) | low | CONFIRM | Verified in 8 git cases. Same number of git walks as today, about 11 ms each with a 2535-file venv inside the clone. |
| P5 (1.5) | medium | CONFIRM WITH A CHANGE | `_fail` must reach its exit whatever fails inside it, run once, and never wait for the output. Two latent defects reproduced. |
| P6 (1.6 first point) | low | CONFIRM | Moving one line. |
| P7 (1.6 fourth point) | medium, for no gain | NOT NEEDED | No verdict or mark changes. Doing it copies the check's line forms into the script that every line passes through. Document instead. |
| P8 (1.6 last point) | low | CONFIRM | Two places. The records script uses the variable names only as a key. |
| P9 (1.7) | low | CONFIRM | The refusal trial must be unable to write `/tox.ini`. |
| P10 (2.1) | low to medium | CONFIRM | The cases decide. Add a record that P5 writes. |
| P11 (2.3) | low | CONFIRM | Sort keys only. |
| P12 (2.4) | low | CONFIRM | One comparison. |
| P13 (2.6) | none | CONFIRM | Wording only. |
| P14 (2.7) | low | CONFIRM | Safe: only the check prints lines indented by 12 spaces, and only as failing tests. |

### P1: blocked output (REPLACE)

**Evidence.**
- I ran the real `_part` of ea6c291 with a stand-in check and an output pipe that stops being read after the control line (`toy_part_drive.py`).
  - Today: the main thread sits in `write` (syscall 64). The lines of entries one and two never reach the record before "cut off by signal 15". This is the same as m-blocked.
  - The same run with only `_say` replaced, so that it writes when `select` says fd 1 can take the line and otherwise leaves the line out of the output: every line is stamped with the second the check printed it. The order is line, sample, tests, "this run", and "cut off" comes after them (`toy-part-nonblocking.txt`). Stamps at print time also give m3-blockmark the right runs.
- On the planned path the output is a file, `select` always says writable, so nothing changes there.

**What the block's mechanism needs to be safe**, each shown by a toy where marked:
- The handler must not take anything out of a `queue.Queue`. When the main thread is interrupted inside `get`, it holds the queue's lock and the handler hangs (`toy_queue_handler.py`: HANG). A `SimpleQueue` does not hang.
- The handler must not take a sample. The main thread holds the non-reentrant `_Samples._lock` at every line of an entry, and a handler that calls `samples.take()` hangs (`toy_samples_handler.py`, real classes: HANG). So "line, sample, tests, this run" cannot be kept for lines written at a cut-off.
- The handler cannot read the check's stream itself: it waits as long as the reading thread does (`toy_handler_reads_pipe.py`).
- If the reading thread writes, the reading thread and the sampler take the record's lock and `_Samples._lock` in opposite orders. That can deadlock silently. One sample takes 0.3 ms (at most 1.1 ms here), so a part would hit it at about 1e-4 per line of an entry. The trials (about 100 lines) would almost never reach it; the full check (about 360 lines) would at about 2%. Only fault injection, such as a slow `_sample`, shows it.
- The held "this run" line would be shared by three threads and needs the record's lock.
- Trial (c)'s hook would then fire in the reading thread, so its text ("the main thread ... holds the lock") becomes false.

**Proposed wording for 1.1, keeping its cases.** "The script never waits for its output. It writes a line to its output only when the output can take it at once, and otherwise leaves it out of the output, never out of the record. This holds for every line it shows: in the loop, in `_fail` and at the end. The loop, its queue, the hold of the 'this run' line and the handler stay as they are. With the new code: m3-blockmark marks entry 2 and not entry 1; in m-blocked entry 1 and its tests stand before 'cut off'; and `_fail` with a blocked output exits with 3. Docstring lines 128–131 and plan line 211 say what a blocked output does, and that a signal can still lose only what the check printed in that moment."

**Option, if the user wants the strict cut-off.** Use a `SimpleQueue`, and let the handler write the lines left in it before "cut off", without their samples. Those lines then do not count, which is the safe side.

### P2: newlines in values (CONFIRM WITH A CHANGE)
- Apply `_plain` to each name, path and process of a multi-line value. Applied to the joined value, it would turn `pip list` into one line.
- `_arguments` accepts U+0085, U+2028 and U+2029, which `_plain` replaces. If the command lines went through `_plain`, the words that `tests/mutation_records.py` reads (`_held`) and compares (P12) would no longer be the check's. Wording: refuse those characters in `_arguments`, and leave the command lines out of `_plain`.
- Extra case: a hidden file whose name has a newline (from `git ls-files -z`).

### P3: time limit and parent-death signal (CONFIRM WITH A CHANGE)
**Verified here:**
- `setpriv --pdeathsig KILL` stops a command outliving SIGKILL to the parent's group; without it, the command survives (`pdeath_drive.py`).
- The signal follows the thread that started the command. A command started by a thread that then ended was killed with that thread (`pdeath_thread2.py`).
- A missing command gives exit code 127 with "setpriv: failed to execute git: ...", where today it is "could not be started".
- `subprocess.run(timeout=)` raises `TimeoutExpired`, which is not an OSError, and kills only the direct child. The command's own child stayed alive until I used `killpg` on the command's group (`toy_timeout_group.py`).
- setpriv costs about 1–5 ms per command. A whole state takes about 0.5 s, of which `pip list` is 0.43 s.

**Failure modes:**
- If `TimeoutExpired` is not caught, it escapes `_command`. In the state before, it reaches `main()` (traceback, exit 3) instead of a refusal. In the handler, it escapes into the interrupted frame.
- A tight limit makes a loaded machine's state "not read".
- `tests/mutation_records.py` reads its checkout through `part._hidden()`, so it would inherit the wrapper and become Linux-only. Without setpriv it exits with 2.

**On the 1.5 s of the harness:** no limit has to fit inside it. Under the harness the SIGKILL ends the state anyway; the limit matters for the state before, the `--state` form, and SIGTERM to the script alone.

**Proposed addition:** "The limit is generous (say 60 s). Its expiry is caught as such and kills the command's own group. The wrapper is started from the thread that waits for the command. A missing wrapper refuses the start with its own reason. The records script either uses the wrapper and says it needs Linux, or reads without it."

**Extra trials:**
- In x3, `_hidden` stops at its first failure, so 3 git calls hang. The trial then takes about 3 × the limit, and it is the limit that ends the git, not the signal.
- Add SIGKILL to the script's group while a git hangs; this is the only case that tests the parent-death signal.
- Add a hung git in the state before (refused within the limit).
- Add the wrapper not found.

### P4: hidden files (CONFIRM)
Results in my throwaway clone:
- `tests/.gitignore` with `*`: the new rule names it and the stray file; the old rule names nothing. The `.pyc` that the root's rules ignore is not named.
- An untracked `newdir/.gitignore` with `*`: named.
- `.git/info/exclude` hiding an untracked `.gitignore`: the new rule also names the file that `.gitignore` hides.
- `build/conftest.py`: not named (the documented exception).
- A `.venv` inside the clone: not named.

An existing trap, the same under the old and the new rule: this machine's global excludes file hides `**/.claude/settings.local.json`. Such a file in the clone is named, and the part is refused. That is loud, not silent.

### P5: failures after the check started (CONFIRM WITH A CHANGE)
Two latent defects of ea6c291, reproduced with its real `_fail`:
- With a blocked output, `_fail` hangs in its `_say` and never exits with 3 (`toy_fail_drive.py`: HANG, main thread in write). With a non-blocking `_say` it exits with 3 (`toy_fail_drive2.py`).
- If something inside `_fail` raises in the sampling thread, that thread dies while it owns the record. Every later write is then dropped silently, and the script went on to exit 0 with an empty record tail (`toy_fail_raises.py`). In the real script the check would run on unrecorded. P5 adds a state after inside `_fail`, which is more code that can raise there.

**Proposed addition:** "The handler and `_fail` end the part once: whichever starts first does it, and the other does nothing (a non-blocking test). `_fail` reaches exit 3 whatever fails inside it, and never waits for the output. A failure in the reading thread is put into the queue and raised by the loop, so `_fail` runs in the main thread. Neither the handler nor `_fail` takes a sample or a `queue.Queue` lock."

**Extra cases:** an exception inside `_fail`; `_fail` with a blocked output; a thread that cannot start between Popen and the loop; a signal during `_fail`.

### P7: samples only at lines in the check's own form (NOT NEEDED)
- The check prints pytest's output only after a line BROKEN or a failed control (`mutation_check.py` lines 2528 and 2555).
- An extra "this run" line comes after the real line's own. The records script ignores it (`waiting` is None), and the next run starts in the same burst. No verdict or mark changes.
- Wording: "say in the docstring and plan line 221 that such lines get a sample and a 'this run' line, which the reader reads as none. Rejected: copying the check's forms into the part script."

### P6, P8, P9 to P14
- **P6:** set the early handler after the header. The docstring's "before the script holds RECORD" becomes "before its header is written".
- **P8:** this environment sets `GIT_EDITOR`, so every record will name it among the variables taken out. The records script only needs the key, and `_differs` does not compare it. In the records script, remove the variables before both `_git` and `part._hidden()`.
- **P9:** to pass the typed command line, `conditions` needs a channel to its inner `tempdir` run. For the refusal trial, try `F=/tmp` in a namespace with a private tmpfs over `/tmp`, and `F=/` by calling the refusal check alone, so that a failed refusal cannot write `/tox.ini`.
- **P10:** audit-2's in-memory patch gives the expected results. Add a P5 record (failure line before the control, then the state after): it should read as a failed control. A record that filled before its failure line reads as cut off, so its entries run by name; document that.
- **P11 to P14:** pure reading changes, covered by the reviewer's 310 cases and random combinations. P14(a) is safe because only the check prints lines indented by 12 spaces, as failing tests, and the listing stops at "...".

### Interactions
- **P1 with P5 and the handler:** the hangs above (queue lock, `_Samples._lock`, reading the stream) all come from the handler doing more than today's.
- **The output with P1 and P5:** `_fail` writes to the output too. Neither point as worded covers that; making `_say` non-blocking does.
- **P3 with P5:** the new state after inside `_fail` is bounded only if P3 is done, and only if `TimeoutExpired` is caught.
- **P3 with the handler under the harness:** nothing changes, except that the command running at the SIGKILL now dies with the script. Kills that land between the fork and setpriv's `prctl` (about 1 ms) still miss.
- **P3 and P8 with the records script:** both reach it through `part._command`, and P8 also through its own `_git`.
- **P2 with P12 and `_held`:** the command lines must stay exact.
- **P5 with P10:** the failure line is what tells a failed control from a cut-off.
- **P1 as worded with P14:** a held "this run" written by a timer can come before the tests; P14 makes the reader accept that.

### Not confirmed
- No real part ran, so the reviewer's m3-blockmark, m-blocked and x3 have not been run against any new code; none exists yet.
- The setpriv race at start-up was not reproduced.
- `select` was tried on pipes only, not on a terminal stopped with Ctrl-S.
- A `SimpleQueue` emptied inside a blocked `get` was not forced to the exact interleaving.
- `pip list` under load was not measured.
- For P10 to P14 I relied on the audits' patched runs and did not run the records script again.

All toys and their records are in `$SP/rea6/M2/`; each script's docstring says what it shows.
