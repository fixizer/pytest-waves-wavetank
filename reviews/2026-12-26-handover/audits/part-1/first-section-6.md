Audit of section 6 (with 2.9, 7.4 to 7.6) of SPD/wavetank/blocks/bb9cd80-after-handover.txt, as it stood at 10:42.

SPD = $SP
DRV = SPD/wavetank/reviews/2026-12-26-handover/driver/mutation_machines.py
PLAN = SPD/review/docs/design/pytest-waves-architecture-plan.md

**Method.** I made four false machines on this PC: one CHECK path, bound per machine in a mount namespace, and a program in the place of ssh. They ran the reader with both patches and a stand-in for tests/mutation_part.py that writes records of form 4. Nothing of the real check ran. The setup is reusable for 6.10: SPD/agents/audit-b/h (lib.sh, fakessh, seed/).

**In short.** The split and the per-machine reading hold.
- The prototype does not do what 6.4 asks in findings 1, 4 and 5.
- Part of a decided rule goes without a word (2).
- Point 15 has no answer (3).

## Findings, heaviest first

**1. One finding stops all four machines** (6.4; DRV 370-371). Certain.
- 6.4 says that a finding "without one" holds that machine only. The prototype ends with exit code 3 at the first finding of any machine.
- Trial with 12 parts: board-1's first part ended with exit code 4. Eight seconds later nothing ran anywhere, and 8 parts had not been given out.
- The block does not say how the script is kept running. A background command ends after two hours at most, and a detached one wakes nobody. After a restart of the PC (it went down on 2026-12-25) the boards idle. FILE must not lie in /tmp.
- Fix: go on with the machines that are not held. Let a second command wait for the next finding and end with it. Say who starts both, also after a restart.

**2. Marked lines and survivors are told nowhere until the end** (6.4, 6.7, 6.9; DRV 335-349). Certain.
- Trial: every line of the PC was marked for load. The log had no word of it, nothing halted, and both "to be dealt with" lists said "none". Only the last reading named the entries. The reader puts a SURVIVED line into neither list either.
- PLAN 221 (user's decision of 2026-12-14) has these lines looked at after each part. 6.9 names line 221, but not that this part of it goes.
- The PC gets about 65 of the 107 parts and has little room. 13.2 is the last and highest sample of the second of two runs in a row (11.87, then 13.15; SPD/rev/quiet/load-8-*.txt).
- Beside other work the suite with -n 8 showed 14.85 to 31.81, and 23.1 to 39.5 in five of five rounds (SPD/wavetank/reviews/2026-12-25-use-of-the-pc/notes.md).
- On the old machine, now board-1, 30 of 158 entries were killed only in marked runs (worker-report-handover-bb9cd80.md:37).
- Fix: after each part, tell how many lines count and name the rest. Run one whole part on the quiet PC before the limit is settled.

**3. Point 15, work of Windows, is not answered**, though 2.9 says that section 6 has the rest. The gap is certain; how often a verdict would change is a doubt.
- Load, steal and pressure do not show work of Windows. 16 busy threads of Windows make a computation take 1.8 times as long, 32 five to six times (worker report, line 377).
- PLAN 217 rests on the record showing load. On the PC it cannot. The second look helps, but proves nothing here.
- Fix: every record has "this run: N s" (94 to 107 s on the quiet PC), so look at runs that took much longer. /root/pytest-waves-check/r6/wsl/hostwatch.py exists as well. PLAN 232 should say: leave the PC alone, no sleep, no updates.

**4. "No part runs twice and none is left out" does not hold** (6.4). The first three are certain; how often is a doubt.
- An empty given/PART (killed at DRV 282-283) belongs to nobody. Every start says "nothing runs, and 1 parts are left".
- An empty PART.start (DRV 130-136) counts as ended. The script then says "every part has ended", with entries missing.
- If given/ files are lost in a crash of the PC, a part that ran on board-1 was started again on the PC, and other parts were booked to the wrong board. Removing the halt files changed nothing.
- Nothing is fsynced, so after a crash a new file can be empty for some seconds back.
- Fix: write to a temporary name, fsync, rename. Treat an empty file as not given. Before giving anything out, read from every machine which parts it has.

**5. A machine is compared once, and sometimes never** (6.4; DRV 280-281, 303-306). Certain.
- A clone left at another commit between two parts ran on with both lists at "none", and was named only at the end.
- With parts/ left from an earlier trial, the comparison was skipped and a part ran at the wrong commit. The trials of 6.10 leave exactly that.
- The first machine has nothing to compare with. With other versions on the PC, the PC started its part, all three boards were held, and versions.txt kept the wrong list after the PC was put right.
- Fix: compare commit, tree and versions before every part, and all four machines before the first. Give the trials a directory of their own.

**6. The --state form can be written on the wrong machine** (6.4, last bullet; DRV 236-242). Certain.
- The path is the same everywhere, and the PC holds copies. The command from the halt text ran on the PC with exit code 0, and the reader then said "none" there. The record on the board stayed without its state.
- Fix: let the script write it on the right machine, and keep the copies elsewhere.

**7. States that the script cannot leave, or explains wrongly.** Certain.
- Full disk on a board: PART.exit is empty, and `int('')` fails at every look, also after space was made. The part's exit code 3, which should stop all machines, is lost.
- A refusal before the record is opened (tests/mutation_part.py 515-525, wrong cores): all machines halt with "the records cannot be read". The reason stands only in parts/PART.out on the board.
- A machine that never answers again: one log line, then the script runs for ever.
- With the two-hour limit gone, nothing tells of a part that hangs.

**8. The clock** (6.4; DRV 278). Certain, but for how often.
- "Within 2 seconds" does not say of which clock. The prototype takes the PC's and never questions it. With the PC an hour off, all boards were held and the PC took all 12 parts.
- One answer that came three seconds late held a board whose clock was right.
- Fix: take the time before and after the answer, and compare all machines with each other.

**9. A hold made by hand swallows a finding** (DRV 249-250, 394). Certain.
- With halt-board-1 made by hand, a part that ended with exit code 4 was never announced, and the script ended with 0.
- It also ends with 0 while the last reading still lists things to deal with.

**10. 6.2 is not true for one rule.** Certain.
- A part that did not start on a board and then ran to its end on the PC stays named "it did not start its check". `Run.key` (tests/mutation_records.py 502-506) still holds --cores and --workers.
- PLAN 223 records that comparison as the user's decision of 2026-12-15, so changing it needs one. 6.9 does not list line 223.

**11. "Made by hand" cannot be followed** (6.4, last bullet; 6.5). Certain.
- Missing: how to hold a machine, which machine to use, how to start detached, and which time limit applies. PLAN 218 also wants a record of its own for a run again.
- Every refused start uses up a part: three halt files removed without removing the stray directory gave three parts that never ran.
- A second line under the rule of the five tests, or lines that differ between two machines, show in no per-machine reading.
- The run of the five tests (PLAN 216) is missing from the list.
- Fix: commands of the script for these, and a reading over all copies after each part.

**12. The script's own failures end with exit code 1**, which its docstring gives to the reader's result. Certain.
- Tried: a login text on the output, a full disk of the PC, a FILE with a wrong or missing key (documented as 2), and the script's file gone from the checkout (DRV 214 reads it anew for each command).

**13. The address of a board gets into log.txt** (DRV 218-220), against 6.1. Certain. The trial "a machine that does not answer" writes exactly the line that would be quoted in the documents.

**14. 6.10.** Certain.
- PLAN trial (h) expects `--cores 9` to be refused. Core 9 exists on the PC.
- The first case of trial (b), the time limit of the environment, no longer fits a part.
- 7.4 lets trials start before the review, while 6.10 wants them on the last commit. Say whether they repeat.
- The narrowed commit must be one commit copied to all machines, or the script refuses it.
- Missing trials:
  - a finding on one machine while others have parts left
  - exit code 3 or "with a report", and going on afterwards
  - marked and surviving lines
  - a full disk on a board and on the PC
  - a restart of a board and of the PC
  - the PC's own clock
  - a refusal without a record
  - a hold made by hand
  - leftovers in parts/, and a changed clone
  - a part that runs again elsewhere with other cores
  - one real part on both kinds of machine, to compare verdicts, failing tests and times

**15. 6.9's list lacks PLAN lines:**
- 219: "in any record given", the very rule that 6.3 changes
- 194, 201, 202 (the work stops), 216, 223 and 227 (one wall clock)
- the docstrings: mutation_part.py 141-143, mutation_check.py 34-35, mutation_records.py, part_trials.py 30

**16. Smaller** (certain)
- 6.1: only two of the boards run from an SD card (notes.md).
- 6.2 and 6.10: with the prototype `narrow` does not change, only its docstring.
- 6.6: CHECK cannot lie below /root/pytest-waves-check, as the last one did. On board-1 that is the backup.
- 6.7: --workers stands after `--`; --cores and --nice stand before it.
- 6.3: what the last part of a machine leaves is cleared by no --state form, only by another part there.
- records-by-machine.patch takes a relative and a full path of one directory for two machines.
- `--stop` beside a running script: a machine between two parts got the next one a second later.
- A connection that hangs delays all machines by up to 120 s a round.
- A record renamed on a board makes the last reading fail ("stands twice").
- The records come to about 4.5 MB, not 2 (PLAN 234).
- 7.5: 6.5 of the block in force has no "entries by name"; they are in its 6.2.

## Checked and found right
- **Network:** the answers of start, read, look and records were each lost for a while. No part ran twice or was left out.
- **Stops and versions:** exit code 3 stops all machines. Another pip list on a board is found before its first part.
- **--workers:** the check and the reader read 12 command lines alike. By `_judge`, the verdict does not depend on the number of workers.
- **Reader:** with both patches it gives the same output on the records of the last full check, in 0.2 s.
- **States and stops:** a state sees neither the script nor ssh. SIGTERM to the group reaches the part's processes.
- **6.6:** in a small project with a fixture like H1's repair, one run still left bytecode for all 18 modules of pytest-xdist. `__pycache__` keeps the tree clean.
- **6.8:** its numbers agree with the logs. I reckon 21 to 24 hours.
- **References:** the other plan lines and block items that I looked up say what the draft says.

## Not reached
- The real boards, -n 8 through the real command, and a real crash or full card.
- The trials `ways` and `elsewhere` with the new option.
- The other sections of the draft.

