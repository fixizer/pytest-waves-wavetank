# Audit of section 3: parts side by side in namespaces

The isolation works, and whatever ends `unshare` or the script ends the whole part. But the namespaces also switch off checks that assumed one part at a time. In two trials the reader (`tests/mutation_records.py`) ended with exit code 0 on records that show a fault. Problems 1 to 3 can let a wrong verdict count, 4 to 7 stop or mislead the procedure, and 8 to 10 are wording and measurement.

- **Line numbers** are those of `$SP/n6w`. "Plan N" is line N of its `docs/design/pytest-waves-architecture-plan.md`.
- **"Ran"** means a small trial of mine: the reader on changed copies of your n2-a.txt and n2-b.txt without their load marks, or a stand-in for the script as PID 1.
- I ran no suite and no part. All times come from the worker's notes.

## Problems, most serious first

**1. An edit in the shared clone or environment voids only the part that ends while it is there.**
- Evidence:
  - Every entry copies `src/` from the clone again (mutation_check.py:6371, 6454) and runs the clone's `tests/` (6300, 6540).
  - The reader voids only the run whose own state after differs (mutation_records.py:1366).
  - For a start refused because of an unclean tree it says only "clean it before the next part" (1448).
- Ran:
  - Parts a and b ran from 12:17:16 to 12:17:49, and a start was refused at 12:17:40 because `src/` was edited. The reader gave exit code 0, "4 killed".
  - With the edit in b's state after and a clean state a second later in a's, a's lines still count.
- Scenario: a STALE line is looked into in the clone while, by 3.3, "the parts that run go on". Part A ends and shows the edit, the tree is cleaned, and B ends clean. B's entries of that time ran on other code, which is what plan 219 wants to prevent.
- Smallest change (plan 219 and the reader): any state that shows another commit, an unclean tree, another Python or another pip list voids every part running at that moment. This includes the state of a refused start. 3.3 adds that nothing in clone or environment changes until the running parts have ended.
- Stricter, and my recommendation: the launcher gives each part its own copy, bind-mounted over the same paths (clone 17 MB, environment 32 MB), with `cd` after the mount. Ran for the clone only: same commit, clean tree, same `pip list` line, and an edit inside did not reach the original.

**2. Nobody notices two parts on the same processors, or a check or trial started outside.**
- Evidence:
  - The script lists processes from its own /proc (mutation_part.py:1384). Ran: 3 processes inside, 112 outside.
  - The state before names the cores, but the reader never compares them.
  - One more part adds about 7 to the load (three suites at once: 20.05 to 21.25), far below 64.
- This silently ends the user's decision in plan 211 that a part does not start beside a trial. It also ends the report that "something ran beside the part" (plan 225).
- Scenario: someone stops a part with `kill PID` of the command they started. That PID is `unshare`, which does not react (problem 4). The next part starts on the same four processors, and nothing shows it.
- Smallest change, in the launcher:
  - One `flock -n` file per processor, its descriptor kept open through `exec`. Ran: an overlapping set is refused, and the locks are free after the end and after SIGKILL.
  - A look from outside before each start and after each end: call `mutation_part._processes()` and drop the processes whose `/proc/PID/ns/pid` is not the launcher's own. If any is left, refuse. I only checked that the call works; no part was running.
  - Name plan 211 among the decisions that change.

**3. The guard against a kill by load is mostly gone.**
- 64 does not translate 16. The old machine had eight cores, so 16 was two per core. Here 32 numbers are 16 cores, so 64 is four per core. Plan 217 gives another reason for the limit anyway: "far from where a test would reach the limit of 20 seconds".
- A part makes about 7. So 64 leaves about 8 of other work unmarked beside eight parts, 22 beside six, and 57 beside the last one.
- Load and waits are machine-wide, so they say nothing about one part. Work of Windows shows in neither.
- The second look goes on beside the other parts (mutation_check.py:6398, 6534). The worker measured 1.8 to 1.9 times the time where two numbers share a core. So a changed copy whose run takes about 11 s alone can reach 20 s in both looks and count as killed, and the output does not show why (plan 217).
- 3.5 measures only unchanged code, which has room. The longest test took 7.75 s with three suites at once. Suites that took twice as long beside the worker's sweep still passed.
- 3.6 cannot be applied from the record. "This run" is one time for all two to four runs of an entry, and the control's time depends on how many parts ran then.
- Smallest changes:
  - 3.5 sets the limit, not 3.3: the highest load measured for the chosen number of parts, plus less than 7, so that one part too many gets marked.
  - The set of 3.4 includes the tests with short times of their own: test_parallel.py:237, 252, 405, 516, 565, 571, 662, 878, 894, 1017, 1171, 1208, 1218, 1388, 2077 and test_reruns.py:504.
  - After the check, compare each kill with the worker's sweep where it lists failing tests (as `r6/wsl/n6/try-58.txt` does). A kill none of whose listed tests fails there runs again with no part beside it.
  - For Windows: the launcher times a fixed computation on the part's processors at intervals. Line 20 of the prompt for this machine already asks the worker for a proposal.

**4. Stops: SIGHUP loses the end of the record, and a signal to the started PID does nothing.** Ran:

| Signal | To | Result |
|---|---|---|
| SIGTERM or SIGINT | `unshare` alone | nothing, the part runs to its end |
| SIGHUP | `unshare` alone or the group | killed before the handler writes: no "cut off" line, no state after |
| SIGTERM or SIGINT | the group (SIGTERM also to the script itself) | line and state after are written |
| SIGTERM | the group, before the handler is set | lost, the part goes on |
| SIGKILL | `unshare` alone | everything is gone |

- This contradicts mutation_part.py:143 and 156 and plan 213. Line 194 ("A kill of this script alone does not stop the part") and plan 238 become wrong too, since it now ends everything.
- Smallest change: `trap '' HUP` in the launcher before `exec`. Ran: SIGHUP to the group then writes both. The plan says how to stop one part: stop its task, or send SIGTERM to the child of `unshare`, never to the started PID.

**5. The new limit makes existing records unreadable.**
- Evidence: the reason text holds the number (mutation_part.py:385), the reader builds its pattern from it (mutation_records.py:208), and the form stays 4 (mutation_part.py:319).
- Ran: with the reasons of limit 64, n2-a.txt gives "cannot read: ..., line 35", exit code 2, and nothing else is read.
- Nine records of run62 and run63 hold such a mark, and the kills that stand for D3 come from those two runs (NOTES.md:222-237).
- Smallest change: the reader accepts any number in that reason. Otherwise raise the form to 5 and read old records with the old reader.

**6. Rules of the reader that assume one part at a time.**
- **A start between a kill and the `--state` form** is named with a report (1498). With several places this is normal. Ran: it is named, and will be in every later reading, so by 3.3 no new part ever starts. Drop the rule for parts in namespaces, or say that this report is answered once.
- **A finding counts as dealt with** when a run that *started* later has a state before without it, even if that state is older than the finding (1403-1407, 1442, 1462). Ran: `/pytest.ini` in a's state after is named with a alone. With b, started in the same second, nothing is named and the exit code is 0. Compare times instead. The next start still refuses while the file exists.
- **After a failure of the script** "the work stops until the cause is found" (plan 202, reader 1419), but 3.3 lets running parts go on. Say that their lines count only once the cause is known not to concern them.

**7. States written in fresh namespaces say "none" whatever happened.**
- After a kill, `--state` there proves nothing about leftovers, though plan 238 relies on it. The record does not say it ran in namespaces; only `df` hints at it (4.0G against 32G).
- Smallest change: look for leftovers from outside. `lsns -t pid` shows one namespace per part and none after its end (ran). Add a line to the state that it ran as PID 1 of its own namespace, ideally together with form 5.

**8. Places that 3.3 does not name.**
- Plan 202, 210, 213, 214, 216, 218, 219, 225, 230, 238, 242 and 247. Plan 210 and 216 allow work only "between two parts", a moment that hardly exists with several places.
- The docstrings of mutation_part.py (141-196, 277-280), mutation_records.py (19-21, 166-168) and part_trials.py (23-26).

**9. The measurement of 3.4.**
- 0-3 breaks line 13 of the prompt for this machine ("numbers that share no core with each other"). See answer 8.
- Eight parts leave no number for the harness or Windows. If the runs an hour are close, take the smaller number.
- Three one-minute rounds miss rare failures. In the first real parts, count the "not again" lines. More than with one part alone means too many parts.

**10. Small points.**
- Clone, environment and record must not lie below /tmp, which the tmpfs hides. Ran: Python's "can't open file" gives exit code 2, like a refusal.
- A failure of `unshare` exits 1, like a check with a survivor.
- After a cut-off the reader asks to remove a directory that went with the namespace (cut-term.txt).

## The eight questions

1. **What is read.**
   - The same inside as outside (ran, but for the clocks): load, pressure, memory, out-of-memory kills. The clocks are shared too, by the code. Processor numbers and niceness are the machine's.
   - Only its own: processes, and /tmp with its free space and control directories. `/` is still shared.
   - /proc/stat, uptime and boot id are not read.
   - A check started by hand outside is seen by no part. A part started outside the launcher still refuses (st-refused.txt).
   - Same record: refused by the lock, across namespaces too (ran). Same part number: only the reader, afterwards (1242). Same processors or clone: nobody.
2. **Shared writes.** Only `.git/index`, which `git status` refreshes.
   - It is harmless. With an index.lock present it exits 0 without error output, and eight at once gave no error (ran).
   - Runs write no bytecode or cache, HOME is the test's directory, and execnet uses pipes.
   - Use one clone, or copies at the same path. A clone at another path changes `pip list`, and then no line of it counts (ran).
3. **The state.**
   - Still proved: commit, tree, hidden files, Python, pip list, variables, own niceness and cores, files in `/`, out-of-memory kills.
   - True by construction: files in /tmp, `df`, directories. The process line proves only that the part ended its own runs, and nothing in a state alone.
4. **Cut-offs.**
   - See problem 4. Orphans come to the script as today, and it does not collect them today either, so zombies stay until it ends, which is harmless.
   - `timeout` signals the group, and so does the harness's stop by the plan's account, so the script gets it.
   - "Nothing is left over" holds except for SIGTERM or SIGINT to `unshare` alone, and for a signal before the handler is set.
5. **/tmp and memory.** A part used about 110 MB of /tmp and at most 2.4 GB of memory on the old machine, so 4 GB is ample for eight. A full tmpfs would look like a mass kill, but the next sample marks it, as today.
6. **The load.** See problem 3. It protects kills only, and with 6 to 8 parts it says nothing about one part.
7. **Time limits.**
   - mutation_check.py has no limit of a run, and nothing is derived from the control (`_run`, 6539). The only general limit is 20 s of wall clock per run that a test starts through `run` (conftest.py:42, 248, 275).
   - More parts can turn a survivor into "killed" if a test is too slow in both looks. The second look sheds the part's own workers but not the other parts, so this needs a slow run or work of Windows.
8. **Hyper-threading.**
   - `thread_siblings_list` gives 0-1, 2-3 and so on, so 0-3 is two cores. But the worker measured that Windows places the numbers and only the count of busy ones matters: up to 10 at full speed, and at 12 to 16 some slow down.
   - So from three parts on, cores are shared whatever the numbers. Measure one and four runs once on even numbers as well, to compare with the earlier runs on 16,18,20,22.

## Sound

- Exit codes pass through `unshare`, and output into a file below the hidden /tmp still works (both ran).
- The record lock goes with a kill, and the mounts stay private.
- The rule of the five tests goes by entry, and parts share no entries, so overlapping records do not disturb it.
- The reader writes nothing beside running parts, and giving it only the records of ended parts is right.

My scratch files are in `$SP/audit-sec3`, and nothing of mine still runs. One trial came close to your rule on file names: it copied your trial clone, with its pyproject.toml and tests/conftest.py, into a tmpfs that only its own namespace saw. That copy is gone, and your clone is unchanged.

