# The fourth audit of sections 2 and 3 and of 4.3 (2026-12-26)

## What became of the findings

| | What became of it |
| --- | --- |
| 1 | Taken in with the auditor's words: 2.4, the look, and 2.10. The same report for such a line in the copy of a machine that is gone for good. |
| 2 | Taken in: 2.4 and 2.10. |
| 3 | Taken in: 2.4, the wait, and a trial in 2.10. |
| 4 | The user was asked the same day, for these three and for the stop of a machine most of whose lines are marked, and decided all four as recommended: 4.3. |
| Small | All taken in (2.4, 2.10). What the user was not asked about a check in which each machine asks the others: said so in 4.3. |

## The report

Audit of sections 2 and 3 and item 4.3 of part2-final-2.txt, for what changed against part2-final.txt. The findings hold for part2-final-3.txt as well: in my share only 2.8 differs there.

There are four findings and some small ones. Only the first can let a wrong result pass, and that rarely. "Tried" means that I read records with D3's reader plus your two patches (records-by-machine.patch and workers-option/prototype.patch). The scripts are in $W/agents/audit-p2-j.

**1. 2.4, the look: "So when the record on the machine has its state after, or its line has run again under the same name, whoever looks puts it in the place of the copy ..."**

The rule has no condition. It also takes a complete copy out of the reading, and a survivor that only the copy has. The check then passes where plan lines 200 and 218 (the user, 2026-12-14) want the entry reported because its lines differ.
- **Survivor lost (tried, a1.py):**
  - A board writes SURVIVED for entry 4, a look copies the line, and the board loses its power before the line is on its disk.
  - Then come --state, the board's record in the place of the copy, and entry 4 by name, killed. The result is exit code 0 with nothing reported.
  - With the line kept, it is "REPORTED, no verdict", exit code 1.
- **Complete copy replaced (tried, a2.py and a3.py):** the result is the same when the part had ended and the board lost the end of the record. It is also the same when the record is gone and the queue starts that line again by itself.
- **How likely:** it needs a power loss within about half a minute of such a line, or a record that is gone. The prototype's waiting look copies every minute, so the copy can well be ahead of the disk.
- "The report of the check names it" names the file, not the survivor.
- The shortened record cannot be read beside the complete copy: exit code 2, "it stands twice" (a4.py, a real record of the rehearsal). The record of a line that ran again can.

How sure: very.

Words: "A copy that has its state after stays; when its line has run again, the new record is read beside it under a name of its own. Otherwise, when the record on the machine has its state after, or its line has run again under the same name, whoever looks puts it in the place of the copy, by a command of its own; the old copy goes where tests/mutation_records.py does not get it, the report of the check names it, and a line SURVIVED, BROKEN or STALE that only it has is reported to the user."

In 2.10, after "over its --state form to its verdicts": ", with a survivor among them, and once when the copy was complete". After "one that is gone from its machine": ", until its line has run again".

**2. 2.4, the look: "when more than half of the lines of a part do not count"; 2.10: "a part most of whose lines do not count"**

This can be read in two ways, and one is wrong. The reader says "does not count" of every line of a part that was cut off, until its --state form. It also says it of every line of the two runs with pytest-xdist 3.8.0 at the end of the PC's list (tried, b1.py). Built on those words, the look asks for a stop and a report to the user after a restart and for those two runs. 4.3 says "for its marked lines".

How sure: sure.

Words: "when more than half of the lines of a part are marked "DOES NOT COUNT""; in 2.10 "a part most of whose lines are marked".

**3. 2.4, the end of the wait: "For such a machine the word that something has been dealt with can be given without a start."**

This holds only for a machine that is gone for good. Scenario:
- board-2 has a report to the user, say "tests/mutation_part.py failed" from its SD card. The user lets the others go on and will see to board-2 tomorrow.
- The others start, since nothing is named on them.
- The next look still names board-2's report, and no word was given because board-2 was not started. So it says again that the others are to be stopped, "which whoever looks does at once".

This loses hours but gives no wrong result.

How sure: sure from the text, not tried.

Words, in place of that sentence: "The word can be given without a start too: for such a machine for all that is named, for any other for what is reported to the user."

**4. 4.3, last paragraph: "Three more points of plan section 6 are not the user's decision but the reviewer's reading of it"**

Each of the three changes something that the plan records as the user's:
- **Line 209:** "Decided on 2026-12-12: ... the parts with the entries of `scheduler.py` first". Now it is "not before all others".
- **Line 197,** under "What a full check is (the user's decision of 2026-12-12 ...)": the rule for a long run adds a condition to "passed", since exit code 0 needs that no entry is to run again.
- **Line 232:** 4.3 itself calls it "confirmed on 2026-12-14", and it becomes stricter.

As worded, the implementer writes into the plan that these are not the user's. Also, the stop of a machine for its marked lines is your rule (outcomes-2h.md, 6). It stands unmarked in the bullet on lines 221 and 230, among the user's decisions.

How sure: the quotations are certain. Whether to ask or to tell the user is yours to choose; CLAUDE.md has "contradicting a settled rule is not done this way: stop and ask".

Words: "Four more changes to what the user decided or confirmed are the reviewer's, and the user is asked about them with this block: the parts with an entry of scheduler.py come first on each machine and not before all others (lines 209, of 2026-12-12, and 231); the rule of 2.3 for a long run is one more reason to run an entry again (lines 197, of 2026-12-12, 217, 226 and 229); no session runs a test on the PC while its queue runs (line 232 allows single ones); and whoever looks stops a machine for its marked lines (2.4)."

Less sure, in unchanged text: "Rejected: ...; and that each machine asks the others before every part". Your third question (questions-2.md) offered only a look before every part as the other option, so this second alternative seems to be the reviewer's.

**5. Small ones, all in 2.4 but the last**
- **Gone for good, "every entry of the part that ran when it was last heard of":** this misses a part that had been cut off earlier and never got its state after. The reader names only its entries without a line; the others show only as "without a line that counts" (tried, c2.py). Words: "every entry of a part whose copy has no state after".
- **Same sentence, "or a control that failed":** this also takes a part that has already run again there. Words: add "and has not run again since".
- **"looked up before the record is read":** a part that starts after the look-up, but before the files are listed, reads as one without a state after. It is a false alarm only, since the --state form is refused while the part holds its lock. Words: "the records are listed, then the locks looked up, then the records read".
- **"It names every line of a list whose record holds no run that started its check":** this is also true of a part during its state before, so a waiting look can answer for nothing. Words: add "but the one that runs".
- **2.10:** three rules are covered only by "each rule of 2.4 gets a trial" and are not named:
  - SIGKILL to the script of a part alone, then a start while its check goes on;
  - the PC's own clock off after the PC was down, compared with a board;
  - the word without a start.

**No error of the text, but of the same kind as finding 1:** a survivor in the copy of a machine gone for good does not count, since it has no state after. Killed by name later, it gives exit code 0 without a report (tried, c1.py). That is plan line 219 as decided.

**Checked and found right**
- All changed line numbers and quotations of the plan fit.
- Both patches apply to D3. A plain check in three parts on three machines gives exit code 0 with them.
- The --state form clears nothing of what a state shows, and it goes on from the shorter record. No script forces a record onto the disk.
- /proc/locks shows the lock of a record on the PC's file system.
- The course SIGKILL, look, --state, refused start, look, word, start has no dead end.
- The lines given to others for a machine gone for good can reach exit code 0.
- A run refused with 3.8.0 is not cleared by one with 3.9.0.
- The new sentences of 2.5, 2.6, 3.1, 3.2 and 3.4 agree with each other, with 4.3 and with 5.2 of the first part.
- The cases of 4.2 and 4.3 of the block in force stand in no document yet, as 2.10 says.
- No trial of 2.10 is impossible as described.

**Not done**
- I ran no part, trial or suite and used no board.
- I had no network, so the release of Python 3.15.3 is not checked.
- Section 1, 4.1 and 4.2 are not judged.
- I searched the open items only for the points of 4.3.

I changed nothing outside my own folder, and nothing of mine is running.
