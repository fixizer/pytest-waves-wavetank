FOLLOW-UP ON THE REVISED BLOCK (sha256 f198c9657eb26780…, 115 lines)

The revision is not ready yet: finding 7's replacement wording is too wide (my wording, B1), and two rule gaps can give exit code 0 where the check has not passed (B2, c2). Every new line number, quotation and case name in the revision checks out (tests/mutation_records.py lines 67, 397, 398, 663; plan lines 203, 229, 230; open items line 653; o1-kill-check).

X5, X6 and X7 below are my own small records in $SP/r288/A/mine/ (X2 is from the first audit). I read them with the script of 2884f2d the way tools/script.sh reads a case, which is one step beyond "tools/script.sh only".

## (a) Findings 1 to 20

1. Resolved, one corner. "The same lines" lets through a copy made while the part ran: same start and command line, fewer lines. Line 309 refuses it today. Proposed: "…the same start and command line, and the lines of one are those of the other or their beginning".
2. Resolved.
3. Resolved, one word. "Follows an earlier one" should be "an earlier line SURVIVED or BROKEN"; otherwise a SURVIVED after a "killed" [Q01, named today] reads as the run again.
4. Resolved as chosen; see (c) 6.
5. Partly: B4. "Is named [B08]" still does not say whether with a report.
6. Partly: B2, B3.
7. Not as written: B1.
8. Partly: B6.
9. Partly: B5.
10. Resolved. "The script passes on whatever…" reads as the instruction; say "today".
11. Partly: B8.
    - "[E25]" is five cases; four show the opposite (a line of a void run of the check is the first line). Name "E25-…-package-more".
    - The bullet names 3.8.0 only; the script does the same for a part with another `pip list` [G04b].
12. Resolved.
13. Resolved; see B11.
14. Resolved.
15. Resolved.
16. Resolved. Section 5 still has only "1.2;": add "and after SIGKILL to the first run alone the `--state` form still writes".
17. Resolved, but B10.
18. Resolved.
19. Resolved; R12 by a docstring only, see (c) 4.
20. Resolved, one point left. "Take the larger" suits the gap of more than 60 s. For "less than a second after" the larger misses a mark when the wall clock steps forward; there the clock that only goes forward decides.

## (b) What the revision made wrong or left contradictory

B1. 2.4, "the lines after a line BROKEN or a control that failed, up to the next line of an entry, the tally of the check or the exit code, are output and nothing else".
- After such a line the script itself writes its sample and the "this run" line before the output, and samples after it (H02, part-24-of-29.txt, lines 118 to 131). A part cut off before the next entry has "cut off by signal" and the state after there as well.
- By the letter the line BROKEN loses its "this run" line. X7 (H02 without that line) gives "does not count: no 'this run' line" and exit code 0; H02 is reported and gives 1. That contradicts "H02 … stay as now".
- Proposed: "'start refused' only before the command of the check. The first 'this run' line after the line of the control or of an entry is that line's, and no other is read. 'cut off by signal' is the script's only where nothing but the state after follows it in the run, and 'exit code:' only as the last line before the state after. After a line BROKEN or a control that failed, what follows its 'this run' line, up to the next line of an entry or the tally of the check, is output and read as nothing else, but for the samples, which the script writes among it; none of it makes the script fail [R02, R02b, R07; H02, H02b and H03 stay as now]. The docstring says what cannot be told: an output line that is itself a command line of the script, the line of an entry or a sample."

B2. 2.7, "is a trial: its state shows no reason of the refusal for that, and its marks are read".
- Nothing says that the lines of a trial are in no verdict. As it stands, a part of a full check started through the helper counts: no option, no refusal, so a way round 4.5.
- Its samples are of the helper's directory, while the check works in `/tmp` (docs/design/part_trials.py, lines 23 to 25).
- Proposed: "…is a trial: it is listed as one, each line with its marks, so that the trial of a marked run shows how they are read; no line of it counts and it holds nothing for the end of the check, as a run started with the option."

B3. 2.7, "A state after or a state alone whose directory is not `/tmp` … is named, with a report", against 2.11, "used in no rule".
- A part's own state after can have another directory only when the part was started with the option (1.7), so the two sentences meet exactly there.
- It is also not said whether such a state alone is still taken as the state after.
- Proposed: "A state alone whose directory is not `/tmp`, and was not given by the helper, did not look where the check works: it is named, with a report, and is taken as the state after all the same, since the commit, the tree, the Python and the `pip list` are read where they are."

B4. 2.11's list of three against 3.4's third bullet.
- 3.4 keeps a fourth thing named: the tree that is not clean in the state before of "a part started with the option". Add it to 2.11's list, or change 3.4's example to a start that was refused.
- "What concerns its lines is not" is a change that is not marked as one. Today a state after that differs is reported for such a run (Q08's output), and its control, its versions and a missing state after are named.

B5. 2.12, the `--state` bullet.
- "Taken as the state after of the run before it" and "The first state alone after the run that is a state is taken" give two answers when a run that started its check stands in the same record in between.
- That is F21: rc=1 today, "no state after" for good, the `--state` form named for ever, nothing named to run again. The list of what "does not prevent it" leaves that run out.
- Say which: either it does not prevent it either and is named by the last sentence, as in Q04 [F21 becomes 0]; or it prevents it, and the script then says that no state after can be written for that run any more, instead of naming the form.

B6. 2.2 ends the naming "For the mark" only.
- The same has no end for a missing "this run" line, for 2.6, and for a line SURVIVED or BROKEN, where 2.10 keeps "until a later line that counts".
- X5 (E24 with one more run by name: SURVIVED, sent back, a second line that meets the rule) is reported and still named "is SURVIVED: with 3.9.0 and 3.8.0, alone".
- Proposed: "Whatever names an entry, the naming ends when a second line of it meets the rule of the five tests: the entry is then reported, and no later line of it can count."
- 2.10's "plan line 222 stays, with one sentence more" then miscounts: 2.2, 2.6 and 4.6 change that sentence as well.

B7. 2.1 against 2.10.
- An entry with a line STALE is reported twice over: the line is among what is reported to the user, and the entry is without a verdict once it has a line of another verdict. No rule names it, and on these records it never reaches exit code 0. Say so, since nothing else ends it.
- Not said: whether a mark or a missing "this run" line keeps a line STALE from counting. "A line like the others" says yes, and the reviewer's reader has it so (reader.py, lines 728 to 736). See (c) 2.

B8. 2.12's third bullet against plan lines 194, 225 and 229. See (c) 5. If it stays, plan lines 225 and 229 need "with the versions of the check and not started with the option", which they do not say today.

B9. 4.7's list.
- Missing: 2.2's new sentence, which changes plan line 222; 1.7's three additions (the helper's directory is no reason of the refusal, which limits 4.5; what the `--state` form says; that the check's own directory is not compared); 2.11's "is still named … is not", which is the review's reading of 4.3.
- In it although 4.3 decides it: 2.12's second bullet for the option [Q08], which 2.11 already gives to 4.3.

B10. Section 0, "What follows from the third". A line BROKEN and a later "killed" is the fifth in that list (the first of the three of the records script in the worker's report). Name it.

B11. Section 5, "the script of 2884f2d reads the new records as well, since it reads leniently".
- That holds only if the new words of 1.7 stand in the line of the temporary directory. A new line after the `pip list` or after the processes is read by the old script as a package or a process (lines 380 and 381).
- 2.7 does not say what the new script does when it meets a record of 2884f2d. By its rule every part has "no state after" and the `--state` form is named. Proposed: "it says that the record is of an older tests/mutation_part.py and ends with exit code 2".

Nothing:
- 2.3 against the `--state` bullet. Of two states alone, the first that is a state is taken and the second is a run of its own [R04]. A file that holds only such runs and is given twice is no longer refused, which harms nothing.
- 2.11 against 2.7 on what counts (2.7 says "and that was not started with the option").

## (c) Exit codes under the rules as they stand

Exit code 0 although the check has not passed:
1. A part run through the helper (B2).
2. A line STALE whose run is marked, or that has no "this run" line, and a later "killed".
   - If a mark applies, the line does not count and the entry is "killed": D17 again, which 4.2 rejects.
   - It can happen: a part cut off right after the line leaves no "this run" line, as in i6-verdict; and the run of a line STALE lasts 0 s (w2-a), so its marks are those of the moment before.
   - Proposed for 2.1: "Neither a mark of its run nor a missing 'this run' line keeps a line STALE from counting: it tells of the code, not of the machine."
3. 2.4 read by its letter (B1, X7).
4. A line whose name continues a name of the list.
   - X6 (the base, plus one run by name whose line of entry 265 reads "NAME: and more: tests failed: 7") gives "326 killed" and exit code 0, with no word of the name. 2.5 gives 1.
   - Only a list changed during the check can print such a line, which is what 2.5 is for. Requiring that the end of the line follows the name at once closes it.

Exit code 1 although every entry is killed with the versions of the check (plan line 194):
5. Until the part runs again as a part: a part that ran with 3.8.0 or was started with the option, with its entries then killed by name.
   - X2 (G03 with N05's run by name) and F16b both give "verdicts: 326 killed" and exit code 1.
   - A part killed before its first line passes with the same runs by name [N05, 0].
   - For the option this is the user's decision (4.3); for 3.8.0 the revision makes it the rule.
6. Until one more run by name of each, not for ever:
   - M04: 11 entries that are killed and count. That is the cost that 4.6's "Rejected" names.
   - F21, if B5 is settled the second way.

Related, exit code 2 for ever: a record whose last line was cut inside its `command:` line [R01]. 2.4 keeps it as "cannot do its work", and plan line 230 keeps the record as written. Reading it as a run that did not start its check would end that.
