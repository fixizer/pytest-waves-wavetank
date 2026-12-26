# The fifth audit of sections 2 and 3 and of 4.3 (2026-12-26)

## What became of the findings

| | What became of it |
| --- | --- |
| 1 | Taken in with the auditor's words: 2.4, the look, 2.10 and 4.3. |
| 2 | Taken in with the auditor's words: 2.4, the copies and the machine that is gone for good. |
| 3 | Taken in with the auditor's words: 2.4, the wait and the look. |
| 4 | Taken in: the two exceptions of the rule for a long run are named as the reviewer's (the user is told), and so are the dates, line 221 and the pointers to 4.3. That every mark counts and not only those of the load: the user is told. |
| Small | All taken in (2.4). |
| Beside the text | The note in the memory of the project now says what the user decided. The four decisions stand at the end of `../../points.md`. |

## The report

Second reading of sections 2, 3 and 4.3 in part2-final-4.txt. The current draft differs from it only in line 7, which is not my share.

**Short answers**
1. All findings of my first report are closed. I found no contradiction with the first part, and no new way for a wrong result to pass if the script does what 2.4 says (but see findings 2 and 3).
2. The new end of 4.3 is what the user decided, with the right lines, but for two details (finding 4). Nothing in sections 2 and 4 calls one of the four the reviewer's.
3. The worker can build and try it. Three places can be built in two ways (findings 1 to 3).

"Tried" means the scripts in $W/agents/audit-p2-j.

**1. 2.4, the look: "when more than half of the lines of a part are marked "DOES NOT COUNT""**

Two things are left open. Built literally, both stop a machine for nothing (tried, f1.py).
- **Which lines:** while a part runs and its first entry is marked, that is 1 of 1. One spike of load then stops the machine and goes to the user. A run by name with one entry does the same. The question to the user said "more than half of the results of a part".
- **Until when:** the marks stay in the record. After the user has answered and the machine runs again, every later look says once more that it is to be stopped. tests/mutation_records.py names nothing here, so no start asks for a word that could end it.

It costs hours, but gives no wrong result. How sure: sure of both. Marks are rare: none in the 358 runs of the check of 322bc21.

Words: "And it says when more than half of the entries of a part (a run by name is none) have a line marked "DOES NOT COUNT", unless the machine was started again since: then whoever looks stops ..." (the rest as it is).

In 2.10, for "a part most of whose lines are marked": "a part whose first entry alone is marked, and one most of whose entries are, then a start and a look".

**2. 2.4, the copies: it is open whether the script or a hand does it**

The passages are "the new record is read beside it", "a line SURVIVED, BROKEN or STALE that only it has is reported to the user", and the same for a machine that is gone for good. A step by hand can be forgotten, and then the hole of my first finding is open again:
- After the exchange of the copies, what a look prints has no trace of the survivor (tried, a1.py).
- For a machine that is gone, the trace ends with the run by name (tried, e1.py and c1.py).

How sure: sure that both readings are possible; the case is rare.

Words: "In that case a copy that has its state after stays; when its line has run again, the look reads the new record beside it under a name of its own. Otherwise, when the record on the machine has its state after, or its line has run again under the same name, whoever looks puts it in the place of the copy, by a command of its own, which tells every line SURVIVED, BROKEN or STALE that only the old copy has: these are reported to the user, since nothing else would show them. The old copy goes where tests/mutation_records.py does not get it, and the report of the check names it."

For the machine that is gone: "..., and the look tells a line SURVIVED, BROKEN or STALE in it, which is reported to the user, since it does not count."

"In that case" closes a second reading: a script that never replaces a complete copy would miss what is appended to that record later.

**3. 2.4, the end of the wait: "The word ... can be given without a start too: ... for any other for what is reported to the user."**

These were my words, and they are too wide.
- **Who gives it:** plan line 202 stops the work "until the cause is found". As it stands, a session can report, give the word itself and let the others go on.
- **What it does:** "holds for what the last look told of that machine, as long as that stays named" can mean that a later start of that machine needs no new word. In the prototype, a start without names starts all machines. So board-2 would run again although the user wanted to see to it first.
- **A leftover:** the third sub-point of the look still says "What the word of a start was given for".

How sure: sure of the words, fairly sure that they would mislead. From reading, not tried.

Words: "The word can be given without a start too: for such a machine for all that is named; for any other, when the user says so, for what is reported to the user. Only the look goes by such a word: a start of that machine still needs one." And: "What a word was given for, the look calls dealt with ..."

**4. 4.3: two details that go beyond the question**

I read the question and the answer in the session's transcript (answered 21:01 KST: all four, as recommended).
- **Long runs:** the question named no exception. 2.3 has two: more than a tenth of the tests failing, and a line "not again". They are needed, but the plan would record them as the user's. Words: "... runs once more by name (2.3; its two exceptions are the reviewer's), since ..." Tell the user.
- **Marks:** the question said "because of load"; the text takes every mark. That is stricter and in the same sense, so a word to the user is enough.
- **Dates and lines,** which the other bullets have:
  - "Line 209 (2026-12-12) and line 231 (confirmed on 2026-12-14)"
  - "Lines 197 (2026-12-12), 217 (confirmed on 2026-12-14), 226 and 229 (2026-12-14 to 2026-12-16)"
  - "Line 221 (2026-12-14): when more than half ..."
- **The head of the text** says "that what is not called the user's decision is the reviewer's". Three places in section 2 do not point to 4.3. Add "(4.3)" after "reports it to the user" in 2.4 (the marks), and after "first on each" and "it only looks" in 2.5.

How sure: sure.

**5. Small ones**
- **2.4, "every entry of a part whose copy has no state after":** this also fits a refused start, whose record never has one and whose line goes to another machine anyway. It would run twice. Words: "every entry of any other part whose copy has no state after".
- **2.4, "While one runs whose queue is gone":** "one" now follows a sentence about records. Words: "While a part runs whose queue is gone".
- **2.4, "and after 30 minutes when no limit is given with it" (unchanged text):** this reads as a default of the script or as a property of a background command. Words: "and after 100 minutes at the latest: a background command of an agent ends after two hours at most, and after 30 minutes unless the agent gives it a limit, so it gives one".
- **2.4, the old copy:** plan line 234 has every record committed, and the disk is not kept. The text does not say whether the old copy is committed. Words: "and is committed outside of the directories of the machines".

**Beside the text**
- The project memory note side-work-during-a-full-check.md still allows side work on processors 0 to 5 of the PC during a check. That contradicts the new decision.
- The list "Later the same day" at the end of points.md lacks the four decisions.

**Checked and found right**
- **First finding under the new rule:** the complete copy stays, or both records are read. The survivor is then "REPORTED, no verdict", exit code 1 (a2.py and a3.py, run again).
- **The end of 4.3:** lines 197, 209, 217, 226, 229, 231 and 232 with its quotation. "Rejected: these rules as they were" is the option that was not chosen. The parenthesis on machines that ask each other fits the earlier question.
- **The rules for copies:** I played them through for each pair of copy and record. There is no dead end in a case that can be expected, and no line is lost but for finding 2.
- **"First on each machine" can be done:** with D3's list, 8 of 107 parts hold an entry of scheduler.py.
- **The new trials of 2.10 can be done on false machines:** the clock as in trials.sh, SIGKILL to the script with NARROW_SLEEP, and marks through a copy of /proc/meminfo in a machine's own mount namespace.
- **2.8** fits notes.md.

**Not reached**
- No script has the new rules of the look yet, so findings 2 and 3 rest on reading and on the reader's output.
- I ran no suite and no part, and used no board and no network.
- Section 1, 4.1 and 4.2 are not judged.

I changed nothing outside my own folder, and nothing of mine is running.
