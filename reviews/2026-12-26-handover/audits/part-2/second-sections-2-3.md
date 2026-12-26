# The audit of sections 2, 3 and 4.3 of the form of 16:00 (2026-12-26)

## What became of the findings

| | What became of it |
| --- | --- |
| 1 | Taken in: 2.4, third point (how far the word reaches) and the look (what is dealt with asks for no stop; an entry without a verdict stops nothing). |
| 2 | Taken in: 2.3. |
| 3 | Taken in: 2.4, the look, with the two times. |
| 4 | Taken in: 2.4, the wait and the look (the lists are gathered). |
| 5 | Taken in: 4.3 (lines 201, 209, 211, 213, 214, 232, and the sentence on line 210), 2.7. Not as a change of line 195: 9 entries take about 85 minutes on a board, so its "at most about 90 minutes" stays, and it asks itself to count the parts anew (2.5). |
| 6 | Taken in: 2.5. |
| 7a | Taken in: 2.4, third point and the look. |
| 7b | Taken in: 2.4, the look. |
| 7c | Taken in: 2.4, the look. |
| 7d | Taken in: 2.4, the wait. |
| 7e | Taken in: 2.4, the comparison. |
| 7f | Taken in: 2.2. |
| 7g | Taken in: 3.1 and 3.4. |
| 7h | Taken in: 3.1. |
| 7i | Taken in: 2.9. |
| 7j | Taken in: 2.10. |
| 7k | Taken in: `../../machines/trials.md`. |
| The second look is overestimated | Taken in: 2.5 and 2.8, and `../../notes.md`. |

## The report

Audit of $W/rev/part2-new.txt as of 16:00:06: head, 2.1 to 2.10, 3.1 to 3.5, 4.3. I did not read part2-draft.txt (changed 16:08) or any audits folder.

I found nothing that is certainly blocking; finding 1 comes nearest. "Tried" means small records that I generated in the form of tests/mutation_part.py. I read them with D3's tests/mutation_records.py with both patches applied. To repeat, in $W/agents/audit-p2-e/t: `s*.py` makes the records, `./rd.sh NAME` reads them.

# FINDINGS

## 1. SERIOUS: 2.4 (line 49), "When something is to be reported to the user, the look says so and that the other machines are to be stopped, which whoever looks does at once"

- **It has no end.** Line 45 says that a report stays named "to the end of the check".
  - Tried (`report2`): a line "tests/mutation_part.py failed" in a part of board-1, then two whole parts of board-1 and three of the PC. It still stands under "with a report to the user", with exit code 0.
  - So every look after the user's decision asks for the stop again, and a worker who obeys stops the check at each look. trials.md calls this a fault of the prototype; the block does not say what should happen instead.
- **It does not say which reports.** Plan line 227 also "reports to the user" an entry without a verdict, which stops nothing today.
  - Tried (`differ`): an entry that survived on board-1 and was killed by name on the PC gives "REPORTED, no verdict, decided by the user". That stands outside the list of what is to be dealt with, and only the reading over all machines shows it. By the block's words it stops all four machines.
- **It does not say how long the word holds.** Line 44 stops a machine before each part while something is named. By the letter, a machine with a report needs the word after every part. The prototype does it right (`known`).

Sure.

Words: "When the reading over all records names something under 'with a report to the user' in what is to be dealt with (an entry reported without a verdict is not meant and stops nothing), the look says so and that the other machines are to be stopped; whoever looks does that at once, by a command of its own (4.3). What has been dealt with is written down on the PC by the text that names it. From then on the look calls it dealt with, asks for no stop and does not answer early for it. On a machine the word holds for what was named when it was given, as long as that stays named; anything else named stops the machine again. The word is given for one machine at a time."

## 2. SERIOUS (rare): 2.3 (line 39), the new rule for long runs

- **"The shortest control run of its machine" takes in a control that FAILED**, which also has a "this run" line. Tried (`ctl`): a control that failed after 12 s, its part run again, two more parts. By the words, all three entries of 114 s are long; with passed controls only, none is.
- **It does not say that a second long line ends it.** On the real records of 322bc21 the rule names one entry of 326: "run taken for one that ends as soon as one worker is shutting down", 1045 s against a shortest control of 395 s. That entry is long by itself (plan line 195), so its second line meets the rule again.
- **Every entry with a line "not again" is named**, since the whole suite then runs once more without -n: 519 s against 94 s on the PC (REVIEW/notes.md).
- **"What it does not see" is incomplete.** An entry under which more than a tenth of the tests fail is never named: 16 of the 326.

Sure of all four.

Words: "an entry whose run took more than twice as long as the shortest run of a control of its machine that reported every test as passed, although at most a tenth of the tests failed under it and no line 'not again' belongs to it. Its line goes on counting. The rule sends an entry back once: its next line that counts ends it, however long that run took. What it does not see: work that makes the run less than twice as long, and an entry under which more than a tenth of the tests fail."

## 3. SERIOUS (rare): 2.4 (line 48), "a part that has written none for twice the longest run of that machine is named"

- **It names healthy parts.** A "not again" entry writes nothing for more than 94 + 519 s on the PC, where twice the longest run is about 230 s. On a board it is about 1800 s against 1200 s. The board figure is my estimate, from 346 s and 132 s of the old suite.
- **Nothing says what to do with a named part.** Before the first run has ended there is no longest run either.

Sure of the PC figures.

Words: "a part whose check has written no line for 30 minutes on the PC or 90 on a board is named. Whoever looks then sees what its processes do before ending it by the SIGTERM. Its entry runs by name; when it hangs again, that is reported to the user."

## 4. SERIOUS (rare): 2.4 (line 50), a machine gone for good: "its lines without a record go by hand into the lists of the others"

- **The part that ran when it went is forgotten** if a look has copied its record. Tried (`gone`): the reader names "no state after" for ever, and only the entry without a line to run again.
  - After that one ran by name, "to run again" is none, one name is left without a line that counts, and the exit code is 1.
  - It becomes 0 only when every entry of that part has run elsewhere.
- **The further lines of its list lie only on the machine that is gone.**

Sure.

Words: "... its lines whose record the PC does not have go by hand into the lists of the others, and every entry of the part that ran when it went, by name or as `-again`, since its record can get no state after. So the look gathers the lists as well."

## 5. SERIOUS by your definition (a user's decision changed without a word), no harm to the check: 4.3

- **Plan line 195 is missing**: "in parts of at most about 90 minutes" (the user, 2026-12-08) and the 29 parts (2026-12-12). 2.5 replaces both. 3.4 of the block in force still asks for "each part within about 90 minutes", and 2.5 does not say that it takes its place.
- **The cores are missing.** 2.7 calls them the user's decision, taking the place of one of 2026-12-12. Neither 4.3 nor 2.9 of the first part has them, so their rejected alternatives stand nowhere.
- **The date of line 201 is wrong**: it stands under the decision of 2026-12-12. Only line 211 is of 2026-12-14.
- **"Nothing else of that line changes" (line 210) is not true.** 2.6 adds the run of the suite, the compiled library and another Python path on the boards.
- **Lines 213 and 214 belong beside 219 and 225.** "Before anything else is done" and "removed before the next part starts" now go by the machine.
- **Line 232 (confirmed 2026-12-14)**, nothing else heavy on the machine, is not promised for board-1.

Sure.

Words: "Line 195 (2026-12-08, 2026-12-12): parts of about 9 entries, however long they take, in place of at most about 90 minutes. Lines 209 and 211 (2026-12-12): the cores of 2.7; rejected: ... Line 201 (2026-12-12) and line 211 (2026-12-14): ..."

## 6. SERIOUS if it is so, which I could not try: 2.4 "Nothing of it depends on ... a session", and 2.5

On the PC the queue lives only as long as WSL does. A process that I detached hangs below PID 1, which is systemd here. As far as I know, systemd services do not keep WSL running once the last window is closed; for a detached process I do not know.

Words for 2.5: "... and to leave a WSL window open until the end (whether WSL goes on without one has not been tried)."

## 7. SMALL

- **a. 2.4, "its lock".** After SIGKILL to the queue alone the part runs on (trials.md, `alone`) and the queue's lock is gone. The look then names the running part as without a state after, and its --state command is refused.
  - Words: "told by the lock on its record, which tests/mutation_part.py holds until it ends, also without its queue (/proc/locks shows it without taking it). The record of a part that runs is left out of what the look reads."
  - Only trials.md says the second sentence so far. I tried /proc/locks.
- **b. 2.4, "A run whose record exists is not started again".** A refused start leaves a record. Tried (`refused`): "to be dealt with" none, "to run again" none, only "missing 4" over all records.
  - Words: "The look names every line of a list whose record holds no run that started its check, until a later line has the same arguments."
- **c. 2.4, "shorter than the copy".** After a power loss a record can lose lines and then grow by the --state form. Then the longer record replaces a copy that held the lost lines. This is by reasoning, not tried.
  - Words: "replaced only when it begins with what the copy holds; otherwise both are kept and told."
- **d. 2.4, the look that waits.** A background command gets 30 minutes unless more is asked for (plan line 211, in the sentence that 4.3 takes out). Add: "started with a limit of two hours".
- **e. 2.4, the comparison.** The environment with 3.8.0 is first used after about 20 hours, and nothing compares it before. Add: "on the PC also the second environment: the same `pip list` but for pytest-xdist 3.8.0".
- **f. 2.2, "prototype.patch does this".** It changes only tests/mutation_check.py and tests/mutation_records.py. `narrow` still says "with four workers" (docs/design/part_trials.py:30). It does work with the option.
- **g. 3.1 and 3.4 both ask for the decisions in plan section 6.** 2.9 would describe the machines before 7.5, which it changes, stands there.
  - Words for 3.1: "With 2.9 go 7.5 and 7.6 of the block in force, 2.7 and 2.9 of the first part, and 4.3; 3.4 adds the figures and the trials."
- **h. 3.1, "For each commit 5.2 of the first part holds".** 5.2 knows commits that change src/, a test or the list, and commits of documents alone. 2.2 to 2.4 change only scripts.
  - Add: "for a commit that changes only scripts of the check: the document scripts, tests/mutation_list.py, the suite once with -n, and the trials of 3.2."
- **i. 2.9 leaves out plan line 203.** Its reason ("would be cut again at the same entry if the part is too long") goes with the limit.
- **j. 2.10 names no trial for these rules** (its "each rule ... among them" covers those of 2.4):
  - a part that hangs
  - a wrong file with the machines
  - records that cannot be read, on a machine and in the look (an empty and a cut one are read)
  - a clone that changes between two parts
  - a record shorter than its copy
  - a machine gone for good
  - something new named after the word
  - a value that `--workers` refuses
- **k. The list at the end of trials.md.** Its 14 points are right by the code. Missing:
  - The file is not checked as a whole. Tried: board-2 without `workers` ends in a KeyError after pc and board-1 were started.
  - One wrong machine keeps all named ones from a later start (tried).
  - A start also compares a machine whose queue runs, and does not take back the stop when something differs.
  - The two entries with 3.8.0 are not in the PC's list.
  - Unreadable records share exit code 3 with "something is to be done".
  - The lists are not gathered.

# CHECKED AND RIGHT

- **The patches.** Both apply to D3, alone and together. A small check of four machines reads with exit code 0, and `--workers` is taken for no word.
- **What a state shows.** D3 hides a directory, a stray file or an unclean tree of one machine behind a state of another, and falsely reports a PC run before a board's --state form. The patch does neither. It takes one directory written in two ways for two machines, as 2.3 says.
- **The reader.** I found nothing else in it that several machines break beyond 2.3, 2.4 and finding 4.
- **The figures for the new rule** are in the records. "tests failed: N" counts those that failed again. None of the 18 entries of the rehearsal is named.
- **The numbers.** 960 entries in 107 parts are 8 or 9 each. By the times of 2.8, 65 parts take about 20 h and 14 take 21 h; with a new environment's times, 22 and 24 h. About 5 MB is right. The second look looks overestimated: in the rehearsal 60 failing tests took 592 s against a control of 577 s, so the check may end earlier, with the same balance.
- **2.6.** The boards' Python already has its library compiled, so nothing should be written there. The PC has 3.15.2 too. The check's copies leave out `__pycache__`, so that bytecode cannot reach them.
- **SIGTERM to the group** reaches every process but the commands of a state, which end by themselves or with the script.
- **References.** The code of tests/mutation_part.py is unchanged since 322bc21. The plan lines that 2.4 to 2.10 cite, the other dates of 4.3 and the references of section 3 fit their content.

# NOT CHECKED

- Any real part or board.
- The false machines, since their folder has no README.
- WSL when its last window closes.
- Whether the seconds of trials (d), (e) and (s) fit both the PC and a board.
- The final number of entries.
- Section 1, 4.1 and 4.2.
