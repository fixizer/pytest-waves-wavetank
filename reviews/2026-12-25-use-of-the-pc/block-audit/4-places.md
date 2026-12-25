Audit of places-v1.txt, by reading only: no run, no file written, no process touched. It took longer than the ten minutes.

Short names:
- $SP = $SP
- PART, RECORDS, CHECK = mutation_part.py, mutation_records.py, mutation_check.py in $SP/n6w/tests
- PLAN n = line n of the plan document there (same numbers in the working tree)
- EV = $SP/wavetank/reviews/2026-12-25-side-by-side; AUD = EV/audit-namespaces.md
- BIF = the block in force; HO = handover-v3.txt

While a part runs, a place does give it what PLAN asks of the clone, /tmp and processes. The gaps are after a kill, between parts of different places, and in the criteria of section 3. Findings 1 to 4 and 7 can let a wrong verdict count.

**1. error, 4.1 (and 1.2): the state after a kill**
- Words: "a --state in namespaces of its own says "none" whatever a kill has left. So the script looks on the machine".
- That covers processes only. The state also reads the clone at its path (PART 827-833, `cwd=REPO` 888), and outside the place that path is the original clone.
- The command the reader prints ("no state after: write it before anything else", RECORDS 1493-1495) would therefore give a clean state of the wrong clone. The lines of a part whose copy was edited would then count. PLAN 219 guards against this: "an edit or a checkout during a part would change what the later entries run, and no line would show it".
- place.sh has no --state form, and line 9 (`rm -rf "$own"`) deletes the copy at the next start. This happened in your trial: sig-kill.txt ends at 12:57:09Z without a state after, and sig-again.txt starts in the same place at 12:57:10Z.
- Wording, added: "After a kill the script first writes the state after in the same place, on the copy as the part left it; only then may a start replace that copy."

**2. error, 3.2 and 3.1: the limit**
- (a) "the highest load of these whole suites and less than the load of one part more" has lost a "plus". AUD:43 has "the highest load measured for the chosen number of parts, plus less than 7". Read as "the highest load", the limit marks normal runs (`load >= MOST_LOAD`, PART 1305).
- (b) If the whole suites themselves show a run of more than 10 seconds, no limit satisfies 3.2 ("never a load at which you saw a run of more than 10 seconds"). 3.1 has no way down from its number.
- (c) "so that one part too many is marked" holds only while all the others run. With fewer parts, more other work goes unmarked (AUD:37).
- Wording 3.1, added: "When a test fails there or a run takes more than 10 seconds, do the same with the next smaller number."
- Wording 3.2: "the highest load of these whole suites plus a little less than one part makes (about 7: three suites at once made about 20 here); it guards less while fewer parts run, which the user is told".

**3. error, 4.2: "When it names something with a report, no place starts a new part until the cause is known."**
- This is looser than the plan, and the block does not say so. PLAN 225 lists what is dealt with "before the next part starts" both with a report and "Without one: a control that failed ...".
- Also named without a report is a file of the eight names (RECORDS 1439-1445). It can lie in `/`, which all places share (PART 1315-1322).
- Nothing says what the lines of parts still running are worth after a failure of the script (PLAN 202: "the same script runs every part"; AUD:70).
- Wording: "When it names something to be dealt with before the next part, with a report or without, no place starts one until that is done. Parts that run go on; their lines count once the cause is known not to concern them."

**4. error, 4.2: "between two parts of a place it reads the records of that place, so that the rules hold as they are, and at the end all records together"**

They do not hold as they are:
- The last part of a place gets no reading of its own. In the reading of all records, a finding in its state after is dropped when another part started after it, even before the finding arose, with a state before that lacks it (RECORDS 1406-1407, 1442; AUD:69 ran it: nothing named, exit code 0).
- What runs again in another place is not seen. A failed control stays named (1514-1523), an entry stays named (1545-1572), and a second line under the rule of the five tests reads as the first (1167).
- A run that did not start is cleared only by the same command line apart from RECORD (`key`, 502-506; 1467-1472), `--cores` included. Run again in another place, it stays named even at the end.
- A start between a kill and its --state (1496-1500) is named falsely in the last output, which PLAN 234 has committed.
- Wording: "after each part of a place, its last too, it reads the records of that place for what is to be dealt with, and those of all ended parts for the entries to run again and the five tests; a part runs again in its own place. Say how the last output explains a start between a kill and its --state."

**5. error, 1.2 and 4.1: the second environment**
- Words: "a copy of the clone and of the environment of the check".
- PLAN 210 has two environments. The one with pytest-xdist 3.8.0 runs the entries of the versions and every entry SURVIVED or BROKEN, "after the last part or between two parts and never beside one".
- place.sh copies and mounts `env` alone (9, 12) and starts only its Python (13). notes.md:62-63 lists the second as not tried.
- Wording 1.2: "a copy of the clone and of both environments". 4.1, added: "it starts a part with the Python of either". 4.5: name "never beside one" among the sentences that change.

**6. error, 3.5: "compare a run with the time of a run at the same number of parts"**
- A record cannot give this. PART 258-260: "that run is every run of the tests that the check made for its line, two as a rule and four at most ...: the script does not tell them apart". AUD:41 says the same.
- Wording: "For 6.2 the look of 3.4 replaces the prompt's rule of one and a half times the control, since a record gives one time for all runs of an entry."

**7. error, 3.4: "What closes that: ... the failing tests that the records list run once more against their entries, all of them."**
- A record lists four tests at most (CHECK 6385-6388; PLAN 198). Nothing says what follows when none of them fails.
- Wording, added: "An entry of which no listed test fails again runs by name with nothing beside it, and that line decides."
- The estimate of about an hour is plausible and on the safe side. In the worker's sweep wsl/qs-n39, 756 entries killed by their known tests took 1,314 s in sum, 1.7 s each. That was with `-x` and many jobs at once, so 864 entries one after the other, without `-x` and with up to four tests, should stay within the hour. Entries that hang to the 20-second limit add to it.

**8. error, 4.1 against 4.5: the user's decision on trials**
- 4.5 lists "a part does not start beside a trial, nor a trial beside a part" among the sentences that cannot stay. 4.1 keeps it: "starts nothing beside a trial or a check that has no place".
- "that has no place" can also be read with "a trial". A trial in a place would then be allowed, against the decision of 2026-12-15 (PLAN 211).
- Wording 4.1: "starts nothing beside a trial, in a place or not, nor beside a check without a place". 4.5: "The decision on trials (211) stays; the new script has to keep it, since a part in a place sees no trial."

**9. error, 4.1 (last point) and 4.3: the form of the record**
- An added line makes a state none, since the keys are a fixed list (RECORDS 929-967). With form 5 the reader refuses every record of form 4 (665-668). Among those are run62 and run63, whose kills stand for D3 (AUD:64, NOTES.md 222-237).
- 4.3 raises this for the limit only. A change of PART also asks for all its trials again (PLAN 235).
- Wording 4.3, added: "The line of 4.1 changes the form: settle how records of form 4 stay readable." 4.4, added: "All trials of plan line 235 run again after the decision, with 6.3."

**10. error, 1.2: "So what plan section 6 says of the machine, the clone and two parts that follow each other can hold for each place as it stands."**
- This is not so for the machine. Load, waits, memory and out-of-memory kills are the machine's in every place (PART 280-281; AUD:93), and `/` is shared. 4.5 itself says so.
- Wording: "So what plan section 6 says of the clone, /tmp and two parts that follow each other can hold for each place; load, memory and / stay those of the machine."

**11. error, section 2 against HO 3 and 3.5**
- HO 3: "leave nothing running, since the review runs its suites and its own measurements on this PC next". HO 3.5: "hand over the rest first" when this work takes longer. The measurement "with nothing else running" then meets the review's suites.
- HO 3.5 also asks for "section 4" only, not for the proposal of section 3.
- Wording HO 3.5: "What sections 3 and 4 of ... name. Measure (section 2) before you hand over; only what runs nothing heavy may come later."

**12. error, 2.2: "the tests whose runs took longest (your run-times.txt)"**
- That file is from the old machine (2026-12-23) and from 797 tests ("797 passed in 272.17s"). The suite now has about 1,540 (NOTES.md, 21:00).
- Wording: "the tests whose runs take longest, taken anew on D3 (run-times.txt is of the old machine and 797 tests)".

**13. error, 4.4: "the trials of 1.3 again through the new script, at the number of places that you propose"**
- With more than four places the clone of 1.3 does not do. Four entries split into five parts leave one empty, with exit code 1 (CHECK 6344-6348, 6449-6451), and 4.1 allows "no part twice".
- Wording, added: "with a clone narrowed to at least as many entries as places".

**14. error, 4.5 against 4.3: "The documents stay as they are. The hand-over has each sentence that would change ... in the docstrings"**
- 4.3 changes the docstring in the commit. "The hand-over" is defined in the introduction as the block, but here means the worker's report.
- Wording: "The plan and CLAUDE.md stay as they are; docstrings change with the code. Your report has each sentence that would change ..."

**15. improvement, place.sh, for 4.1** (from the code, not run)
- (a) CORES that python3 cannot read gives an empty loop, so no lock is taken. With CORES empty, `own` is `$check/places/`, and line 9 deletes the copies of all running places before mutation_part.py refuses.
- (b) Nothing makes `locks/`. Without it every start says that the processor "belongs to another place".
- (c) Exit code 5 stands for the lock, the copy and the mounts alike.
- (d) The look on the machine and the start are two steps, so two starts in one second both pass.
- Wording 4.1, added: "It refuses cores that it cannot read, and looks and starts under one lock."

**16. improvement, 3.3: "How long 6.2 and the next full check then take"**
- HO 2.4 forbids "the measurements for the figures (3.4 of the block in force)", which include the time of a run with its second look. So this can only be an estimate.
- Wording: "Estimate, from the time of a run in 3.1 and a few seconds for the second look, how long ..."

**17. improvement, 2.3: "Where it shows work of Windows"**
- No measure is given, and work of Windows during the rounds goes unseen. The worker's hostwatch.py:67 uses 1.4 times the fastest.
- Wording: "Where its median is above 1.4 times the fastest, or one round takes a tenth longer than the others, these rounds run again."

**18. improvement, 2.1**
- "an environment made as that of the check": add "new, and with PYTHONDONTWRITEBYTECODE=1". On the old machine this made 158 s out of 137 (BIF 3.3).
- Two runs at once are not measured, although up to 10 busy numbers run at full speed (r6/cores.sh). If 3 fails the criterion, only 1 is left. Add 2.

**19. improvement, 3.1**
- "of numbers within a tenth of it, the smallest" can mean a tenth of the number. Wording: "of numbers whose runs an hour are within a tenth of the most, the smallest".
- Some tests have deadlines of 10 seconds of their own (test_parallel.py 516, 565, 1388, 2077; test_reruns.py 504), so the 10-second criterion leaves them no margin. Add: "name what comes near these".

**20. improvement, 3.2: "Until the user has decided, the limit stays 16"**
- 4.3 and 4.4 change the limit and try it before that. Wording: "Until the user has decided, every part that counts runs with 16".

**21. improvement, 4.5: "from 2026-12-12 to 2026-12-16"**
- The parts of at most about 90 minutes are the user's decision of 2026-12-08 (PLAN 195). -n 4 with the second look, and which records are kept, are from 2026-12-23 (BIF 7.5, 7.6). Wording: "from 2026-12-08 to 2026-12-23".

**22. improvement, 1.3 and its evidence**
- "tests/mutation_records.py read both records" for the parts in places rests on notes.md:50-52 alone. records-read.txt is the output for n2-a and n2-b, which shared one clone. Add the output for pl-a and pl-b.
- notes.md:12 says "most runs are marked for their load"; in the records it is every run.

**Checked and found right:** 1.1; the rest of 1.3 against the records; the load of about 20 for three suites and the 28 of 32 processors; the quotations and line numbers 209, 211, 217 and 232; TIME_LIMIT; the list of short times (each line opened); MOST_LOAD, its two trial cases and the refusal of records marked with 16; points 13 to 15, 7.5 and the prompt's 16; STALE, and entries with lines in two places, in the reading of all records; in place.sh the locks, the trap and the mounts, two places started in the same second, and CHECK on a tmpfs (below /tmp it ends with exit code 5, on another tmpfs it works); nothing in this block presents the reviewer's choice as the user's decision.

**Not verified:** what stands only in notes.md (exit codes 143, 124 and 129, the counts of 15 processes, the refusal of the third part), and HO's "the user's decision of 2026-12-25" on the order, for which I saw no source.
