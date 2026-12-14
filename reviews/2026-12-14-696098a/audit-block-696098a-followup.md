Audit of the block `$SP/prompts/696098a-followup.txt` (SP = $SP).

Two statements of the block are false, one requested fix (1.1) fails as written, and section 1 is underspecified in five places. My reruns also show that the "second layout" has three endings with 3.8.0. Everything else checkable in the block is right.

All scratch files are under `$SP/r696/audit/`; every rerun is in `logs/summary.txt` there. Nothing else was changed and no process is left. Reruns used `PYTHONPATH=$SP/x39/repo/src`, Python 3.15.2, pytest 9.2.0, `timeout 40` each.

## A. False statements

**A1 [error] 3.3, "15 names have `'` and 10 have `"`".**
- Counted from the list at 696098a: 12 names contain `'` (entries 15, 47, 71, 105, 174, 223, 264, 265, 268, 277, 304, 305) and 5 contain `"` (248, 253, 265, 266, 268).
- 15 and 10 are the numbers of characters; 15 is also the number of names with either. The slip is P's (finding 8).
- All 326 names have spaces and 54 have parentheses or other shell characters, so the point is quoting in general.
- A part of a name selects every entry that contains it (`tests/mutation_check.py:2499`), and a by-name run shows that only at the second verdict line. `--part 1/1` before the words prints "entries 1 to n of the n selected" at once (`:2508`).
- Correction: the right counts, and "a part that stands in no other name".

**A2 [error] 2.7, "a run of entries 117 and 119 with 3.8.0 is at least 40 s longer".**
- `$SP/r696/baseline.log`, 3.8.0, whole suite: control 364 s, entry 117 370 s, entry 119 372 s.
- T's two files: 122.6 s against 87.8 s.
- My rerun of each case alone with entry 117's change and 3.8.0: "conftest.Hung: the run did not end within 20 seconds", 20.4 s each, against 1.7 s unchanged (`audit/logs/alone-*`).
- The mechanism and "no sign of load" hold; the 40 s is T's (finding 5) and no run shows it.
- Correction: "each of the two cases waits for the 20-second limit; the whole run was 6 and 8 s longer than its control". Also say where this goes (architecture 419 only, or the procedure too).

## B. Imprecise

**B1 2.2, "(your second layout ...)" ends with the internal error.** Not always.

| `$SP/r696/h/second`, `-n 2` | Internal error, exit 3 | No end in 40 s | "4 passed", exit 0 |
|---|---|---|---|
| 3.9.0 (10 runs) | 10 | 0 | 0 |
| 3.8.0 (28 runs) | 23 | 3 | 2 |

- Runs were in batches of two or six small runs at once, load below 1.
- No end (`logs/secondU-380-d5`, `-e2`): "scheduling tests via WaveScheduling", then nothing. This fits gw1 being ready first: `_send` goes through `self.nodes` in the order the workers became ready (`scheduler.py:345-346`), so gw1 takes the first wave's group and gw0 parks.
- Passed (`secondU-380-b1`, `-e6`): gw0 ran all four tests; gw1's end came before the tests were handed out. So 2.4's ending needs no held-back worker.
- The order of events decides, not the layout. Open items 644 ("so that the worker that ends holds only the parked group", "3 of 3") says otherwise, and 4.1 would record the endings by layout.
- The sentence "Where the tests left are of the last wave that any worker waits for, nobody waits" contradicts itself. Say: where no other worker is parked on a later wave, each finishes, is shut down, and the run ends with the internal error.

**B2 2.5, "`-n 2` and `-n 3` gave all six passed in every run".** True for instant tests only.
- With one first-wave module at 0.5 s a test (T's `p5c_slow`), `-n 3` gave "4 passed, 3 errors" in 3 of 3 of my runs and 4 of 4 of T's.
- T's pinned runs are left out: on cores 4-7, `-n 4` gave "6 passed, 4 errors" in 7 of 8.
- My `-n 4` runs on `h/sf`: cut short in 4 of 6.
- Without these the worker may record `-n 3` as safe.

**B3 Section 1 preamble, "71.1 s and 9.9 s through it".** P ran the two files under `nice -n -10 taskset -c 4-7` (`$SP/r696/P/tools/q4.sh`), not through the script.

**B4 2.3, "The first sentence of the docstring".** It is the second sentence of the body, `scheduler.py:196-197`.

**B5 3.2, "architecture §7, line 421".** The 3.8.0 runs by name are in line 420; 421 has the timed 3.9.0 run and 419 the six-file runs.

**B6 2.6, "Architecture line 74 and open item 27 ... say both".** Open item 27 (line 645) already says both; only architecture 74 has the bare sentence.

**B7 3.5, "nor 60 busy loops for 10 s" was "not seen".** The samples saw it ("load at most 12.18, waited for a processor 10.3 s"); it stayed unmarked because the limit is on the 1-minute average and the stall counter has no limit (P 11).

**B8 3.4, "the last line got with the versions of the check whose run is not marked".** Read literally this also counts:
- a part's line that decision 2.7 sends back (plan 208: killed by at most five tests, all among the five named);
- a line of a part whose control did not report every test (plan 197);
- a line that no longer holds on the commit (plan 193);
- a line of a part started past the refusal of 1.3;
- a verdict line with no "this run" line (P 7).

**B9 1.3, "3.3 says who compares it" and "The commit cannot be checked by the script".** 3.3 names nobody. "Cannot" is a choice: the expected commit can be passed, and P 5 had the commit among the things to refuse on.

**B10 Section 0.**
- "the new test is the only thing that notices it" is shown for two files with 3.9.0; with 3.8.0 all 72 pass.
- "no figure of the round is wrong" sits beside 2.5, where line 138's figure holds for only one of the two layouts its description fits.

## C. Underspecified; two engineers would build different things

**C1 1.1, the wait in the handler.**
- "(they have the signal already)" holds only for a group stop. When the script alone gets SIGTERM or SIGINT (P's cases a and e) the handler must still send it.
- The check is the script's child and stays a zombie until reaped. `audit/zombie.py`: `os.kill(pid, 0)` still succeeds and /proc shows state Z after 1.5 s; it is gone only after `poll()`. A plain wait for "gone" lasts its whole bound, and the state again misses the 1.5 s.
- No bound is given, and nothing on SIGKILL for what ignores SIGTERM.
- "well under a second": the state alone takes about 0.6 s (P says "under a second").

**C2 1.2, two alternatives that are not equivalent.**
- Flag only: the main loop waits in `lines.get()` with no timeout (`mutation_part.py:295`). `audit/flag.py`: the handler ran at 0.5 s and `get()` returned at the next line, 3.0 s. A signal to the script alone would act only at the check's next line, up to one run later.
- Reentrant lock: the line the main thread was about to write is still lost, which costs only a rerun by name.
- Pick one and state the required behaviour.

**C3 1.3, the refusal.** Not said:
- the option's name and whether it covers every reason;
- the exit code (0 and 1 are the check's, 2 the usage errors);
- whether a refused start writes into RECORD. If it does and 1.7/3.4 end in "refuse a record that exists", the retry is refused for its record; `--state` must always append;
- that a part started with the option does not count;
- that the leftover directory after a cut-off now blocks the next start, so plan 207's "remove it only when ..." becomes a required step of 3.3.

**C4 1.6 with 1.3, the process list.**
- `_processes` leaves out only its own pid (line 400) and matches any argument ending in the script's name (line 409).
- Once `mutation_part.py` is listed, a `timeout`, `nice`, `taskset` or `sudo` in front of the command is listed too, and the script refuses itself. This harness's `bash -c` wrapper does not match.
- Say "except its own ancestors".
- The two by-name runs for the two versions do not collide when run one after the other: a normal end leaves no directory and no process.

**C5 1.5, which runs are marked.**
- P's criterion depends on which thread samples first after the stall. On a copy of the script, with the sampler first, the waiting line's samples are `[b1, b2]`, "0 s, 2 samples", and its first sample did not end the gap.
- "the run in progress then" can be read as the run the gap already marks.
- Proposal: mark a run when its first sample was taken less than a second after the first sample that followed a gap of more than 60 s.
- Name the reproduction: script alone stopped 70 s across two lines; three runs marked, the fourth not.

**C6 1.7 and 3.4, "say what a second run into the same record means, or refuse it".** Decide it; see C3.

**C7 3.6, "date those parts 2026-12-14".** Which sentences is unclear: line 197 is not in 4.2's list, and 206 and 209 are review-written as well. Architecture 417, plan 75 and open items 3 carry the same attribution.

**C8 Header, "three docstrings".** Name them: `mutation_part.py`, `mutation_check.py`, and `remove_node` in `scheduler.py`.

## D. Missing

**D1 How records are changed.** The previous block (section 6) said rules in place, dated records get dated notes, and only the round's own records are corrected in place. This block says nothing. It touches dated notes (open items 138, 151, 640-645; architecture 254, 419-421), rule text (architecture 39, 74, 98) and the plan's procedure.

**D2 1.8 does not show the changed script works.** It has no trial for:
- 1.2 (signal while the lock is held);
- 1.5 (the gap);
- a signal to the script alone, which is the path 1.1 changes;
- the limits at their boundaries after `_run` changes;
- the override, each refusal reason, a start under `timeout`, a start beside a running part;
- quoting read back, `--cores 9` and `4-`, a second run into a record.

The "narrowed check" and the review's tools have no path (`$SP/r696/P/tools`). The stray-file refusal cannot be tried without putting such a file into `/tmp` or `/`, since the script takes `TMPDIR` out first (lines 125-126); that would change every session's pytest runs. P used a private mount namespace. A narrowed tree is not clean, so that trial needs the override.

**D3 Order of work.** The by-name run "on the commit of this block" needs the commit and a clean tree first: commit locally, trials, then push. A commit cannot record its own run.

**D4 The record of this round.** Architecture §7 has a record of every review (397, 405), the plan's history an entry per round (75), and the introductions list each round. None is asked for the review of 696098a and the decisions of 2026-12-14.

**D5 Places that state the same and are not named.**
- Plan 206: the list of variables, the option.
- Plan 209 and the docstring: 1.5 adds a condition of "does not count".
- Plan 205: "Nothing else uses the clone" against the second environment.
- Architecture 254: same conclusion as open items 151.
- Architecture 417.
- Open items 644.

**D6 3.2 does not say when the 3.8.0 runs happen** (P 8 asked). With 1.3 they cannot overlap a part.

**D7 3.3 leaves three questions unanswered.** What a marked control line means; what is done when `pip list` differs from CI's latest job; who looks. Whatever the worker writes would be dated as the user's by 3.6 and 4.2. Give the answers, or have the worker list them as decisions in the report.

**D8 4.1, "Record each with the day it was found".** No day is given for 2.3 and 2.4. T's logs are of 2026-12-14 07:41-07:46 KST, which is 2026-12-13 UTC.

**D9 Smaller.**
- Entries 39, 57 and 58 are all in `plugin.py` (529-551, 178-186). No entry's text overlaps a docstring of `scheduler.py`, so the docstring change cannot make an entry STALE.
- README, CHANGELOG and `pyproject.toml` need nothing; the block should say so.
- A plain `python tests/mutation_check.py` keeps the colour defect (`:2612-2616`), and CLAUDE.md uses that form.
- No script or document in the repository has the commands for "syntax trees equal" and "every entry applies once", which section 5 and plan 193/197 rest on.
- The clone and environments should also not be below `/tmp` (tmpfs, 3.9 GB free); the script refuses only the record.

## E. Presented as settled, and settled nowhere

- **3.2, "Entries 117 and 119 run in it once more, by name, on the commit of the check".** Decision 2.9's runs were made on 32206b2. By plan 193 their verdicts hold: same syntax trees, entries and tests unchanged. The docs reviewer (3, last bullet) raised it as a question, and it is not in section 4.
- **D7 above.**
- **Header, "Its review is a short one".** The user asked on 2026-12-12 not to cut review depth, and this commit changes the script 36 hours depend on.
- **3.7, architecture 143, "the review confirms it".** A rule sentence the worker changed unasked; list it for the user.

## F. Coverage of the three reports

No error-level finding is left out. Weakened or dropped:
- P 7: the checker in the repository; the by-name run's first line in the end check of plan 212.
- P 5: the commit (B9).
- P 8: "when" (D6).
- P 11: the stall counter has no limit.
- P 12: `/dev/shm` is accepted under "a disk that outlasts the machine".
- T 4: the slow module and the pinned runs (B2).
- T 7: entry 119 fails the same tests as 117 in every cell (an observation).
- Docs 13: "the latest" does not hold after a release during the check.
- Docs list "for the reviewer to run": item 12 (K1, the doctest runs) has no rerun in any report. I ran item 11 and it holds: 4 skipped, and 4 failed with `CI=1`.

The dropped nits are nits.

Not a finding against section 4, but for its revision: 4.1 lists four endings. Section 2 has two more: return code 4 with 3.9.0 (exit code 4, "exited with a usage error") and the end before the list is sent. B1 adds that one layout gives three.

## Reruns that agree with the block

- **2.1:** no return code and 2 give exit code 2 and the keyboard-interrupt line, both versions. Codes 0, 1, 3, 5 give no end, both. Code 4: no end with 3.8.0; exit code 4 after "2 passed" with 3.9.0.
- **2.2:** T's e4, no end, both. One wave (e3): internal error, both.
- **2.3:** AssertionError, exit code 3, 4 of 4 each ("2 passed" in 7 of 8, "1 passed" once with 3.8.0). `--no-waves`: the same error, 3 of 3 each.
- **2.4:** held back, "5 passed", exit code 0, both. End before the list: no end, both, and with `--no-waves` on both (T ran only 3.9.0).
- **2.5:** `-n 2` and `-n 3`, all six passed, 3 of 3. 3.8.0 `-n 4`: "6 passed".

## Checked and found right

- Every line number and quotation of the block not named above.
- 326 entries, each applies once, names distinct, only 114 in 115; the parts (16/29 = 169-179; `scheduler.py` in 10 and 13-17).
- Syntax trees of `src/` equal e2d9689's; 696098a changes nothing under `src/` or `tests/` against 32206b2.
- Baseline figures; the CI log (ten jobs, 592 each, the versions).
- T's 25/25 and 10/10.
- P's figures: 0.027 s, 1.42 s, 4.65 s, the gap table, `color.txt`.
- `mutation_part.py` at the cited lines; `_cores("4-")` gives {4}; each limit at its boundary, on a copy.
- xdist `dsession.py:209-215` at v3.9.0; with 3.8.0 a worker that never sends its list leaves `schedule` uncalled.
- pytest reads exactly `PY_COLORS`, `NO_COLOR`, `FORCE_COLOR` for colour.
- No instruction changes `src/` beyond a docstring, a test, or `main()` of `mutation_check.py`.

## Not checked

- The worker's records under `/root/pytest-waves-check` (not opened).
- P's runs of the script (records read, not rerun).
- "5 of 6 runs of the review" in 2.5: no log under `h/sf`.
- The zero-base review's 4 of 6 (2.6).
- The late-raise cell (T's logs only).
- Whether a quiet machine ever gives the other endings of B1.