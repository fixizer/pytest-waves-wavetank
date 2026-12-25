Audit of `blocks/322bc21-after-check-handover.txt` (state of 21:22 KST). There are 15 errors or gaps; 1 to 4 change what the worker would do. Before you send it, also check point A under "Could not verify": the only written source I found says that the user had NOT yet decided the new order.

Sources, with S = `$SP`:
- "plan" and "open items": `S/n6w/docs/design/pytest-waves-architecture-plan.md` and `...-open-items.md`. Scripts, tests and CLAUDE.md are also from `S/n6w`.
- "notes" and `decisions.md`: `/root/pytest-waves-check/r6/NOTES.md` and `r6/report/decisions.md`
- "prompt": `/root/pytest-waves-review-records/handoff/2026-12-24-move/3-new-worker-prompt.txt`
- "records": `$SIDE/records/`
- "your notes.md": `S/wavetank/reviews/2026-12-25-side-by-side/notes.md`

## Errors, most serious first

**1. Item 3.3, "plan section 6 where it says that one part runs at a time: ..."**
The six names are exact (plan 211, 217, 221, 231, 232, 235), but the list misses the strongest statements. One of them is a user decision that your new rule breaks.
- Plan 210:
  - "Nothing else uses the clone, the environments or the check's own directory ... until the last part has ended".
  - "The one exception (the user's decision of 2026-12-14)": `mutation_list.py`, `mutation_records.py` and the run of the five tests run "between two parts and never beside one". Your 3.3 runs the reader while other parts go on.
- Plan 213: a directory left behind is removed "when no process of a check is running, before the next part starts, and the script does not start beside it".
- Plan 214 and 216: stray files, and the run of the five tests "between two parts".
- Plan 219: a run that started its check before the state after was written is named with a report.
- Plan 224, 225 and 230: "It runs after each part on the records so far, before the next part starts".
- Plan 195 (29 parts) and 209 (the summary of the decisions).
- `tests/mutation_records.py`: 18-21, 140, 166-167 ("between two parts and never beside one"), and the printed texts at 1222, 1438, 1448, 1455, 1466 and 1496-1500.
- `tests/mutation_part.py`: 129-130, 200-202, 237-239, 278-280.
- `docs/design/part_trials.py`: 24-26.
- CLAUDE.md 25: how the check runs and what it needs.
- Trials (f) and (k), plan 242 and 247, say that a second part is refused. That stays true without namespaces.
- Plan 217 and 232 do not themselves say that one part runs at a time. 217 has the limit and "the load ... of the whole machine"; 232 has "nothing else heavy runs".

Wording: "plan section 6 wherever it rests on one part at a time: From a clone and two virtual environments of its own, The command of a part, The record of a part, Stray files, When a line does not count, The state after, Between two parts, The script of the records, The order, While the check runs, How the command of a part is tried; the docstrings of the three scripts and the texts that tests/mutation_records.py prints; CLAUDE.md line 25. This list does not replace your search."

**2. Item 3.3, Between two parts: "when it names something with a report, or a part was killed, no new part starts"**
This is looser than today's rule, and the block does not say so. Plan 225 and the heading at `mutation_records.py` 1222 ask that everything named be dealt with before the next part, also what is named without a report:
- a failed control ("the cause is found and the part runs again")
- a stray file or a directory of a check
- a tree that is not clean
- a process in a state before
- a missing state after
- a run that did not start

Wording: "when it names anything to be dealt with, with a report or without one, or a part was killed, no new part starts ...". If the looser rule is meant, say that it changes plan 225.

**3. Item 1.2, "calls what lies behind points 1, 3, 4 and 5 missed conditions"**
The four are right, but there is a fifth.

| Point | Open item 28, line | Contradicts, in item 21 | Finder named |
|---|---|---|---|
| 5 | 666 | decision 3 | the implementer's reviews |
| 4 | 667 (the class without a report only) | decision 13 | the review of 86f3cea |
| 3 | 668 | "Collection" and decision 14 | none |
| 1 | 674 | decision 16 | none |
| no point | 676 | none named | none |

- The fifth: a wrapper of a conftest can make a report where a collection ended with an exception such as `SystemExit`. Only `settled.md` line 8 has it.
- None of the five sentences says that the user had approved the wrong statement. Open items 393 says that these decisions are the user's.
- 666, 667, 673 (for 668) and 675 (for 674) say "for the user to confirm"; 676 does not.

Wording: "... points 1, 3, 4 and 5 missed conditions, and a fifth that no point names (open item 28, the `SystemExit` case; settled.md, line 8): add it to the points. The statements behind the four stand in decisions 3, 13, 14 and 16 of item 21, which are the user's."

**4. Item 3.3, "64 in place of 16: two for each processor, as it was on the machine before. With it its docstring ..."**
- The arithmetic is right (16/8 and 64/32), but no source gives it as the reason.
  - Plan 217 and `mutation_part.py` 369-370 say "far from where a test would reach" the limit of 20 seconds.
  - The review that proposed 16 says: "The threshold of 16 assumes the priority; without it I would use 12", and that the margin "is an extrapolation" (`S/wavetank/reviews/2026-12-12-e2d9689/zero-base/zero-base-C-procedure.md:110`).
- The old 8 were cores; the 32 are the threads of 16 cores. So the limit for each core doubles from 2 to 4. Notes 292-294: at 12 to 16 busy numbers, two now and then share a core and take 1.8 to 1.9 times as long.
- `MOST_LOAD` has a comment (369-371); the docstring is the module's (266). The plan's sentences are 217 and 241.
- Missed: `REASONS` (385) contains the value, and `mutation_records.py` 207-208 builds from it the only form of a marked line that it accepts. With 64, a record with "DOES NOT COUNT: a load of 16 or more" is refused with exit code 2 (from the code, not run). I counted 111 such files below `r6/run63`, `r6/wsl/records` and `trials/r6`, four of them by-name records of run63.

Wording: "64 in place of 16: the same number for each processor, though not the reason for which 16 was chosen (plan line 217), and twice as much for each core, so 3.4 has to show that it holds. With it the comment above it, line 266 of the docstring, plan lines 217 and 241 and the two cases in part_trials.py; and settle how tests/mutation_records.py reads records marked with 16."

**5. Item 3.3, "Some of these sentences are the user's decisions of 2026-12-12, 2026-12-14 and 2026-12-15"**
This understates it. By plan 209 the user confirmed the whole procedure as it then stood on 2026-12-14, so undated paragraphs (217 with the limit, 231, 232) are covered too. By date:
- **2026-12-12:** the higher priority on the fast cores (211), the parts with `scheduler.py` first (231), stray files (214), the 29 parts (195).
- **2026-12-14:** Between two parts (221), The script of the records (222-230), the exception in 210, How the command of a part is tried (235).
- **2026-12-15:** in 211, "a part does not start beside a trial, nor a trial beside a part" and what the telling of processes leaves untold; the report rule in 219 and 225.
- **2026-12-16, missing in the block:** in 225, a failed control is named until its part has run again, and every "failed" line is reported.
- The thresholds in 217 are "the proposal of the zero-base review of 2026-12-12", not a user decision of that day.

Wording: "By plan line 209 the user confirmed the whole procedure on 2026-12-14 and decided single points on 2026-12-12, 2026-12-14, 2026-12-15 and 2026-12-16: quote every sentence that changes, with its date and what it becomes."

**6. Item 3.3 against the prompt**
Prompt 19 tells the worker: "Keep --nice -10, -n 4 and the limit of a load of 16", and that in the command of a part "only the numbers of the cores change". The block does not say that it departs from this.
Wording: add "For this commit alone, this replaces the prompt's sentence on keeping the limit of 16."

**7. Item 3.5, "This fills points 13 to 15 of your list"**
`decisions.md` 47-49: 13 is cores, `-n 4` and the limit; 14 is parts side by side; 15 is what the check should record of work of Windows. 3.4 measures only `-n 4`, and nothing in 3.4 or 3.5 answers 15. Prompt 19 and 20 ask for a recommendation on each.
Wording: "This fills point 14 and, for the cores and the limit, point 13. Whether -n 4 still fits (13) and what to record of work of Windows (15) need a recommendation of their own."

**8. Items 1.2 and 2.1, the rule for points 1 to 6**
- "What D3 changes in the documents for points 1 to 6": point 5 is already in 86f3cea (`decisions.md` 3 and 18; the sentence of open items 666 stands in that commit). Wording: "what 86f3cea (point 5) and D3 (the others) change".
- The quoted rule (CLAUDE.md 24) is about a "verified from source" assumption. The sentence that fits changes to user decisions is in CLAUDE.md 22: "contradicting a settled rule is not done this way: stop and ask, as for a wrong assumption below". 2.1 quotes that paragraph but stops before this exception. Quote it in 1.2.

**9. Item 2.3, "Commit D3 locally ... and leave the tree clean"**
The tree also holds texts of the later commit of the documents. The plan is modified, and by notes 252-254 D3 leaves out the plan and architecture §7 from line 453 on. Those texts, and `r6/docs-edits/p6_machine.py`, change the same plan paragraphs as 3.3.
Wording: "put the texts of the commit of the documents aside first, outside the checkout, and bring them up to the commit of 3.3 afterwards."

**10. Item 3.2, "Without the namespaces the second start was refused with exit code 2"**
It was a third start (cores 8-11, `--nice 10`), without namespaces, beside two parts that ran in theirs. It was refused for their four processes (`st-refused.txt` 29-34).
Wording: "A part started without namespaces beside two that ran in theirs was refused with exit code 2."

**11. Item 3.2, the `--state` form and the running part**
- "The processes of the other parts": `cut-kill.txt` 62-64 lists two processes of one other part (cut-limit). Wording: "of the other part that still ran".
- "The record of a part that still runs" was `n2-a.txt` cut before its exit code (your notes.md, item 4), not a record of a running part. The behaviour does follow from the code (`mutation_records.py` 1491-1495).

**12. Item 3.2, the cut-offs, two omissions**
- Both states after name the part's own directory (`cut-term.txt` 61, `cut-limit.txt` 62). It is gone with the tmpfs, but the reader still says to remove it (your notes.md 30-31).
- These trials ran three at once with `--nice 10`, not with the command shown.

Wording: add both facts to the bullet.

**13. Items 2.1 and 2.2, incomplete lists**
- 2.2: the worker's checks before the commit (notes 248-251) also have the random check, `test_whole` and `test_files` in env390, env311 and env380, and `tools/compile_all.py`. Wording: "the checks of step 3 of your Next steps".
- 2.1: the verdicts of rev17's last skeptic came at 20:59 (`r6/rev17/verify-code.json`), after the build that rev18 reads. They confirm two code findings and call both proposed fixes insufficient. The notes do not say whether they are taken in. Wording: "Take in what rev18 finds and the last verdicts of rev17."

**14. Item 3.5, "10 seconds, half of TIME_LIMIT"**
The value is right (`tests/conftest.py` 42: 20 seconds), but it is not the only clock. `tests/test_parallel.py` 516, 565, 1388 and 2077 and `tests/test_reruns.py` 504 have deadlines of 10 seconds, for which the criterion leaves no margin.
Wording: add "and name every run that comes near the deadlines of 10 seconds in the tests".

**15. Low**
- 1.1, "After any change of src/ or of a test, 6.1 and 6.3 run again": the block in force (line 3) and plan 235 tie the trials to a changed script or test, not to `src/`. Wording: "After any change of a script or a test (a change of src/ brings one)".
- 3.6: the prompt's rule of 1.5 times is "For the runs by name of this round" (line 20), not for each part of a full check. "The same runs are made" does not hold for the control runs, whose number goes with the number of parts.
- 3.2: at 21:34 `reviews/2026-12-25-side-by-side/` was untracked in the local wave tank clone. The worker finds it there only after a push.
- Intro: 2.3, 2.4, 3.4, 3.6 and 4 have no mark. I found no user decision behind them, except for `-n 4` and the second look (7.5 of the block in force).

## Could not verify

- **A. Intro: that the user decided the new order on 2026-12-25.** The supervisor's memory entry of 21:13 (`$PROJECT_DIR/memory/stage-8-implementation-2026-12-09.md`, 132 f.) says "Proposed to the user, NOT decided yet". The block was saved at 21:22, so the decision would have to fall in between. I did not open your session's transcript, since it was not on my list. The wish to use the whole PC is repeated only in your notes.md (5-6).
- **B. 3.2: which process got which signal.** Only your notes.md says it, with the exit codes 143 and 124; the records agree with it.
- **C. 3.2: what `mutation_records.py` printed for the cut-offs, the `--state` records and the "running" part.** Only its output for n2-a and n2-b is kept (`records-read.txt`).
- **D. 3.2: "No process of the part and no directory of a check was left".** Shown only indirectly, by the state of `st-refused.txt` two minutes later.

## Checked and found right

Intro (D3 as the fifth commit, 6.1 to 6.3); 1.1 (points 1 to 6 made, 7 to 9 change `src/`); all CLAUDE.md quotations word for word; the terms rev18, sweep, crash scan and base runs; 2.4; 3.1 (`_directories` 1329, `_processes` 1384, the limit chosen for eight cores); 3.2 (clone, entries 3, 4, 6 and 26, 30 tests, `mutation_part.py` unchanged, the command, both states, exit codes 0, verdicts, 25.15, a state after for both SIGTERM); 3.3 (the six names, the cases 15.99 and 16.00); 3.4 (8 times 4 processors); 3.5 (90 minutes, plan 195); 3.6 (`-n 4`, second look); 5 (as 6.6 of the block in force). Section 4 has nothing to check beyond the points it names.

