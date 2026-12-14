# Review P: tests/mutation_part.py and the procedure of the full check (696098a)

The script was run unchanged (my copy is byte-identical: `cmp`) against a narrowed copy of `tests/mutation_check.py` (two test files, a few entries, optional sleeps). Nothing real was run. Line numbers are those of `tests/mutation_part.py` and `docs/design/pytest-waves-architecture-plan.md` at 696098a.

- Records: `/root/pytest-waves-review-records/P/`
- Tools and outputs: `$SP/r696/P/tools/`, `$SP/r696/P/out/`

Findings 1 to 5 are worth fixing before the check starts. They change only `tests/mutation_part.py` and plan §6, so no verdict is affected.

## Findings

**1. error — the state after a cut-off is not written at this harness's time limit** (docstring L35-37; plan L207 "When the command is ended by a signal that it can catch, it writes the state after the part itself"; code L430-436)
- The harness limit sends SIGTERM to the process group and kills it about 1.5 s later, not 5 s. Probe `tools/sigwatch.py` as a background command with a 10 s limit (`out/sigwatch-bg2.log`): SIGTERM to parent and child at 1797125510.643, last sign of life 1797125512.062.
- The handler needs about 4.6 s: `_end_processes` sleeps 2 s after SIGTERM and 2 s after SIGKILL even when nothing is left, then the state takes about 0.6 s.
- A narrowed part under a real 40 s harness limit (`harness-limit.txt`) ends with `22:38:36Z cut off by signal 15` and no state. `/tmp/tmpwspu0x3o` was left; no process was left.
- Same with SIGTERM then SIGKILL to the group after 1.5 s (`stop-b15.txt`). With 5 s (`stop-b5.txt`) the state came 4.65 s after the signal, 0.35 s before the kill.
- Correction: poll for the processes to be gone instead of sleeping twice (the handler then takes under a second). Have the plan say: after any cut part, if no state follows "cut off by signal", run the `--state` form.

**2. error — a run that passes while the script alone stands still counts, with wrong times** (L293-310; docstring L12, L14-15; plan L209)
- `gap70.txt`: SIGSTOP to the script alone for 70 s; `out/gap70-flush.log` holds the times at which the check printed.

| Entry | Printed by the check | Stamped in the record | "this run" | Marked |
|---|---|---|---|---|
| first | 22:40:56.4 | 22:41:42 | 75 s, 2 samples at most 75 s apart | DOES NOT COUNT |
| second | 22:41:15.4 | 22:41:42 | 0 s, 3 samples at most 0 s apart | no |
| third | 22:41:54.5 | 22:41:54 | 12 s (the run took 39 s, 27 s of it unsampled) | no |

- The second entry's whole run had no sample, yet its line counts. The boundary of a run is when the main thread handles the line, and only the first line after the stall carries the gap.
- It needs the script alone to stall: SIGSTOP, or a blocked standard output (`print` happens under the lock). Under the harness stdout is a file, so this is unlikely there.
- Correction: also mark every run whose first sample is the one that ended a gap of more than 60 s (the lines that were waiting, and the run in progress then).

**3. error (defect, about one in a million per signal) — the handler can deadlock** (L203-211, L256-260)
- `cut_off` writes through the non-reentrant lock that the main thread holds while it writes a line.
- Reproduced deterministically with the real `_part` (`tools/deadlock.py`; the only injected fault is the moment of SIGTERM). Stacks in `out/deadlock-1.txt`: main thread `_part:305 → write:208 → cut_off:257 → write:207`; sampler `sample:273 → write:207`.
- Cost: no "cut off" line; the line being written did not reach the file; nothing is ended; sampling stops; the check ran on unrecorded. In the first attempt the SIGTERM of `timeout 120` did not end the script (still alive at 156 s; it took SIGKILL).
- Under the harness the SIGKILL that follows bounds the cost to that of a killed part.
- Correction: `threading.RLock()`, or let the handler only set a flag or raise.

**4. missing — `FORCE_COLOR` and `PY_COLORS` are not taken out, and then no entry can be "killed"** (L186-195; docstring L20-22 "what would change those runs")
- `color.txt`, with `FORCE_COLOR=1`: control `ok ... 28 tests passed`, then `BROKEN    blocked tests not skipped: pytest ended with exit code 1 and no test result`. The same entry is `killed ... tests failed: 16` in `ea.txt`.
- Cause: the check's regex `^(?:FAILED|ERROR) ` does not match pytest's coloured summary lines.
- It is loud, not a silent wrong verdict, but it would spoil a part.
- Also left in and read by pytest/xdist/execnet: `NO_COLOR`, `COLUMNS`, `BUILD_NUMBER`, `PY_IGNORE_IMPORTMISMATCH`, `EXECNET_DEBUG`. `COLUMNS=30` and `BUILD_NUMBER=7` changed nothing in the two files I tried.
- Correction: take out the colour variables as well, and say the list is not complete and that the control line is the guard.

**5. missing — the script starts the part whatever the state before shows** (L249-252, L243; plan L205-207)
- Only the commit and the git status reach the output. Leftover directories, processes of a check and files of the eight names are only in the record.
- `ea.txt`: tree "NOT EMPTY", and the part ran. `as-tmpdir/rec-state.txt`: a state lists another check's directory and processes; nothing branches on that.
- Consequences: a stray file at the start costs a whole part (every run marked); a check that survived a kill (finding 6) would run beside the next part.
- The plan says neither who reads the state before, nor what to do for each item.
- Correction: refuse to start unless commit, status, files, directories and processes are as required (with an explicit override), or make "`--state` first, read it, then start" a step of the procedure.

**6. imprecise — killing the script alone does not stop the part, and the directory statements are wrong both ways** (docstring L33-35; plan L206, L207)
- `stop-c.txt`: `kill -9` of the script alone. The check and its run lived 8.4 s longer, started new workers, then the check ended itself and removed its directory. The record just stops; a `--state` afterwards shows nothing.
- In the real check that is up to one run: about 6 min, or about 17 min for entry 177, at the raised priority.
- Conversely, a part ended by a caught signal leaves its directory too (`stop-a.txt`, `stop-e1.txt`, `stop-e2.txt`: "still there: 0, control, tmp"). The plan names only "a part that was killed".
- Correction: say "a stop that reaches the group"; say the directory is left after any cut except a kill of the script alone; say that no part starts while `--state` lists a process.

**7. missing — the end-of-check rule does not say which line counts when an entry has more than one** (plan L212)
- A record holds what is needed: the first line of the part, the control line with its number, names, "this run", states.
- My checker `tools/check_records.py` (138 lines) on three narrowed parts, part 1 run again into the same record, and one entry by name: "4 records, 5 runs of the script"; "entries held by more than one run of a part"; "3 lines that count for 'reports not counted'".
- Undecided: a part rerun (the script appends silently); an entry rerun by name although its first line counts (the L208 rule); records made with 3.8.0 (told apart only by the pip list); a verdict line with no "this run" (script killed within the second); runs by name, whose first line is absent or reads "part 1/2 ... of the 2 selected".
- Correction: state the rule (for example, the last line that counts, with 3.9.0), and keep a checker in the repository.

**8. missing — what the procedure leaves to guess** (plan L204-212)
- Where the environment and the records go. `.gitignore` ignores only `.venv/`; any other environment name, or records inside the clone, make every state "NOT EMPTY" with a long listing.
- Which commands make the environment. This machine has no `python` on PATH.
- How the 3.8.0 environment of the check is made and when its runs happen. The existing `env-xdist-3.8.0` has its editable install from `/root/workspace/pytest-waves/src`, not from a clone.
- That each part needs the 2 h limit given explicitly: a background command here defaults to 30 min, and a foreground one is moved to the background.
- A list of what to check between parts: exit code, 592, no STALE, "DOES NOT COUNT", the L208 rule, state after, same pip list. Exit code 0 does not mean every line counts.
- What a marked control line means.
- How to quote names: 15 names hold `'` and 10 hold `"`; a quote-free fragment works because selection is by substring.

**9. imprecise — the record's command line cannot be read back** (L251). It is `" ".join(command)`: `... mutation_check.py --no-waves ignored blocked tests not skipped` was two arguments (`args-b.txt`). Use `shlex.join`.

**10. imprecise — the samples that bound a run are not in the record** (L265, L307-308). The first sample and the one at each line are counted in "this run" but never written. In `ea.txt` the control has "2 samples" and no sample line; in `limits.txt` the control's mark rests on an unwritten sample. Write them as sample lines.

**11. imprecise — conditions shorter than 15 s pass, and only stray files are partly covered another way** (plan L209)
- `limits.txt`, last run: a `pytest.ini` in the temporary directory for 8 s between two samples gives "configuration files: none", unmarked.
- `load16.txt`, last run: 60 busy loops for 10 s give "load at most 12.18, waited for a processor 10.3 s", unmarked.
- The stall counter is recorded but has no limit. It and the load average are machine-wide: my loops on cores 0-3 gave "waited 55.4 s" and a load mark to a part on cores 4-7.
- The L208 rule covers a short-lived file only for entries with at most five failing tests among the five named. A file whose content changes other tests is not covered; an out-of-memory kill cannot be missed (it is a counter).
- Correction: say so in L209.

**12. imprecise — the docstring's wording** (L56-58, L32-33). "the limits below": none follow. "After each line of the check": after the control's and each entry's. "a file of one part, on a disk that outlasts the machine": the script appends to an existing record, and `/dev/shm` is accepted.

**13. imprecise — the worker's report and architecture L421 on the timed runs.** The figures hold (see Q6). But "Environments ... /root/pytest-waves-check" is not so for the 3.9.0 run, and the documents name neither the environment nor where the records are (they are outside the repository).

**14. nits**
- A gap of 60.4 s prints "at most 60 s apart; DOES NOT COUNT: two samples more than 60 s apart" (L357, `{gap:.0f}`).
- `--state` names the variables of the calling shell as "taken out".
- A failing `--cores 9` leaves an empty record (`cores9.txt`); `--cores 4-` is accepted as 4.
- The process list cuts commands at 160 characters and does not list a running `mutation_part.py` (L412).
- The handlers stay installed after the check has ended, so a late signal would signal a pid that is free again (L262, L315).
- The check's pipe is never closed.
- For BROKEN, "this run" lands between the line and pytest's output.
- `_configuration_files` does not resolve a symlinked temporary directory (no effect here).

## Answers by question

**Q1 — sentence by sentence.** True as written unless a finding is named.
- Arguments: `--part K/N`, names with spaces and `--no-waves ignored` pass on. `--part 1/2` with the name of entry 114 gives "part 1/2: entries 1 to 1 of the 2 selected"; 114 is the only name contained in another.
- Environment: with `CI`, `TMPDIR`, `TEMP`, `TMP`, `PYTEST_ADDOPTS=--co`, `PYTHONPATH`, `PYTHONHASHSEED`, `PYTHONWARNINGS=error` and others set, the check and all 112 processes below the script had none of them. The runs had only the check's own `PYTHONPATH`, `PYTHONDONTWRITEBYTECODE` and `TMPDIR`. The record has the ten names and no value.
- Priority and cores: all 112 processes and the script's 3 threads were at niceness -10 on cores 4-7; none changed. Niceness is effective against other sessions here because all share one cgroup: on one slow core, 7.27 s against 1.21 s of 8 s.
- Time stamps: 24 lines of the check appeared at most 0.027 s after the check's flush, each stamped with the second of the flush. "this run" comes at most 1.03 s after its line.
- STALE: two lines within a millisecond each get their own "this run: 0 s, 2 samples".
- Samples: 209 of 209 intervals are 15 s in the worker's 53-minute record, and 13 of 13 under load 22. After a stall there is one sample at once, then the schedule restarts.
- Exit code: 0 and 1 are passed on; -9 gives 247; 143 and 130 after a caught signal.
- Refusal below `/tmp`: direct path, relative path and through a symlink all exit 2 with no file made.
- `--state` works. Usage errors exit 2.
- Docstring exceptions: L12 and L14-15 (finding 2), L20-22 (4), L32-33 (12), L33-35 (6), L35-37 (1), L56-58 (12).
- Plan L191-L198 and L211 are rules, not testable here. L193 "at most four" is true (mutation_check.py:2542-2545).
- Plan L206 is true. L207 is true except its two sentences in findings 1 and 6. L208 and L209 are true (Q2). L212: finding 7.
- Plan L210 and the figures of L190 are true by `_bounds`: scheduler.py entries are in parts 10 and 13-17; 7 parts of 12 and 22 of 11; 355 runs; 77.8 min; part 16 is 82.6 min.
- The eight names are those of pytest 9.2.0's `findpaths.py`, which also uses `is_file()`.

**Q2 — limits.** Each is compared the right way round at the right boundary.

| Limit | Not marked | Marked | End to end |
|---|---|---|---|
| Load | 15.99 | 16.00 | `load16.txt`: 34 loops for 65 s, "load at most 22.08 ... DOES NOT COUNT"; next run at most 11.96, clean |
| Memory | 1024 MB | 1023 MB | `limits.txt`, via a copy of `/proc/meminfo` |
| Free space | 500 MB | 499 MB | `limits.txt`: 440 MB on a 700 MB tmpfs of my own |
| Out-of-memory kill | 1→1 | 0→1 | `limits.txt`, via a copy of `/proc/vmstat`; the following run is clean |
| Gap | 60.0 s | 60.4 s | `gap70.txt` |
| File of the eight names | — | any sample | `limits.txt`: `tox.ini` above the temporary directory marked the control and the next run |

- Each of the eight names is found in the temporary directory and above it, not below; a directory or dangling link of that name is not.
- Memory, the kill counter, space and files ran in a private mount namespace, with another directory as the temporary directory (`tools/limits.sh`, `tools/fakemain.py`). The machine's `oom_kill` is still 0.
- Unseen conditions: finding 11.

**Q3 — being stopped.**

| Case | Processes | Check's directory | Record |
|---|---|---|---|
| (a) SIGTERM to the script | all ended within 0.1 s | left | "cut off by signal 15"; state 4 s later; exit 143 |
| (b) group SIGTERM, SIGKILL after 5 s | all dead at once | left | state written with 0.35 s to spare |
| (b) same after 1.5 s, and the real harness limit | all dead at once | left | "cut off" line only, no state |
| (c) `kill -9` the script | check and run live to the end of the run (8.4 s here) | removed by the check | stops at its last line, no trace |
| (d) `kill -9` the check | run and workers die within 1 s (broken pipe) | left | "exit code: -9"; state lists the run and two workers; exit 247 |
| (e) SIGINT to script or group | as (a) | left | "cut off by signal 2"; exit 130 |

- In every case the lines written so far are complete, and `--state "after the part was cut off"` records the directory and "processes: none".
- The removal advice can be followed from the state, provided no other check runs on the machine: the state does not tie a directory to its processes.
- Deadlock: finding 3.

**Q4 — wrong verdicts.** I found no difference from a direct run beyond the cleaned environment, the priority and the cores.
- `tests/test_parallel.py`: 50 passed both ways, 73.8 s direct against 71.1 s under `nice -n -10 taskset -c 4-7`.
- `tests/test_channel.py`: 22 passed both ways, 10.4 s against 9.9 s.
- Largest per-test difference 0.3 s; longest test 5.9 s.
- No test uses `-n auto` (at most `-n 4`), none sends or waits for SIGINT or SIGTERM, and the time limit is SIGALRM.
- The runs get pipes for output and `cwd=REPO` either way.

**Q5.** Finding 7.

**Q6.** Finding 8, plus the worker's records, which hold what the report claims:
- `A-times-390.txt`: clone-A at 32206b2, status empty. Runs of 351 (control), 346, 350, 1006, 370, 368 and 367 s; 6 killed; load at most 3.90; none marked. Python is `/root/workspace/pytest-waves/.venv/bin/python` 3.15.2, the worker's test environment (36 packages, no pytest plugin besides xdist and waves), with pytest-waves 0.2.1 editable at `/root/workspace/pytest-waves`.
- `A-380.txt`: both entries killed by 137 tests, control 592. Python is `/root/pytest-waves-check/env-xdist-3.8.0/bin/python`, with the same editable location.
- `trial-entry119.txt`: the trial before commit A, in the working tree, status not empty. The control's "this run" is 6 minutes late (the defect that was fixed), and `tests.yml` changed during the run.
- In all three the code under test is the copy that the check puts first on `PYTHONPATH`.

## Could not check
- The real suite through the script, a part of 80 minutes, and the 2-hour limit itself (limits of 10, 15 and 40 s of the same mechanism were measured).
- What a container restart leaves.
- A real memory shortage and a real out-of-memory kill; a file of the eight names in the real `/tmp` or `/`, so the mark and the effect on the tests were not seen together.
- A blocked standard output (argued from the code only).
- Other harnesses' grace periods.

## Housekeeping
- No process of mine is running; no check directory is left in `/tmp`; nothing was committed.
- I raised the load to about 23 for about a minute (22:46-22:48 UTC, 2026-12-13) with loops at niceness 19 on cores 0-3.
- One slip at the start: `git status` and `git log` in `/root/pytest-waves-check/clone-A` and in `$SP/x39/repo` took the index lock. The `.git` directories got a new modification time; index and contents are unchanged.
