# The third audit of the head, sections 2 and 3, and 4.3 (2026-12-26)

## What became of the findings

| | What became of it |
| --- | --- |
| 1 | Taken in: 2.4, the look, with the auditor's words but for small changes, and a trial in 2.10. |
| 2 | Taken in: 2.4, the wait, and a trial in 2.10. |
| 3 | Taken in: 2.4, third point, and a trial in 2.10. |
| 4 | Taken in: 2.4, the wait. |
| 5 | Taken in: 2.4, the look, and a trial in 2.10. |
| 6 | Taken in as a rule of the reviewer: when more than half of the lines of a part do not count, whoever looks stops that machine and reports it (2.4, 4.3, 2.10). |
| 7 | Taken in: the last paragraph of 4.3 (what is the reviewer's reading and not the user's decision; the user was told), the words of its last point, and in 2.10 that plan line 235 holds for each false machine by itself. |
| 8 | Taken in: 2.10. |
| 9 | Taken in: 2.10, first paragraph. |
| 10 | Taken in: 3.1. |
| 11 | Taken in: 2.6. |
| 12 | Taken in: 2.5 and 4.3. |
| 13 | Taken in: 2.3, 2.4, 2.5, 3.1, 3.4 and 4.3. |

## The report

Audit of part2-final.txt (sha256 e6d39be1...): head, section 2, section 3, 4.3.

I found no path by which 2.2 to 2.7 let a line count that should not, or hide a survivor. The serious findings are a check that cannot end, good lines lost, and a report to the user that gets lost.

"Tried" means small made-up records in the form of tests/mutation_part.py. I read them with D3's tests/mutation_records.py plus both prototype patches, on a list narrowed to 6 entries. The scripts are in $W/agents/audit-p2-h (`cd` there; `nice -n 10 python3 -B tN.py`).

## Findings, most serious first

**1. 2.4, the look: "A copy is replaced only by a record that begins with what the copy holds ... the copy stays and that is told." There is no way out of that state.**
- **Class:** throws good lines away and keeps the check from ending. Very sure of the reader's behaviour.
- **Cause:** tests/mutation_part.py never calls fsync. The kernel writes data back after 30 to 35 s (values read on this PC). A waiting look gathers often (every minute in the prototype).
- **Scenario:** a board loses power, and its record on disk is shorter than the copy in roughly every second case (my estimate). The --state form then appends other lines, so the record "begins otherwise" for good, and the look reads the old copy to the end.
- **Tried (t1.py), --state done and the open entry already killed by name:**
  - With the old copy: "no state after: write it before anything else", "TO RUN AGAIN BY NAME ... none", "names of the list without a line that counts: 1: 3", exit code 1.
  - With the machine's record in its place: nothing named, exit code 0.
- **Same trap:** an unreadable record is moved away on its machine and its line runs again under the same name.
- **The trials would not show it.** trials.md says that a false machine keeps its files whatever was not yet written. "One that is shorter than its copy and then grows" shows the rule, not what follows.
- **Words:** "... the copy stays and that is told. When the record on the machine has its state after, or its line has run again under the same name, whoever looks puts it in the place of the copy, by a command of its own. The old copy goes where tests/mutation_records.py does not get it, and the report of the check names it."

**2. 2.4, "When a machine is gone for good". The check cannot pass by this text.**
- **Class:** the check could never end. Very sure.
- **(a) The part that ran.** Its record "is left out of what tests/mutation_records.py gets to read", and its entries run by name. Runs by name hold nothing for the end of the check.
  - Tried (t2.py), all 6 entries killed: "hold not every entry: missing 3 to 4", exit code 1. With the copy of that part given to the reader: exit code 0.
- **(b) A last record with a failed control or a refused start,** which is typical of a dying disk. The PC has that record, so its line is not among "the lines ... whose record the PC does not have". And 2.4 sends such a part back to "the same machine".
  - Tried (t7.py) with a failed control: its 2 entries have no line that counts and are not named to run by name. Run again as a part on another board: exit code 0.
- **Words:** "... on their word these go by hand into the lists of the others: the lines of its list whose record the PC does not have, or shows no run that started its check, or a control that failed; and by name every entry of the part that ran when the machine was last heard of. The copy of that part's record is read with the others from then on, since it holds its entries for the end of the check. While the machine only does not answer, that part counts as one that runs."

**3. 2.4, the word: "holds for what was named when it was given". It also covers what nobody has seen.**
- **Class:** a report to the user can be lost. Sure.
- **Scenario:** this is the regular way after a SIGKILL to the group of a queue. Tried (t6.py):
  - The look tells only "no state after".
  - After the --state form two things are named: the part's own directory, and with a report "its state after differs from its state before".
  - The start needs the word for the directory. The same word covers the report, and the look "calls it dealt with from then on".
- **Words:** "The word holds for what the last look told of that machine. When anything else is named, also something that the --state form has brought since, the start starts nothing and tells it."

**4. 2.4: the word exists only with a start.**
- **Class:** stops good machines again and again. Sure.
- **Scenario:** a board writes "tests/mutation_part.py failed: OSError ..." and dies. It cannot be started, so every later look says "the other machines are to be stopped", also after the user has decided.
- **Words:** "For a machine that is gone, the word can be given without a start."

**5. 2.4: a refused line is named "until a later line has the same arguments".**
- **Class:** a missing run goes unseen. Sure.
- **Conflict:** plan line 223 rejected exactly this on 2026-12-15 ("comparing the arguments after `--` alone, with which a run with pytest-xdist 3.9.0 would clear a run with 3.8.0 that did not start").
- **Scenario:** a survivor gets two lines with the same words, one per environment. The 3.8.0 run is refused, and the 3.9.0 line clears its name.
- **Tried (t5.py):** tests/mutation_records.py names nothing for the refused run either. It says only under NOT CHECKED HERE that such lines are not checked.
- **Words:** "until a later line has the same environment and the same arguments".

**6. 2.4: "a line that does not count ... stop[s] nothing". A machine that works for nothing is not covered.**
- **Class:** hours of worthless runs, but no wrong verdict. Sure of the gap, not of how likely it is.
- **Scenario:** what else runs on board-1 lifts the load to 16. Every line is marked and the queue goes through all 13 parts. 2.7's "report that" is about the whole part before the check.
- **Words:** "When the lines of a machine do not count one after another, whoever looks stops that machine and reports it to the user."

**7. 4.3 does not list every changed rule, and its last bullet promises too much.**
- **Class:** the implementer would record it wrongly or ask. Sure.
- **Missing:**
  - Lines 217, 226 and 229: the long-run rule of 2.3 is a new reason to run again, and it changes when the exit code is 0 and so when the check has passed (line 197). Nothing says whether the user decided it.
  - Lines 209 and 231 (2026-12-12): the scheduler.py parts are "first on each", no longer before all others.
  - Line 235 (2026-12-14), "No other check or trial runs beside them": the false machines run parts at the same time on one PC.
- **Last bullet:** "where it slows a run down, the marks of the record and the rule of 2.3 show it" contradicts 2.3, which does not see less than twice as long.
- **Words:** "they show it only when the load reaches 16 or a run takes more than twice as long; less is not seen."

**8. 2.10: rules without a named trial.** The general clause covers 2.4, but the list for 2.3 reads as complete. Sure. Add:
- a machine that is gone, up to exit code 0, also with a failed control or a refusal as its last record;
- a record that lost lines after they were gathered, through --state, to its verdicts;
- a report that only the --state form brings, then a start with the word;
- the long-run rule beside a second machine with controls five times shorter (mixing up the machines would send back every entry of the boards), and with a next line of another verdict;
- a process of a check on one machine (2.3 names it, the cases do not);
- a refused 3.8.0 run followed by the same arguments with 3.9.0;
- a wrong second environment on the PC;
- a start that takes back a stop;
- two looks at once.

No trial is impossible. "A part that hangs" takes over 30 minutes on the PC and over 90 on a board unless the limit can be set.

**9. 2.10 and 3.1: trials asked for only in the block in force.**
- **Class:** easily missed. Sure.
- Its 4.2 adds cases to trials (v), (w) and (x). D3's helper has the points `cutoffwrite`, `afteralone` and `afterrefusal`. Its 4.3 adds three cases to plan line 263.
- Neither D3's plan nor the texts waiting in the implementer's checkout has them. "Every trial of plan section 6" therefore leaves them out, and 2.10 names only 3.7's line.
- **Words:** "so do the cases of 4.2 ((v), (w), (x)) and 4.3 (line 263) of the block in force, which stand in no document yet."

**10. 3.1 against 3.2.**
- **Class:** ambiguous. Sure.
- 3.1 asks for "... and 3.2" at each commit that changes only scripts. 3.2 says "On the last commit of 2.2 to 2.5".
- **Words:** "and, for the last of them, the second sentence of 3.2".

**11. 2.6: the run that leaves the bytecode is asked for in CHECK only.**
- **Class:** the figures come out a seventh too high. Sure.
- The whole part of 2.7, from which the figures of 3.4 come, runs in the other directory, so at about 570 s a run on a board instead of 495.
- **Words:** "in each of the two directories, before anything is measured there".

**12. 2.5: only the user is asked for quiet on the PC.**
- **Class:** marked lines or a stopped queue on the PC. Fairly sure.
- The part alone reaches 13.2 of 16, and plan line 232 still lets sessions "run single tests or files". A trial or an entry of another session makes the next part refuse.
- **Words:** "No session runs tests, trials or entries on the PC while its queue runs, only looks."

**13. Small ones**
- 2.5: "plan line 232 says so": D3's line does not; "is to say so".
- 2.4: say whether a hanging part, a refused line, an entry to run by name and a machine that does not answer also end the wait of a look.
- 2.4: what one session's look has told silences the waiting look of another session for up to 100 minutes: "whoever takes over looks once without waiting".
- 2.4: look at the lock before reading the record, or a part that ends in between reads as one without a state after.
- 2.4: SIGKILL to the script of a part alone frees the lock while its check goes on; a start then uses up the next line with a refusal.
- 2.4: a list left from an earlier check with the same split passes as this check's; let the list name the commit.
- 2.4: after the PC itself was down, "the clock of the PC" proves nothing; compare it with a board that answers.
- 2.1: only the file with the addresses must not lie below /tmp; say the same of the copies, the versions and the words given.
- 2.3 "The --state form clears nothing" against 2.4 "clears that at once": write "nothing of what a state shows".
- 2.6: the move to Python 3.15.3 "before the first commit of this part" is missing in 3.1.
- 3.4: say that the board trials made during the review run again when a script changes afterwards.
- 4.3, first bullet: "two hours later at most" is when the stop is given; the part that runs then still ends, up to 85 minutes on a board.

## Checked and found right
- **Reader:** both patches apply to D3. Clearing by machine, and a run between a cut-off and its --state form, work as 2.3 says (t3.py, t4.py). The patch does miss one directory written in two ways, as the text says.
- **Processes and locks:** /proc/locks shows the lock, and SIGTERM to the group reaches the check.
- **Numbers:** 107 = 68 + 3 x 13, about 19 to 20 hours, the times of 2.8, one long entry of 326, "a seventh", "a tenth".
- **Order of the parts:** 8 of the 107 parts hold an entry of scheduler.py, so two on each machine is possible.
- **References:** the plan lines and CLAUDE.md line 25. Of tests/mutation_part.py only text outside the code changed since 322bc21.
- **Load of a look:** the reader takes 1.3 s for the 29 records of the last check.

## Not done
- I ran no part, trial or suite and did not touch the boards.
- I could not check the release of Python 3.15.3 (no network), whether WSL goes on without a window, or the boards' kernel settings and git version.
- I did not judge section 1, 4.1 or 4.2.
