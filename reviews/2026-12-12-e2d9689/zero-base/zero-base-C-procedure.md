# Zero-base review: procedure for the full mutation check (branch at e2d9689)

## Conclusions

- **A part's output cannot vouch for itself.** It shows neither why a test failed, nor the commit, versions, time or load. Reliable verdicts need a record made around each part.
- **The near danger is the 2-hour stop, not the 20-second limit.** Under today's load from other sessions, one test file took 82 to 118 s; with priority on the fast cores it took 70 s. A part planned at 83 to 87 minutes would take up to about 140.
- **The whole list last ran at stage 6** (132 entries, 211 tests; architecture §7 lines 309 to 399 show every later round ran only new and changed entries by name). All 45 scheduler entries sit in parts 9 and 13 to 17; parts 14, 15 and 16 hold nothing else. Only entries 162 and 176 have a known duration under today's suite.
- **Recommended:**
  - Commit and review the pending changes first.
  - Run the check from its own clone and virtual environment.
  - Run each part with priority, a time-stamped log and a 15-second sampler.
  - Finish all parts before handling a survivor.
  - Complete a cut-off part by name.
  - Keep the versions the check started with.
- **One recommendation changes an approved sentence** ("A full check passes only when every part of one split has passed on the same commit"). That is the user's decision.

Nothing was committed, `$SP/x39/repo` is untouched, and no process of mine is running. My files are in `$SP/x39/zb/C/` (`sampler.sh`, `narrow.py`, `keep1/0.out`, `kill.log`, `s1.log`, `s2.log`, `sig/signals.log`).

## Evidence base

**The script (`tests/mutation_check.py`)**
- It copies `REPO/src` again for every entry (2513, 2569) and runs `REPO/tests` with `cwd=REPO` (2602); the list stays as loaded at start.
- "killed" means exit code 1 and at least one `FAILED`/`ERROR` line (2523). The regex keeps the node id only (2604), and at most four are printed (2530).
- Lines are flushed once per entry (2536), after its run has ended.
- All entries of a part share one temporary directory for their runs (2579).
- The environment is inherited whole (2582).
- The control passes with skipped tests; only the number tells (2510, 2608).

**Narrowed copy of the script** (`narrow.py`: same `main`, the test run narrowed to one test plus `tests/test_failure.py`), output through a time-stamping loop:
```
07:28:57 ok        control (no change): 25 tests passed
07:29:21 killed    blocked tests not skipped: tests failed: 16
07:29:21             tests/test_failure.py::test_failed_wave_blocks_the_later_waves[sequential]
```
- pytest's own output for that entry (`keep1/0.out`) has 16 lines of the form `FAILED tests/test_failure.py::...[sequential]` with nothing after the node id. With `--tb=no` at 80 columns pytest prints no message, so there is nothing to keep.
- Its `[parallel]` cases failed too, so the workers import the changed copy under pytest-xdist 3.9.0.

**What a 20-second-limit failure looks like** (two tests against a copy with entry 176, `--tb=short COLUMNS=250 --durations=5`):
- Summary line: `FAILED tests/test_parallel.py::test_surplus_workers_finish_first - AssertionError: assert <ExitCode.INTERNAL_ERROR: 3> == <ExitCode.OK: 0>`.
- Inner run: `INTERNALERROR> conftest.Hung: the run did not end within 20 seconds`.
- Durations: 20.45 s and 20.41 s.

**The stop of a background command** (20-second limit as stand-in for 2 hours; `sig/signals.log`):
- Parent and child both `got SIGTERM` at the limit; both ignored it and were gone seconds later.
- The notification says not to restart a command that already had the longest limit.

**Kill experiments** (`kill.log`):
- Pytest child killed alone: `BROKEN    blocked tests not skipped: pytest ended with exit code -15 and no test result`, and the script went on.
- Script killed alone (`kill -9`): the pytest child and its two workers were gone within 3 s.
- Left behind each time: `tmpXXXXXXXX/{control,1,tmp}` with `tmp/pytest-of-root` and `tmp/pytest-waves-*` (1.8 to 3.0 MB for these small runs). A normal end removes the directory.

**Timing of `tests/test_parallel.py`** (46 tests, all passed each time):

| How it ran | 1-minute load | Wall time | Slowest single inner run |
|---|---|---|---|
| plain | 3.4 to 4.4 | 82.0 s | 4.2 s |
| plain | 9.9 to 8.7 | 102.7 s | 4.4 s |
| plain | 13.9 to 10.9 | 118.5 s | 5.2 s |
| `nice -n -10 taskset -c 4-7` | 8.4 to 7.4 | 70.3 s | 4.0 s |

- A run uses 1.0 to 1.6 CPUs on average (user plus system time over wall time).
- With the machine otherwise quiet, the load went from 2.2 to 2.7 during a 60-second run of 123 tests.

**Stray-file probe** (`pytest.ini` with `addopts = --collect-only` above the temporary directory, inside my own directory):
- Of 476 cases, 472 passed, 4 were skipped by the guard and none failed.
- Not run: the 112 parallel cases of `test_whole.py`, which build the same projects as their sequential twins.

**The machine**
- 4 Cortex-A55 cores (capacity 414) and 4 Cortex-A76 (1024); 16 GB of memory.
- `/tmp` is a 7.8 GB tmpfs, 48% used and counted as memory; `/dev/shm` is a second, empty tmpfs.
- Negative `nice` and `taskset` are permitted; `oom_kill` is 0; `CI` is unset.
- The environment holds tokens (`CLAUDE_CODE_MESSAGING_TOKEN`).
- Two `ugrep ... ^(ok|killed|SU` processes with parent 1 have been running for over four days: watchers of an earlier check.

**The list at e2d9689**: 325 entries, names distinct, every text stands exactly once, 28 parts of 11 or 12. Parts 14 and 16 are as the plan says. Name 114 ("distribution left on for the plan") is contained in name 115.

## 1. False verdicts

| Way | What I found | Shows afterwards? | Safeguard |
|---|---|---|---|
| Time limits under load or a stall | The 20-second limit is a wall-clock timer (`conftest.py:269`). `test_parallel.py` also has two 10-second deadlines (396, 1675) and sleeps of 0.5 to 2 s that order events. No test failed at loads 4 to 14; the limit is about four times away. A stopped process would trip it. | No. Same line as any kill; only the entry's duration differs (20.4 s per test at the limit). | Priority on the fast cores; sampler; time stamps |
| Stray configuration file | Only the four guarded cases read it (probe above). With `CI` set they fail instead of skipping (`test_node_ids.py:109`). An unreadable file fails one more test (plan line 191; not re-tried). | Only if it is there at the control or at the before/after look. | Sampler checks every 15 s; record `CI` unset |
| Full temporary file system | A test that cannot write fails with exit code 1, so "killed". A part needs about 60 MB (12 MB for three sessions of about 120 tests). | No. | Free space in every sample |
| Leftovers of a killed part | The directory is always left; processes were gone within seconds. Verdicts are not touched: each run of the script has its own directory. | Yes: the directory and a process list. | Look and remove before each part |
| Edit or checkout during a part | Later entries run the new `src/` and `tests/` against the old list. | No. | A clone for the check; commit and `git status` before and after |
| Environment changed | Another user of the venv installs something (the review needs the development version of pytest-xdist). Variables can differ between parts. | No. | Own venv; `pip freeze` and variables before and after |
| Process killed from outside | pytest killed gives BROKEN (seen). A worker killed (out of memory, another session's `pkill -f pytest`) would fail a test and count as "killed" (reasoned, not run). | BROKEN yes; a worker no. | `oom_kill` in the record; other sessions end processes by id |
| A test that fails by chance | Not seen in any of my runs. | Partly: an entry killed by one test names it. | At the end, list entries killed by a single test and look for one that recurs under unrelated rules |
| Interrupt signal | Three runs with `no_reraise_ctrlc=True` (`test_whole.py:1831-1862`) would swallow a Ctrl-C and may fail; elsewhere it ends pytest with exit code 2, BROKEN. | No. | The stop uses SIGTERM; never send SIGINT to the check |
| Wrong set of entries | `--part` typed twice or with another N. Words match as substrings, and a word that matches nothing is not reported when another matches (2487). | Yes: first line and names. | Compare the names with the list at the end |
| Skips | Under an entry a skip can only produce SURVIVED; at the control only the number tells. | Yes. | Compare with the collected number |

I looked for contamination between the entries of a part through their shared temporary directory and found none: the channel tests check only their own directory (`test_channel.py:110-118, 325, 380`).

Load can also give a false SURVIVED: tests that give a wrong scheduler its chance with a sleep may miss it. That is visible and costs a rerun.

**Options considered**
- Make the script print failure messages or durations. Rejected: it changes the script just before its one long run, and a time-limit failure reads as an assertion on the exit code anyway.
- Raise the 20-second limit. Rejected: it changes a recorded decision and triples the time of entries that hang.
- Run each entry twice. Rejected: 38 more hours against interference that a sampler shows for nothing.
- Recommended: prevent with priority, detect with a sampler, and rerun only entries whose run overlaps something abnormal.

**Sampler**: `sampler.sh` writes one line every N seconds with the load, the kernel's stall counters (`/proc/pressure`), available memory, free space and any stray file. It ran twice. During 176 s at load 7 to 11 the CPU stall counter grew by 54.6 s; during a quiet 91 s it grew by 1.6 s.

**Proposed rule text**
> The full check runs from a clone of the repository made for it at the commit to check, with a virtual environment of its own, and nothing else uses the clone, the environment or the check's temporary directory until the last part has ended. The script reads `src/` and `tests/` of its repository again for every entry, so an edit or a checkout during a part would change what the later entries run, and no line of the output would show it.
>
> On a machine that other sessions share, a part runs at a higher priority than their commands and on the fast cores (here `nice -n -10 taskset -c 4-7`). A line does not count, and its entry runs again by name, when during its run a sample shows a file that pytest would read as configuration above the temporary directory, less than 500 MB free there, less than 1 GB of memory available, an out-of-memory kill, a 1-minute load average of 16 or more, or two samples more than a minute apart.

The threshold of 16 assumes the priority; without it I would use 12. Both are far below where I would expect a time-limit failure, and that margin is an extrapolation.

## 2. The record

For each part, in a file of its own that is never overwritten:

- **Before and after**:
  - commit, and `git status --porcelain --untracked-files=all` empty;
  - `sys.executable` and the Python version;
  - `pip freeze --all`;
  - the values of `CI`, `PYTEST_*`, `PYTHON*`, `TMPDIR`, `COLUMNS`, `LANG` — never the whole environment, which holds tokens;
  - the temporary directory and the stray-file look at every directory above it;
  - `oom_kill`;
  - leftover check directories and processes.
- **The script's lines**, each with its UTC time, and the exit code.
- **Every 15 seconds**: the sampler line.
- **At the end of the check**:
  - the 28 first lines tile entries 1 to 325;
  - every control line gives the collected number;
  - the names of the counting lines equal the list's names, each once;
  - a table in architecture §7 with start, end, entries, counts and anything abnormal for each part.

Keep the logs on disk, not under `/tmp`: the scratchpad is on tmpfs and a reboot would erase the evidence.

**Proposed rule text**
> Each part runs through one command that records, before and after it, the commit and that the tree has no change, the Python, the packages, the environment variables that pytest and the tests read, and the files above the temporary directory; the lines of the script with the time of each; and every 15 seconds the load, the memory, the free space and those files again. The lines of a part count when its first line names a part of the split of this commit, its control line reports the number of tests that `python -m pytest --collect-only -q` gives, and what was recorded before the part is the same after it and the same as in the first part.

## 3. A line other than "killed"

**What can turn another entry's "killed" into "survived"**

| Change | Can it? | What runs again |
|---|---|---|
| Test added | No: the tests that failed are still there, unchanged. | The handled entry, by name |
| Entry removed or added | No: positions shift, but a verdict does not depend on position. | Added or changed entries, by name |
| Existing test changed | Yes, for entries under which only changed tests failed. The line gives the number and up to four names, which decides it. | Those entries, by name |
| `tests/conftest.py` or a shared helper changed | Yes, for every test that uses it. | Every entry |
| `src/` changed beyond comments and docstrings | Yes, in principle for any entry; most plausibly for entries of the same function. | The entries of the changed code; whether all parts run again is the user's decision |
| Documents | No, except the README example that a test runs. | Nothing |

One caveat on added tests: all tests share one process, so a new test that leaves state behind could change a later one. A control run would not show that.

**Options**
- Stop at once and start again from part 1 on the fixed commit. This is the only reading that keeps the approved sentence literally. Each survivor costs the hours already spent, including for changes that cannot alter any verdict.
- Stop, fix, and continue the remaining parts on the new commit. Rejected: it mixes commits within one split.
- Finish all parts, then handle everything in one commit. Recommended; it follows the stage 6 precedent, where seven entries ran by name after the review and the 132 did not run again (architecture line 310).

Before any commit, run the entry again alone: a survivor can come from a skip or a disturbed run, and BROKEN from a killed pytest. STALE needs no run; check all 325 texts before part 1 (takes a second, 0 stale today).

**Proposed rule text** (the second paragraph replaces the approved sentence in plan line 187 and in the script's docstring, lines 21-22)
> A line SURVIVED, STALE or BROKEN does not end the check. The entry runs again by name, alone, before anything is changed for it. An entry that survives again is reported at once, and the remaining parts run on the same commit; one commit then handles every such entry.
>
> A verdict belongs to an entry, not to a part. The verdict "killed" that an entry got on one commit holds on a later one when `src/` has the same syntax trees, comments and docstrings apart, and the entry's text still stands exactly once; the entry is as it was; and no test that failed under it was changed or removed, nor what those tests use from `tests/conftest.py` or their module. The full check has passed for a commit when every entry of its list has a verdict "killed" that holds on it.

## 4. A part that is cut off

- The lines a cut part printed are complete: one flush per entry, after its run. In my cut run the log ended after the last finished entry.
- The stop signals every process of the command, so nothing is left running; the directory is left.
- Running the same part again is the simplest rule, but a part that is too long would be cut again at the same entry, and the harness says not to restart such a command.

**Proposed rule text**
> A part that is cut off has not passed, but the lines it printed stand. Remove the directory it left in the temporary directory (the one that holds `control/`), see that none of its processes is left, and run the entries of the part that have no line by name, with their full names, after a control run of their own and with a record of their own; in two runs if the part was cut at the time limit. The part has passed when each of its entries has a line that counts.

Check the names in the output: a full name can select a second entry (114 selects 115 as well).

## 5. The pending changes

- **Commit first (recommended).** Cost: the wait for the commit and its review before the check starts. This matches the decision's wording, "after the review of the stage".
- **Check e2d9689 now, commit afterwards.** It gains those hours, at these costs:
  - the checked commit is not the one that reaches main;
  - two existing tests change, so every entry under which only they failed must run again by name, known only after the check;
  - the records would carry 588 for the check and another number for the branch;
  - it needs the rule of question 3 accepted first;
  - the review of the pending commit would load the machine during the check.

**Proposed rule text**
> The full check starts on the commit that holds every change known when it starts, after the review of that commit.

## 6. A new release during the check

- Restarting costs up to 38 hours for a question the tests themselves answer.
- CI's latest job is unpinned and runs the suite with the new release on the next push.
- Line 186 has the precedent: only entries whose effect depends on the version ran against another version.

**Proposed rule text**
> The check ends with the versions it began with: its environment is not updated while it runs, and each part's record shows them. A release of pytest or pytest-xdist during the check does not end it or start it again. After the last part, the test environment moves to the release as above, and entries run again under it, by name, only where the release changes what a kill rests on.

## 7. What else the plan needs

- **Margin.** "At most about 90 minutes" leaves 33 minutes at best. Today's sharing would use it up: the plain runs took 1.17 to 1.69 times the prioritized one. Unknown scheduler entries can use it up as well; at stage 6 one part took 109 minutes against 97 and 98. I would keep 28 parts, add the priority and the completion rule, and run parts 13 to 17 first. The alternative is 56 parts of 5 or 6 entries: 28 more control runs (about 180 minutes) and a document change.
- **Time limit parameter.** A background command stops after 30 minutes unless started with the 2-hour limit. Do not detach a part with `setsid` or `nohup`: it leaves the group the stop signals (my first kill attempt missed its target that way).
- **Other sessions**, while a part runs:
  - single tests or files only, not the suite or the mutation check;
  - nothing installed into the check's environment;
  - no file with a configuration name in `/` or the temporary directory;
  - processes ended by id only.
- **Elapsed time.** 38 hours assumes each part starts the moment the last ends. An agent that hits a usage limit leaves gaps, so no rule should depend on contiguous parts.
- **Optional.** `TMPDIR` on `/dev/shm` would take `/tmp` out of the directories above the check and its space out of other sessions' reach. Untried.
- **Places to change together**: plan lines 187, 188 and 191; the script's docstring; architecture §7 lines 394, 400 and 401; `CLAUDE.md`, "When implementing".

## What I could not check

- I never ran the whole suite or a real part, so per-entry durations, the real load of a part and the total time are untested. A log in the scratchpad shows one plain run, `588 passed in 357.82s`.
- No time-limit failure occurred in unchanged code under load; the load at which one would occur is an extrapolation.
- A killed worker, a session restart, and whether `/tmp` survives a restart: reasoned only.
- The unreadable stray file and the other file names of plan line 192 were not re-tried.
- The priority's effect rests on one run of one file.
- The wrapper was not run as a whole; its pieces were (sampler twice, time stamps once, stop once, kills twice).
- Which old entries hang under today's suite.
- The pending changes themselves, which I have not seen.
- The SoC ran at 76 to 82 °C with passive trip points at 75 and 85 °C; I did not follow up on throttling.
