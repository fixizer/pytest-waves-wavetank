AUDIT OF THE BLOCK 2884f2d-followup.txt

The block is not ready to hand over. It has one request that contradicts itself (2.3), one wrong fact that would go into the documents (3.3), and two rule changes that stand under the wrong attribution (2.10, 2.11). Twelve further points need a sentence each, and the rest are small. Its line numbers, quotations, records and cases otherwise check out.

SP = $SP. Cases were run with `cd $SP/r288/R; tools/script.sh CASE`. My outputs are in `$SP/r288/A/out/`, my own small cases in `$SP/r288/A/mine/X1` to `X4`, run with `$SP/r288/A/runmine.py`.

## Findings, most serious first

**1. 2.3, "[A04, A05, N07 and N08 stay so]" against "two runs at two places of one record, or in two records that differ, are two runs" — CONTRADICTION**
- N07 is two files that differ: `copy-before-state.txt` (9596 bytes) is the beginning of `part-07-of-29.txt` (11789 bytes). By the rule it is no record given twice.
- N08 is one file that holds the run twice (430 lines, twice 215). By the rule these are two runs.
- Content cannot tell them from R03 and R04: I split the three files at the command lines, and the doubled runs are byte-identical in R03 (two refused starts), R04 (two states alone) and N08 (two parts) alike.
- All six give rc=2 today.
- Proposed: "Wanted: a run that started its check and stands twice among what was given, with the same start, command line and lines, is exit code 2 as now: one file given twice [A04], a copy [A05], a copy made before the `--state` form [N07], or twice in one file [N08]. A start that was refused and a state alone have no line of an entry: two of them at two places of a record are two runs, whatever their times [R03, R04]."

**2. 3.3, "4 runs one at a time (1 without an end, 3 with the internal error), then 24 in batches of three and of six" — WRONG FACT**
- None of the 28 runs with 3.8.0 was made alone. Evidence: `$SP/r696/audit/logs/summary.txt` lines 15 to 60 and the times of the logs.
  - `second-380-1` (no end) was created at 08:16:26.35. Five other runs (`fx`, `fxnw`, `second-390-1`) ended at 08:16:28.2 to 28.8 after 2.0 to 2.5 s each: a batch of six.
  - `second-380-2`, `-3`, `-4` each ended within 0.04 s of `second-390-2`, `-3`, `-4`, at 1.3 to 1.6 s a run: pairs.
  - `secondU` a and b had three runs with each version at once; c, d and e had six with 3.8.0.
- The counts are right (23, 3, 2). The audit's own record says "batches of two or six small runs at once", which report-D quotes.
- As written, the open items would imply a run "one at a time" without an end, against the block's own explanation.
- Proposed: "None of the 28 was made alone: the first, which had no end, in a batch of six small runs; three beside one run with 3.9.0 each; 24 in five batches of six runs at once (20, 2, 2). Line 649 gets, at '(that audit's runs)', that they were made two or six at a time."
- The sentence on the zero-base review's 6 runs ("while three other reviews ran…") is in neither report-D nor notes.md. It is unconfirmed, and the block does not say what line 653 gets.

**3. 2.10, "until it has a later line of a run of the check" — AMBIGUOUS, and WRONG ATTRIBUTION (not in 4.7)**
- The finding is in none of the three reports or notes.md, and it cites no case. The case is D11.
- Read line by line, the last SURVIVED still names the entry, so D11 is not fixed.
- Read as "the first such line", D23 loses its naming. There the first SURVIVED does not count (a file), the second is the first that counts, and today it is rightly named.
- It also replaces "a later line that counts" of plan line 222 and of 3.10 of the last block. The reviewer's reader lists this as an open choice (`$SP/r288/R/reader.py`, `again_ab`).
- Proposed: "Plan line 222 stays, with one sentence more: a line SURVIVED or BROKEN that counts and follows an earlier one of the entry that counts is the run again of plan line 197 and names the entry no more; the verdict, or the report of lines that differ, says the rest [D11: not named, exit code 1 for SURVIVED; D23 and D25 stay named]." List it in 4.7.

**4. 2.11 third bullet, "For a run without words it stays: … until they have a line that counts in any run of the check [M04 …]" — WRONG ATTRIBUTION / AMBIGUOUS**
- It does not stay. Line 719 takes only lines later than that run, and M04 gives rc=1 with all 11 entries named. "In any run" makes M04 0.
- The user's 4.6 is about runs by name only. The reader has this as an open choice too (`noline`: later or any).
- Proposed, either: "…stays as the script has it: until they have a line that counts after that run started [M04 stays 1]"; or keep "any run", say that M04 becomes 0, move it to 4.7 and have plan line 222 changed.

**5. 2.11 first bullet, "used in no rule, as now (line 847): it is not the measure of the versions [Q08]" — WRONG FACT; 2.12 does not say which bullets change the script**
- Q08's output: "the measure of the versions, the part that started first: …/trial.txt #1 … started with --start-anyway" (lines 550 to 552 of the script). So the measure is a change, not "as now".
- Today the script also reports to the user "its state after differs" for that same start-anyway run. The block does not say whether what such a run's states show is still named.
- In 2.12, N05 and Q04/F14 are as now. B08 (not named today), R06/Q08, I03, the naming of a run in between and T02 are changes.
- Proposed: "…as now for its lines (line 847); new for the measure [Q08]. What its states show of the machine (a file, a directory, a process) is still named; what concerns its lines is not." Mark each bullet of 2.12 "as now" or "changes".

**6. 1.7 with 2.7 and the trials — MISSING**
- 2.7 voids "a run whose state before shows a reason of the refusal". After 1.7 that includes a temporary directory that is not `/tmp`.
- A state written through the helper shows only "temporary directory: …/fake-e/sub" (the worker's `/root/pytest-waves-check/trials/8dcacd4/records/e-limits.txt`, lines 48 and 166; the review's pt3, pt4).
- That record is "a marked run" among the trials of tests/mutation_records.py (plan line 242; it is in the worker's `records-trials-2884f2d/`). Section 5 asks for those trials again.
- A state alone written while `/tmp` cannot be used looks into `/var/tmp` and says "directories of a check: none" [q1-tmp-full].
- Proposed for 1.7: "The state says when its directory was given by the helper." For 2.7: "Such a run is a trial: it shows no reason of the refusal, and its marks are read. A state after or a state alone whose directory is not `/tmp` did not look where the check works: named, with a report."
- 1.4 adds a reason of the refusal as well, so "a fifth" makes six. Say "two more".

**7. 2.4, "no line of the output of the check, whatever it holds, makes the script fail or lose a line of an entry" — CANNOT BE DONE as written**
- Output lines and the script's lines share one form.
- X3: an output line "tests/mutation_part.py, a part: …" after BROKEN splits the run. The SURVIVED line and the state after are lost.
- X4: an output line "killed    blocked tests not skipped: tests failed: 9" makes a line of entry 4.
- The reviewer's own reader does not meet the sentence either.
- Proposed: "'start refused' only before the command; 'cut off by signal' and 'exit code:' as the last such line; the lines after a line BROKEN or a failed control, up to the next line of an entry, the tally or the script's exit code, are output and nothing else; none makes the script fail [R02, R02b, R07, H02, H03]. The docstring says what cannot be told: an output line that is itself a command line of the script or the line of an entry."

**8. 2.2, "both rules are applied to such a line, each by itself" — CONTRADICTION with plan line 212**
- E07 has a first line that is marked and meets the rule, then a second that meets it. Today it gives "TO RUN AGAIN: none" and is reported.
- With 2.2 the mark names it until a later line counts. No later line can count for an entry that only the five tests kill: plan line 212's "would have no end".
- Proposed addition: "…for the mark, the naming also ends when a later line meets the rule as well: the entry is then reported [E07 stays as now]."

**9. 2.12 fourth bullet, "When another run of the records that were given started between the last line of that run and the state" — AMBIGUOUS, MISSING**
- The `--state` form is itself a run whose command line comes after that last line and before its state. So are starts that were refused.
- X1: one command line of a `--state` form without a state, between the killed part and the good state alone. Lines 397 to 398 pair only neighbours, so the part has "no state after" for ever, and the remedy that the script names cannot help. Such a line is what 1.1's u1-state leaves; an interrupted `--state` or a state that 1.4 voids does the same.
- Proposed: "…when a run that started its check began after the last line of that run and before the state. The first state alone after the run that is a state is taken; a state alone that is none (2.7), a command line without a state, or a start that was refused in between does not prevent it."
- F14 shows the free label, not "whenever".

**10. 1.8, "The usage names every exit code: 0 and 1, which are the check's" — MISSING**
- The script passes on whatever the check's process gives. [o1-kill-check] has "exit code: -9", and `sys.exit(-9)` is 247.
- Python gives 2 when it cannot open the check, which collides with the refusal, and 1 for a traceback of the check. Report-P's "exit code 2 is both a refusal and whatever the check's Python returns" is dropped.
- So "an exit code … which the check cannot give" is not defined.
- After a record that filled [v1], the `--state` form of plan line 210 appends to the cut line. In Q02d its command line is glued to "tests failed: 1".
- Proposed: "…and what the script exits with when the check ends by a signal or with another code, kept apart from 2 and from the new one. A run that finds the record's last line without its end writes a new line first."

**11. Line 7, "what the rules left open, which 2.11 and 2.12 settle" — DROPPED FINDINGS**
- Report-R 12, "lines of 3.8.0 runs, other-version runs and other commits are never the first line that meets the rule" (E10, E21, E25-…-package-more: rc=0), is not in the block.
- Nor is the reader's choice `versions_hold`. A part that ran with 3.8.0 holds nothing (G03).
- X2: with all 11 entries then killed by name, the output is "326 killed" and exit code 1, "missing 68 to 78". Plan line 229 says only "of the commit of the check".
- Proposed: two bullets more in 2.12 (both "as the script has it", for the plan to say); and "which 2.1, 2.5 to 2.7 and 2.10 to 2.12 settle".

**12. 1.9, "The script cannot write what it has not read" — WRONG FACT**
- The same sentence says the tests "still wait in the queue"; report-P says "five lines waited in the queue". The reader thread had read them. The handler (lines 441 to 443) does not take them out.
- Proposed: either ask for it where it cannot wait for the queue's lock, or give the real reason. Taking them out in the handler can wait for the lock that the main thread holds inside `lines.get()`.

**13. 2.7 with 1.6, "every line that tests/mutation_part.py writes for its kind" — MISSING**
- Every record so far has the other wording in the state after a part: `_base/part-07-of-29.txt` line 207, the review's `a-byname-119.txt` line 109, the worker's `a-byname.txt` line 163. The new script would read them all as "no state after".
- Proposed: "The script reads the records of this commit's tests/mutation_part.py; those of 2884f2d and before it need not read: say so in the docstring." The old script reads new records, since it is lenient, so "the exit code before and after" works on new-format records only.

**14. Section 4 — MISSING**
- 4.2 to 4.6 carry no "Rejected:". Plan section 6 records each decision with what was rejected (lines 197, 200, 211, 212), and the last block's section 4 gave it.
- The worker was not there. What the alternatives were I could not confirm: the report to the user is not among the inputs.

**15. Section 2, "The names in brackets are cases of `cases.py`" — WRONG FACT for three**
- `cases-extra/T01`, `cases-extra/T02` and `clones/dirty` are not in the local wave tank at a420732: `tools/records-reader/` has only cases.py, diff.py, fuzz.py, gen.py, reader.py and tools/. The remote is unconfirmed.
- Proposed: say how each is made (the last part cut inside the `pytest-xdist` line of a state; three parts and the output of a first reading in one directory, read as `DIR/*.txt`; a clone with an entry's text changed and not committed).

**16. 1.2, "Once that other run has ended or was killed, the record is written as now" — AMBIGUOUS**
- A lock file or a line in the record would shut out the `--state` form after a kill, which is when plan line 210 needs it.
- I tried a lock on the open record: it refuses a second process and is free after SIGKILL of the holder.
- Proposed: "…told by something a kill cannot leave behind, such as a lock on the open record. Trial: after SIGKILL to the first run alone, the `--state` form writes."

**17. Section 0, "Your decisions are confirmed" — AMBIGUOUS / DROPPED (report-D nit 26)**
- The user did not confirm them.
- Plan line 230 keeps the worker's names of the directory and of the records under "(the user's decision of 2026-12-14)".
- Report-R's "consequence to know" is gone too: a part that is all BROKEN for a cause of the environment and runs again leaves every entry reported.
- Proposed: "The review confirms…; they stay yours in the plan (line 230)."

**18. 3.2 — DROPPED places**
- The same "above" alone stands in plan line 203, the rule's own sentence, which report-D named, and in the comment at tests/mutation_records.py line 67.
- The wording asked for is right for the temporary directory of the system. pytest 9.2.0 empties a given `--basetemp` at the start (`_pytest/tmpdir.py`, lines 194 to 198), and a file in `pytest-of-USER/` counts as well. Neither needs a change.

**19. Smaller dropped findings**
- R12: a name that continues a name of the list is credited to it.
- Report-R 13: a process in a state before is named without a report, which the plan lacks.
- Report-P 8: the moments of trial (e) have no helper.
- Report-P 6b: the check finds its temporary directory after the script did; the docstring should say that this is not checked.
- Defensibly left out: the n7 list, y1, the trailing space, the sample order, the pip notice (notes.md settles it), report-D nit 27.

**20. NITS**
- 2.5: "H01d" is four cases, and two give 1 today; name "…-package-more". Plan line 225 says "no line of such a run".
- 2.13: the wanted behaviour for the impossible time is not said.
- 1.1: [u4-cut-off] and [u5-normal-end] carry a state alone that the tool appended, so "the record ends with" is inexact.
- 4.7 stands under "The user's decisions". 2.9's second half is plan line 211 already. 1.3 ("what is not told") and 1.9 (hidden changes) accept limits without a place in 4.7.
- Section 0: "at any moment" was looks every 0.2 s; "every item … carried out" against 3.1's "carried out in part".
- 1.9 clock: `time.monotonic()` does not count a suspended machine, which the gap is there to show. Name the clock, and "this run: N s" as well.
- 2.11 second bullet: plain `git status` takes a lock in `.git`; `--no-optional-locks` keeps "changes nothing".
- Sections 5 and 6: nothing says which trials run again after an amend, or how architecture §7 names the amended local commit on which 2884f2d's trials ran.

## Checked and found right
- **Records of section 1:** all 21 opened (d-stall, g_h_quoted, i6, i7, i8, n1 to n6, n8, q1, q3, t2-0.30b, t3-0.13, t4-0.105, u1, u2, u4, u5, v1, w2-a/b, x1, y2, z1). Lines and order are as the block says. The script of 2884f2d reads t3 (rc=2), t2, t4, z1 and n8 as the block says.
- **Cases of section 2:** every one run. Exit codes: D17 0; S01, S01b 0; R03, R04, A04, A05, N07, N08 2; R01, R01b, R02, R02b 1 with a traceback; T01 traceback then 2; R07 0; H01b 0; N09, E15 0; R05, F28, F15, N06 0; Q13 0; C08 0; Q08, F16b 1; E22, M03b 0; dirty 0; Q12, M04 1; N05, B08 0; R06 1; I03a 0, I03b 1; Q04, F14 0; T02 2. No git: 1. The three points of 2.13 hold.
- **Line numbers:** every citation of both scripts, and every document quotation and line number of section 3.
- **Section 0:** the figures agree with baseline.log (367.65 s and 367.64 s), notes.md and the reports.
- **Tools and reports:** the eight tools named, the reports and the 113 records exist in the wave tank clone.
- **Attribution:** 4.1 to 4.6 match what the user decided. No other sentence gives the user what the user did not decide.
- **Hygiene:** no e-mail address, personal name, model or vendor name, or session path.
- **Trials:** those of 5 can be done; 1.6 by comparing records, 1.9 at unit level.

## Not checked, unconfirmed
- I did not run tests/mutation_part.py. The tracebacks and exit codes of 1.1, 1.5, 1.7 and 1.8 are report-P's, and they agree with the code.
- The remote wave tank; the report to the user; the zero-base logs.
- The roughly 130 cases that neither the block nor this audit needed, and the 1500 combinations.
- Before I switched to `GIT_OPTIONAL_LOCKS=0`, I ran `git status` once each in `$SP/review` and `$SP/wavetank`. Both index files are unchanged; the `.git` directory times moved. I wrote only under `$SP/r288/A/`.
