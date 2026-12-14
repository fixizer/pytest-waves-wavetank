Worker's report of 2884f2d "Take in the review of 696098a before the full check" (relayed by the user, 2026-12-14).
The first lines are the worker's progress notes; the report proper begins at "The round of".

Meanwhile, a quick check of the newest part script (subreaper, held line) in the dry clone on the slow cores.

Sections 2.6 and 2.8 now match the block, with 2.8's two cases ending at the 20-second interrupt; I'm writing those corrections while the raw-log audit keeps running.

Section 2 is all recorded in the documents; now running the full test suite (with pytest-xdist 3.9.0) on the working tree before the local commit.

While the suite runs, an independent completeness check of the whole change against the block (reading only).

592 passed, none skipped. Waiting for the completeness check and the section-2 audit.

Section 2's audit counts all match the logs, and I'm now correcting four wording points in it.

Nine gaps confirmed in section 3 of the completeness check; applying all of them.

Nine more gaps (records and attribution) confirmed; applying them.

The last check confirmed seven more wording gaps in sections 1–2, which I'm fixing now, and I'm also adding a kill of the script alone to trial (b) so that claim gets tested rather than just cited.

Documents complete and the three scripts pass. Final pre-commit checks: the list script on the tree and against 696098a.

Committing locally (not pushed until the trials have run on it).

Committed locally as 8dcacd4. Now the trials on it, one at a time. First the clones and the list-script trials.

The list-script trials are done and all agree. Now the part-script trials: (h), (g), (c), then the cut-offs (b2–b5).

All cut-off trials pass: state is written each time, no process is left behind, and the check removes its own directory even after the script alone is killed. Next I'm testing the harness's own time limit.

The harness cut off part of the work, but the state was saved and nothing from that part was lost; I'm checking the stalled step and the refusals next.

The stall trial gives the block's outcome: the gap, the "0 s" line and the run in progress are marked, the run after them is not. Now the refusals (f).

Refusals all as wanted. Now (e): the boundary check, then the real path in a mount namespace.

Each of the four conditions now has its run marked with its reason, though the tox.ini landed in the control's run and the 8-second pytest.ini was missed. Next I'll run the narrowed check in three parts on two commits of the narrowed copy.

Now the second commit of the narrowed copy (entry 27 added, which those test files do not kill) and its three parts.

Both narrowed checks are done: every mutant died on the first commit except entry 27, which survived the second. Next I'll run entry (a) by name in a full clone, about 12 minutes, while the light records-script trials run on the slow cores.

All 22 exit codes as expected. Checking the content of the key outputs, not only the codes.

Hand-changed copies all read as the rules say. Now the records script on the real trial records, including a cut-off without a state and a killed run, each before and after `--state`.

My appended `--state` copy picked up the running trial (a)'s check, so I'll redo that copy once (a) ends. I'm also fixing a labelling flaw where the part's directory loses its label, and I'll amend before pushing.

Trial (a) came out with the control at 370 s and the entry at 366 s, and 31 tests killed it with nothing marked. I'm amending the commit with the label fix to tests/mutation_records.py and then re-running the records-script trials.

The `--state` copy was made while the clone had the uncommitted script, so the records script flagged the tree as dirty; I'm redoing that copy on a clean tree.

All trials done. Final checks on the amended commit, then push.

Pushed 2884f2d. Watching CI (ten jobs, with the new step).

CI run 49290324963: all ten jobs passed, 592 tests each, and the new step printed "326 entries … exit code 0". Updating memory before the report.

The round of `blocks/696098a-followup.txt` is one commit, **2884f2d** on `stage-8-whole-group-selection`, made as fixizer without a trailer and pushed. CI run 49290324963 passed all ten jobs with 592 tests each, on the same versions as before (lowest 3.8.0 / pytest 9.0.0, latest 3.9.0 / pytest 9.2.0, development 3.9.1.dev1+g746b79934). The new step ran in the latest Python 3.15 Linux job and printed "326 entries … exit code 0". main stays at 903aef4, and the full check is not started.

Locally, before the commit: the three document scripts pass, `python -m pytest` gives 592 passed with none skipped, and `tests/mutation_list.py` gives exit 0 on the commit and against 696098a (same syntax trees). All trial records are on the disk in `/root/pytest-waves-check/trials/8dcacd4/records/`, not in the repository.

The trials ran on the first local commit, 8dcacd4. One trial then showed a labelling flaw in `tests/mutation_records.py`: the part's own directory lost its label when the `--state` form's state was also listed as a run. I fixed it and amended to 2884f2d before pushing; only that file differs. So the trials of 1.8 and 3.6 ran on 8dcacd4, whose two scripts are byte for byte those of 2884f2d. The 3.10 trials ran again with the amended script, read in the same narrowed clones.

## `tests/mutation_part.py`

- **1.1 Cut-off.** The handler sends SIGTERM itself, waits at most about a second, kills what is left, then writes the state. It runs only once, since `timeout` signals both the process and its group.
  - The script makes itself the subreaper of its orphans. A pre-commit trial showed why: a run of the tests forked just before the check died escaped the handler.
  - The "this run" line held back for the failing tests is written before the "cut off by signal" line.
- **1.2** The record is written unbuffered, through a reentrant lock.
- **1.3** The script refuses to start (exit 2) on any of the four conditions; `--start-anyway` overrides and marks the part as not counting.
- **1.4** `FORCE_COLOR`, `PY_COLORS` and `NO_COLOR` are taken out of the environment.
- **1.5** The stall rule marks a run whose first sample came within a second after a gap.
- **1.6** The command line is quoted, every sample is written, the gap is printed rounded up, and the `--state` form words its variables line differently. `--cores` is checked strictly, before the record exists, and up to core 4095. The signal handlers are removed once the check ends.
- **1.7** The docstring is rewritten.

An independent review of my scripts, before the commit, found an important flaw that is fixed in the commit. The handler would also have signalled processes outside the part, through the caller's own TMPDIR or another check's runs; the subreaper replaces that rule.

Each trial of 1.8:

| Trial | Result |
|---|---|
| (a) one entry by name, full suite | control 370 s, the entry 366 s, killed by 31 tests, nothing marked |
| (b) harness's 40-second limit; `timeout -k 1.5 -s TERM 30`; SIGTERM to the script alone | "cut off by signal 15", then the state after, with processes "none"; only the part's own directory left |
| (b) SIGKILL to the group | no state; `--state` then wrote it; nothing left |
| (b) SIGKILL to the script alone (added) | the check finished its run about 10 s later and removed its directory |
| (c) deadlock trial | exit 143 after 15 s, with "cut off" and the state |
| (d) 70-second stall | the gap line, the "0 s" line and the run in progress are marked; the next run is not |
| (e) boundary check | 15 of 15 at the exact boundary |
| (e) in a mount namespace | tox.ini, under 500 MB, 1023 MB and a kill each marked their run; the run after the kill was not marked again; an 8-second `pytest.ini` was not seen |
| (f) refusals | each reason refused with exit 2; `--start-anyway` started and said so; a part under `timeout` was not refused |
| (g) colour | with the command, `FORCE_COLOR` is taken out and the entry is killed; without it, `FORCE_COLOR=1` and `PY_COLORS=1` give BROKEN, `NO_COLOR=1` gives killed |
| (h) quoting and cores | `it's a name` reads back as one word; `--cores 9` and `--cores 4-` give exit 2 and no record |

In (e) the tox.ini fell into the control's run rather than the first entry's, because my wait started before the record existed. That marked control did not void its part.

## The two new scripts

- **`tests/mutation_list.py`** (3.6).
  - Without a commit: the number of entries, whether each applies once, whether the names are distinct, and which names are part of another.
  - With a commit: whether `src/` has the same files and the same trees without docstrings, which entries are new, gone, changed or renamed, and which files of `tests/` differ. It also says what it does not judge.
  - Trials:
    - On the commit: 326 entries, only 114 in 115, exit 0.
    - With one entry's text taken out and another's put in twice: both named, plus entries 8 and 26, whose texts overlapped; exit 1.
    - Against e2d9689: the same trees, 119 new, exit 0. The same answer in a clone after `pip install -e .` and a test run.
    - Against c5803b1: `classify.py` and `plugin.py` differ, exit 1.
    - Against a name that is no commit: exit 2.
- **`tests/mutation_records.py`** (3.10), used as `python -B tests/mutation_records.py --tests N RECORD …`. I wrote it from plan §6 without opening the wave tank's `check_records.py`. Trials:
  - The whole narrowed check, entries 3 4 5 18 19 in three parts: all killed, exit 0.
  - The second commit, with entry 27 added: 27 SURVIVED and is named to run again by name, exit 1.
  - All real trial records read as the rules say. That includes a cut-off without its state and a killed run, each before and after `--state`; the cut-off without a state is a hand copy, since no trial left one.
  - 22 hand-changed scenarios give the exit codes and verdicts the block lists, and are identical with the amended script.

## Places changed

- **Code and CI:** the docstring of `remove_node` (`src/` trees unchanged), the docstring of `tests/mutation_check.py`, and the step in `tests.yml` with a line in its header.
- **CLAUDE.md:** lines 19 and 25.
- **Plan:** §1 (layout, the list of scripts, the wave-tank decision), the history entry, §6 (lines 172, 174, 188, 192–199, 201, and the procedure rewritten with the new bullets of 3.3–3.12).
- **Architecture:**
  - line 3 (introduction);
  - lines 39, 74 and 98;
  - the note at line 254;
  - lines 417–424, corrected in place;
  - a new §7 record.
- **Open items:** lines 3 and 5, and items 9, 10, 11, 13, 21 and 27.
- **New:** `docs/design/part_trials.py`.
- README, CHANGELOG and pyproject.toml are unchanged.

## My runs of section 2

All on 696098a's code with both pytest-xdist versions, one run at a time. A separate audit checked every count against the raw logs.

- **Agree:** 2.1, 2.2, 2.4, 2.5, 2.6 and 2.8.
  - 2.6, with 3.9.0: `-n 4` was cut short in 8 of 8 runs unpinned and in 1 of 8 on the fast cores. With one module in the first wave, all six passed.
  - 2.8: the two cases fail at the 20-second interrupt, in 20.4–20.7 s against 1.6–1.9 s unchanged.
- **Not reproduced:**
  - 2.3: the audit's mix of endings. On the fast cores, unpinned and on the slow cores, 90 of 90 runs gave the internal error with 3.8.0, and 44 of 45 with 3.9.0. The other endings appeared only when gw0 was held back 0.1 s or 0.5 s at its start.
  - 2.7: the zero-base review's "no end in 4 of 6". The usage-error project gave 0 of 24 hangs with 3.8.0 on the fast cores and unpinned, and 2 of 12 on the slow cores.
  - Both are recorded as the reviewers' runs beside mine.

## Decisions I made myself

- The names:
  - the three scripts;
  - the records directory `docs/design/mutation-records/<check>/` (`stage-8/`);
  - record names `part-07-of-29.txt`, `part-07-of-29-again.txt`, `by-name-N.txt`, `xdist-3.8.0-N.txt`, `mutation-records-output.txt`;
  - the option `--start-anyway`.
- The trial helper is my own, kept in `docs/design/` rather than `tests/`.
- The subreaper and the about one second of grace before the kill.
- In the records script:
  - a line BROKEN followed by a line "killed" counts as lines that differ, so it is reported like SURVIVED then killed;
  - a `--part` that the check refuses holds no entries;
  - the same run given twice is exit 2.
- The plan names this machine's Python path (`/root/.local/bin/python3.15`) and the commands for the clone and the two environments.

## Differences from the block

- The trials ran on 8dcacd4, as described at the top.
- (b) gained the SIGKILL to the script alone, so that the docstring's statement is tried and not only cited.
- (e)'s first condition fell into the control's run.
- 2.3 and 2.7 did not reproduce, as above.

Next is the review of 2884f2d; the full check follows on your go.
