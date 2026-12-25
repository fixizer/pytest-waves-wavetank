AUDIT of blocks/322bc21-after-check-handover.txt (state of 21:22): rules, attribution, order, gaps, consequences

By reading only: no run, no file written, no process touched. What a scenario says about time or load is my inference unless a source is named.

Result: the stop, its place in the order and the trials of 3.2 are right. I found 12 errors and 10 improvements. Finding 2 is urgent: the worker is writing code that 2.1 would exclude (code49.py, code50.py and tests41.py changed at 21:43).

Short names:
- PLAN = docs/design/pytest-waves-architecture-plan.md of your n6w, with its line numbers
- R6 = /root/pytest-waves-check/r6
- PROMPT = /root/pytest-waves-review-records/handoff/2026-12-24-move/3-new-worker-prompt.txt
- BIF = the block in force

## ERRORS, most serious first

**1. Item 3.3, Between two parts: "no new part starts until that is dealt with, and the parts that run go on"**
- What goes wrong: six parts share one clone. At 10:30 something edits src/ in it. Part 1 ends at 10:40, its state after differs, and the reader reports it. "Dealt with" means that the clone is put right at 10:45 while parts 2 to 6 go on. They end with a state after equal to their state before, so all their lines count, also those that ran on the other code. One part at a time cannot give this.
- Contradicts:
  - PLAN 219: "stop and report, since an edit or a checkout during a part would change what the later entries run, and no line would show it".
  - PLAN 202: "the work stops until the cause is found, since the same script runs every part". This is a decision of 2026-12-16, a date that 3.3 does not name. For STALE it says "the work stops at it".
- Wording: "when it names something with a report, no new part starts, and nothing in the clone, the environments, / or /tmp is changed until every running part has ended, by itself or by SIGTERM, so that its own state after shows what it ran in; then the work stops as the plan has it. When a part was killed, no new part starts until its state is written, and the parts that run go on;"

**2. Item 2.1: the dividing line is wrong, one side is missing, and code already exists**
- "Wrong before D3 as well" also covers what 504b70f to 86f3cea broke. Point 6 was such a case: right on 0.2.1, wrong from 504b70f to 86f3cea. It would be recorded, not fixed.
- An older case that pytest alone or a known plugin brings about is not mentioned, so by contrast it reads as "fix it". That goes against 1.2 and CLAUDE.md ("stop the work that relies on it and report"). It also goes against the worker's own point 7 ("I changed neither the sentence nor the code").
- rev18 shows both sides now:
  - Finding 1 of R6/rev18/result--1.json (session.genitems) is older ("tree47, 86f3cea and 322bc21 give the error for the module class too") and has no known plugin, but D3's own new sentences promise the case. The skeptic (result--2.json) says "Record it as a limit, and do not take the proposed line": with the real schemathesis 4.36.5 that line let a partial run pass. R6/pass9/code49.py nevertheless has a third form of code for it (`_taken_over`).
  - Findings 2 and 3 are, by class, right on 86f3cea and 322bc21 and wrong in D3. The skeptic would only correct the sentences, so "fix" has two readings.
- Wording: "Take in what rev17 and rev18 found. Put right in the code, not by a sentence, what this round made wrong (right on 322bc21 or 0.2.1, wrong now) and what 7.1 to 7.8 already decide; where no local fix is known, it goes to the head of the list. For every other case add no code: record it in open item 28 as undecided with its alternatives, let no sentence of D3 promise it, and put it on the list of points, with a fix tried on a copy where pytest alone or a plugin that you know brings it about. What code49 has for such a case becomes a patch beside its point, not part of D3 (the reviewer's reading of CLAUDE.md: ...)."

**3. Items 3.3 and 3.5: the limit of 64 and the load criterion**
- The plan's basis is not "two for each processor". PLAN 217: "far from where a test would reach the limit of 20 seconds", and "the output of a part cannot show that load killed an entry: the record is what shows it".
- Three suites at once make a load of 20 to 21 here (R6/wsl/base/summary.txt), so about 7 each. Four parts make about 28, and 64 leaves some 36 other running processes unmarked. With one part it is about 57. Today 16 leaves about 9 here; on the old machine it left about 5 (BIF 3.3: "at most 10.5").
- 3.5 then chooses the number of parts by this undecided limit, which is circular. The mark goes by the highest load, while 3.4 asks for an average.
- PROMPT says "Keep --nice -10, -n 4 and the limit of a load of 16" and leaves the change to the user. The block does not say that it touches this.
- Wording:
  - 3.3: "the limit of the load, set after 3.5: the highest load that the proposed number of parts makes plus about 5, and never above a load at which 3.4 saw no run over 10 seconds; until the user has decided, every part runs with 16;"
  - 3.4: "how many processes ran or waited at once, on average and in the busiest 15 seconds"
  - 3.5: drop "the load that this makes in a long run stays below the limit".

**4. Item 3.6: "The same runs are made, only more of them at once"**
- The user would decide believing that nothing gets weaker. Today the second look has the machine to itself (PLAN 232: "nothing else heavy runs on the machine"). Side by side it shares it with N-1 whole runs, and the limit is raised in the same step.
- An entry whose change slows its runs can then reach the 20 seconds in both looks. A survivor counts as killed, with no mark. 3.4 measures unchanged code only.
- Wording, added: "What gets weaker, to be said in the hand-over: the second look shares the machine, and the higher limit marks fewer runs, so a survivor whose change slows the runs can count as killed. Against it: after the check, the failing tests of the entries with few of them run once more with nothing beside them, as after the check of 322bc21 (the reviewer's proposal)."

**5. Items 3.4 and 3.5: a one-minute set cannot show what is asked of it**
- "The longest single run" of a set says nothing of runs outside it. On the old machine the longest were a parallel case of test_configuration (5.6 s) and tests/test_parallel.py (5.1 and 4.6 s) (R6/scratchpad-e03679b1/tmp-w/run-times.txt). With 12 to 16 busy processors, two that share a core take 1.8 to 1.9 times as long (R6/cores.sh).
- The length of 6.2 and of the check cannot be had from the set, and 6.1 runs side by side.
- Work of Windows during a round goes unnoticed. PROMPT says that it shows in none of the figures of load, waiting or priority.
- BIF 3.3: "The check runs in a new environment, so count with its times"; 3.4 does not say so.
- 8 runs fill all 32 processors. R6/wsl/hostwatch.py, which watches for work of Windows, then has no free one.
- Wording, added: "The set holds the tests whose runs took longest, in an environment made as that of the check. Take the fixed computation of r6/wsl/probe.py before and after each round; a round beside a slower one runs again. Then run the whole suite once at the proposed number, that many at once: the time of a run, the real 1-minute load, the longest single run and the times in 3.5 come from it. At least four processors stay free (the reviewer's)."

**6. Items 3.2 and 3.3, "a small script": nothing takes the place of the refusal**
- In namespaces a state sees only itself. These all start without a word: two parts on the same processors, one part twice into two records, and a part beside a trial or another session's check. The reader does not compare the processors of overlapping runs. After a kill, a `--state` in fresh namespaces always says "none", so it proves nothing.
- Contradicts PLAN 211: "a part does not start beside a trial, nor a trial beside a part (the user's decision of 2026-12-15, the stricter of two ways ...)".
- Wording: "a small script that starts either form in namespaces as in 3.2 and keeps what the refusal was for: it looks on the machine, outside the namespaces, and starts no part on processors that another part has, none twice, none beyond the number that the user has confirmed, and none beside a trial or another check; after a kill it says there whether anything of the part is left;"

**7. Item 3.3 as a whole: not possible in the order given, and it rewrites decided sentences before the decision**
- The limit and the trial "at the number of parts of 3.5" need 3.4 and 3.5, which come later.
- In D3's commit the plan still has the old machine's procedure. The texts for -n 4 and this PC wait uncommitted in the checkout and in R6/docs-edits (p3_plan.py, p6_machine.py) for the commit that 2.4 forbids. p6_machine.py replaces exact sentences of "The command of a part" and "When a line does not count", so its edits fail once 3.3 has changed them.
- CLAUDE.md: "contradicting a settled rule is not done this way: stop and ask". Your own rules say that changing a sentence the user approved is asked first. The worker may also date the new sentences "the user's decision of 2026-12-25".
- Wording: "After 3.5, prepare the change of the scripts as a commit of its own on top of D3, local as well ... The plan stays as it is: the hand-over has each sentence that would change, old beside new, marked as proposed; the new ones go into the commit of the documents once the user has decided."

**8. Item 2.2: the list reads as complete but leaves out checks that the worker makes**
- R6/NOTES.md, "Next steps" 3, also has the random check, test_whole and test_files in env390, env311 and env380, and tools/compile_all.py.
- The random series r13, r14 and r16 found faults in the newest change of the code (code37, code39). With no further review round they are the only look at the last fixes, so as written this is less thorough than now.
- Wording: "Then all the checks that you make before a commit, on the last form of the code: the sweep of the whole list, the crash scan of the changed entries, the random projects with new seeds, the comparison of the commands with the state before, the three main test files in the three environments, tools/compile_all.py, tests/mutation_list.py and the three document scripts."

**9. Items 1.1, 2.2, 4.1 and 5: the review reads only "D3"**
- The round has four more local commits (504b70f to 86f3cea). I found no review of them in the wave tank. BIF: "The review reads all of them together".
- A finding in 504b70f after 6.2 makes the long runs run again, which 1.1 wants to avoid.
- Wording:
  - 2.2: "the reviewer reads the whole round next, the four commits before D3 as well, in full depth"
  - 4.1: "The commits of the round, what ran on each with the results, what did not run, and what you settled yourself or did differently (settled.md, differed.md)."

**10. End of 3.5 ("points 13 to 15") and end of 3.6 ("holds for each part")**
- Point 15 is an open question to the user: PROMPT says "put to the user ... what the full check should record for it". 3.4 measures nothing for it.
- PROMPT's rule of one and a half times the control is "For the runs by name of this round" only. Side by side it misleads: a control that ran before the other parts started makes every later entry look slow, and a control slowed by Windows hides it.
- Wording: "This fills points 13 and 14. For point 15 give what you measured of the work of Windows and what the check should record of it with several parts at once; the user decides it. In 6.2 compare a run with the time of a run at the same number of parts, not with its control alone."

**11. Item 2.3, "leave the tree clean", against 2.4**
- The checkout holds texts for the commit of the documents (the plan, architecture section 7). R6/wsl/stage_d3b.sh leaves them out on purpose ("left for commit C"). Clean means committing them, which 2.4 forbids, or dropping them.
- Wording: "leave nothing uncommitted but the texts that wait for the commit of the documents, and keep those as a patch in r6/ as well."

**12. Introduction, title and heading 3: attribution**
- "What is marked as the reviewer's is a choice of the reviewer" makes the unmarked read as decided. 1.2 (its last sentences), 2.3, 2.4, 3.4, 3.6, 4 and 5 are unmarked.
- "Let the check use the whole PC" is an order, though the user only asked. Your notes.md of the trials says "how the check does that is not decided".
- Wording:
  - "Everything else here is the reviewer's, marked or not, unless it quotes a decision; the user has decided none of it."
  - Title: "..., and a proposal for several parts of the check at once". Heading 3: "A proposal: several parts of the check at once".

## IMPROVEMENTS

**13. Item 5.** The commits that take in points 7 to 9 change src/ and go into 6.1, 6.3 and 6.2 read by nobody. "The last commit that changes a script or a test" also leaves out a commit that changes only src/. Wording: "Your own review rounds come back for these commits, and the reviewer reads them before 6.3 and 6.2. On the last commit that changes src/, a test or a script run ..."

**14. Item 2.3.** Nothing is said of a 6.1 that fails. Wording: "When 6.1 fails, D3 is made anew (it is local), with 2.2 and 6.1 again. What needs more than a local change goes to the head of the list, and D3 is handed over with it."

**15. Item 2.4.** Add: "Points 7 to 12 stay as they are: no code and no sentence before the decision."

**16. Item 4.2.**
- "Each point that changes src/ or a document" leaves out point 10, which recommends no change although its alternative is "closer to the words of 7.1".
- CLAUDE.md also asks for what was assumed and why the rest of the work does not rely on it. The draft says the second for point 7 alone.
- The price of the recommended side is missing.
- Wording: "For each point, also where you recommend to change nothing: what was assumed; ...; why the rest of the round does not rely on it; your recommendation with its price (the runs that pass today and would end with an error)."

**17. The second commit is handed over untried.** Add: "Run on it tests/mutation_list.py, `part_trials.py limits`, and two parts of the narrowed check side by side through the new script." These take minutes.

**18. The list of paragraphs in 3.3 is short.**
- Missing: PLAN 202, 210 ("Nothing else uses the clone", and "between two parts and never beside one", a decision of 2026-12-14), 213, 216, 219, 222 to 230, and the docstrings of tests/mutation_part.py and tests/mutation_records.py. Write "among others".
- The limit stands in the text of the mark that the reader matches (tests/mutation_records.py 207 to 209). The changed reader refuses older records with the mark "a load of 16 or more", though the form stays 4. Ask whether the form becomes 5.

**19. End of 3.2.** Wording: "It is given the record of every part whose command has returned, killed ones too." Your notes also show that the reader says to remove a directory that went with the tmpfs; the hand-over should say what is done with that line.

**20. Item 5, "where your rule for it says so".** The worker's rule (R6/tools/names_d2.py) is weaker than PLAN 198 ("when `src/` has the same syntax trees"). By it 149 entries stand and 588 run. Running the 149 as well costs about 3 hours at four parts at once. Recommend that stricter way with its cost.

**21. Items 3.4 and 3.5.**
- Where two numbers differ by less than a tenth in runs an hour, propose the smaller.
- "Ask the user for that" should include that the reviewer's session and its agents run nothing then.
- Say what happens without an answer: measure with the fixed computation as witness, and say so.

**22. Item 4.** Add "4.6 When the round ends, with one part at a time and with the proposed number." The worker told the user 27 December evening to 28 December morning, which no longer holds.

## CONSIDERED AND FOUND RIGHT
- 6.2 and 6.3 after the decisions and the review: follows the user's yes and the reason in 1.1.
- Committing D3 before the decisions: covered by "hand over the fifth commit"; 1.2 calls it a proposal.
- "Take nothing back now": right, nothing is lost and 4.3 prepares taking out.
- The quotations of CLAUDE.md in 1.2 and 2.1 are exact.
- "Add no code now" fits CLAUDE.md and is not the refused convergence rule, since every case goes to the user (with finding 2 corrected).
- "Start no further review round of your own on D3" is no shortened review: the reviewer reads next in full depth, provided that 2.2 is complete (finding 8).
- Naming what changed after the last reader saw it: right and needed.
- No push: agrees with BIF. 6.1 on D3 now is cheap and is rightly repeated on the last commit.
- -n 4 and the second look stay: decision 7.5. A larger -n would need a new decision.
- The two items named as the user's (a decision and a wish) are named rightly.
- The two reasons in 3.1 are right for the scripts.
- The records carry what 3.2 says; that the whole suite and more than three parts were not tried stands only in your notes.md.
- One clone and one environment for all parts: the runs only read them; finding 1 is the one danger.
- 4 GB of tmpfs for each part: earlier parts with about 1,000 tests used some 0.2 GB at most (R6/run62 and run63 records); eight take at most 32 of 62 GB.
- Memory, out-of-memory kills and load are the machine's, so one event marks all parts: the strict side.
- Load can make a test fail, not pass, so a false "killed" is the only wrong verdict it can give.
- The reader and overlapping parts: a stray file can go unnamed for an earlier part, but its lines are marked, so no verdict changes.
- About 90 minutes a part: decided on 2026-12-12.
- 6.3 before 6.2 in item 5: right, since the trials test the script that 6.2 uses.
- 4.3 and 4.4 give what the user needs to undo or accept a point.
- Report in English and "leave nothing running": agree with PROMPT and with the review that follows.
- No full check, no main, no version: agrees with BIF 6.6.

## NOT CHECKED
The plain facts of the block (the other agent does), the full text of open item 28, and whether code49 or code50 is right.
