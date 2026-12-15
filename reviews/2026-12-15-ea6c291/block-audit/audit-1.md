AUDIT OF prompts/ea6c291-followup.txt

Where the evidence is: SP=$SP. My files are in $SP/rea6/A/:
- tools/patched_records.py runs the records script of a checkout with one line replaced, in memory only.
- n05-patched.out and n05-nobyname-patched.out are the outputs of that script.
- gi/r is a toy git repository.

I wrote nothing anywhere else. I ran no part and no suite.

Most of the block is sound: its figures, line numbers and cases check out (list at the end). The problems below are in order of seriousness.

## Findings

**1. 2.1 asks for an incomplete code change for the user's decision, and "cut off" is ambiguous.** Kinds: MISSING, DROPPED FINDING, AMBIGUOUS.
- Place: 2.1, "So line 1287 (`if run.words or not run.control_ok: continue`) names the entries ... also when the control is missing because the run was cut off", and "once they have lines that count, nothing is named".
- Evidence, first part:
  - Lines 1235 to 1244 name "...: no line of it counts; find the cause and run the part again" for any run whose control is not good.
  - The item goes only when a later run with the same `arguments` (line 1238) has a good control. A run by name never has the same arguments.
  - Report-D F1 said exactly this ("the control stays named for ever, since a run by name has other arguments"). The block dropped it.
- I ran the records script of ea6c291 with only line 1287 changed, to `if run.words or (run.control is not None and not run.control_ok):`, on the reviewer's case N05 (part 7 killed before its first line, its entries later killed by name):
  - "find the cause and run the part again" stays, with exit code 0.
  - Without the run by name, the same run gets both that item and entries 68 to 78 to run by name. Those are the two instructions the user's decision resolved.
- Evidence, second part: `_control_text` (lines 1127 to 1140) separates three cases:
  - "cut off before the line of its control": a "cut off by signal" line.
  - "no control line, and no exit code: the part was killed before it": a restart, or SIGKILL to the group. N05 is this case, and plan line 199 names "a restart" explicitly.
  - "the check ended with exit code N before the line of its control": case C14.
- Proposed: "So line 1287 names the entries of a run without words that has no line of them also when its control is missing and the check has no exit code (cut off by a signal, or killed, as by a restart). Lines 1235 to 1244 no longer name such a run 'find the cause and run the part again'. A control that is missing because the check ended with an exit code before it is treated as a control that failed. Cases: your 2.12a and the reviewer's N05 have nothing to deal with and nothing to run again once the entries have lines that count; before that, 2.12a names entries 2 and 3. C14 and M04 stay as now."

**2. 1.5 rests on a wrong fact, its case shows no defect, and its expected record contradicts its Wanted.** Kinds: WRONG FACT, CANNOT BE DONE, CONTRADICTION.
- Place: 1.5, "A failure of the script itself while the check runs leaves the check running" and "That holds only for a record that cannot be written".
- What the code does at ea6c291 (read, not run, by the hard rules):
  - In the loop of the part, `except RecordError` and `except BaseException as error: _fail(writer, repr(error))` (lines 819 to 822) call `_fail` (lines 720 to 730). So does the sampling thread (lines 783 to 786). `_fail` ends the processes, writes "tests/mutation_part.py failed: ..." and exits with 3.
  - So the named case, "an exception raised in the loop of the part ...: exit code 3, nothing of the check left, the record ends with a line that says what failed", already passes on ea6c291.
  - `main()` is reached with the part still running only for an exception between the start of the check (line 770) and the loop (line 800), that is, the thread starts, or in the state after (line 833).
  - An exception in the reading thread (lines 792 to 796) ends that thread alone. The main thread then waits in `lines.get()` until the stop.
  - Report-D F7 itself says `main()` is reached "by any failure outside the loop of the part".
- Contradiction: the case's "the record ends with a line that says what failed" cannot hold together with "the state after is written where it can be". The state comes after that line, as it comes after "cut off by signal".
- On the brief's question: writing the state after a failed write is safe. Each write that fails raises RecordError; the next write marks the cut line first; a cut state reads as no state. It cannot help when the disk stays full.
- Proposed:
  - "1.5 A failure of the script outside the loop of the part ends it through main() (lines 341 to 349), with a traceback, exit code 3 and nothing ended. This happens between the start of the check (line 770) and the loop (line 800), and in the state after (line 833), when orphans of the part may still run. In the loop and in the sampling thread, _fail (lines 720 to 730) already ends the processes, without a traceback and without the state after. An exception in the reading thread ends that thread alone, and the main thread waits until the stop."
  - Wanted: as now, plus: "the record has the line that says what failed, then the state after".
  - Cases: "an exception of your own in the state after a normal end with a process of a run left, and one in the reading thread".
  - Add: "Plan line 209, the usage and the docstring say when a traceback is printed."

**3. Section 0 overstates what was carried out.** Kind: WRONG FACT.
- Place: 0, "every item of the last block is carried out".
- Evidence:
  - Report-D marks four items "in part": F3 (2.12, third bullet), F6 (3.5, the trials in the plan's list), F9 (3.6, open items line 652) and N4 (the plan's word on the temporary directory of 1.7 and 1.9).
  - Report-R F6 is titled "BLOCK NOT CARRIED OUT".
  - The block's own 3.2 to 3.4 say the same.
  - Report-D F11 corrects exactly this overstatement at architecture line 437. Through 3.6 it would be recorded again.
- Proposed: "...and every item of the last block is carried out, but in part its 2.12 (third bullet), 3.5 (the trials of section 2), 3.6 (open items line 652) and the plan's sentences of its 1.7 and 1.9 on the temporary directory (3 below)."

**4. 1.6: the `GIT_` variables also reach tests/mutation_records.py, and the plan line is wrong.** Kinds: MISSING, WRONG FACT.
- Place: 1.6, "Every variable whose name begins with `GIT_` is taken out as well, and the docstring and plan line 208 say so."
- Evidence:
  - The records script reads its own checkout with `_git` (lines 449 to 458) and with `part._hidden()` (line 464), both using the caller's environment.
  - I made two clones of ea6c291 in $SP/rea6/A (since removed) and added an untracked tests/test_stray_x.py to one.
  - Its records script without the variables gives "cannot read: the tree of this checkout is not clean".
  - With GIT_DIR and GIT_WORK_TREE pointing at the clean clone, it prints "checkout: ea6c291..., the commit of the check" and reads the records.
  - This bypasses the user's decision at plan line 220 ("read as the command of a part reads it").
  - The variables that are taken out are listed at plan line 209; line 208 lists none.
- Proposed: "...is taken out as well, and tests/mutation_records.py reads its checkout without them too, as plan line 220 has it; the docstrings and plan lines 209 and 220 say so."

**5. 1.4: the exception for tracked .gitignore files is not one git command, and the case result depends on how it is read.** Kind: AMBIGUOUS.
- Place: 1.4, "except those that the repository's own tracked `.gitignore` files ignore" and "names both files".
- Evidence:
  - No git command applies only the tracked .gitignore files.
  - `git check-ignore -v` names the pattern that decides. In my toy repository, tests/__pycache__/x.pyc is decided by the untracked tests/.gitignore `*`, although the tracked root .gitignore has `__pycache__/`.
  - The reviewer's clone for x4 ($P/repo) had tests/__pycache__/mutation_part.cpython-315.pyc before x4 ran. Under the check-ignore reading, x4 would name three files, not two.
  - "Both" needs "ignored by the tracked files alone". Here that is `git ls-files --others --ignored --exclude-from=.gitignore`, because the root .gitignore is the only tracked one; in the toy repository it gives only the .pyc. It would not hold for a tracked .gitignore in a subdirectory, whose patterns are relative to that directory.
- Proposed: "...except what the tracked .gitignore files alone ignore (here only the root's, as `git ls-files --others --ignored --exclude-from=.gitignore`; say in the docstring that a .gitignore tracked in another directory is not read)."

**6. 1.1 leaves out how the new timing interacts with the rest of the script.** Kinds: MISSING, AMBIGUOUS.
- Place: 1.1, the Wanted.
- The 1-second hold of the "this run" line is the main thread's `lines.get(timeout=1)` (line 803).
- The records script reads by position: the "this run" line comes before the next line of the control or of an entry (records docstring lines 46 to 47; plan line 221). It takes the sample at a line to be the first sample after it (`_sampled`, lines 714 to 726). `samples.take()` writes its own line (line 711), so taking the sample in another thread can put it before its line.
- "Every line that the reading thread has read is in the record before 'cut off'" replaces the limit the last block accepted (its 1.9: "cannot take them out of the queue without a lock that the main thread may hold"). That limit is stated in docstring lines 128 to 131 and in plan line 211.
- A failure in the reading thread today hangs the part (lines 792 to 796). If that thread also takes samples, a full disk would hang the part instead of ending it with exit code 3.
- The stall mark (plan line 215) is not affected: a stopped script stops the reading thread too.
- Proposed addition: "The record keeps the order that tests/mutation_records.py reads: the line, the sample at it, its failing tests, then its 'this run' line. A failure in the reading thread ends the part as 1.5 says. Docstring lines 128 to 131 and plan line 211 then say what is still lost at a signal."

**7. 1.3 does not say how to stop the commands outliving the script, or what happens under the time limit.** Kind: AMBIGUOUS.
- Place: 1.3, "no command of the state outlives the script, also after SIGKILL to the script's group (the docstring says how)".
- Evidence:
  - Plan line 211 (confirmed on 2026-12-15) keeps the commands of a state in a process group of their own, so that a second signal to the script's group does not end them.
  - So "not outliving" must come from something that ends them when the script dies, such as the parent-death signal of prctl or a wrapper. Putting them back in the script's group would break plan line 211.
- On the brief's question: under the time limit, which kills 1.5 s after its SIGTERM, a command that does not end leaves the state after cut off, whatever the limit. Plan line 211 already accepts a cut state after and names the `--state` form. That form then meets the same command and writes "not read", which the records script reads as no state.
  - So x3's expectation holds only for SIGTERM to the script alone.
  - Each git call that hangs gets its own line, not "that line".
- Proposed: "...is ended with what it started; the commands stay in a group of their own (plan line 211) and something that ends with the script ends them; the docstring says that under the time limit a command that hangs leaves the state after cut off and the --state form writes 'not read'."

**8. Section 5 asks for a 1.7 trial that cannot be run with the old helper.** Kind: CANNOT BE DONE.
- Place: 5, "each point of 1 gets the case ... run with the script of ea6c291 and with the new one", applied to 1.7's first point.
- The helper of ea6c291 with F set to /tmp or / writes tox.ini on the real file system (line 241). That is against 5's "no file of the eight names in /tmp or /". Report-P did not run it for this reason.
- Proposed: "1.7's refusal is tried with the new helper only." Also, in 1.7, say "/tmp and /" outright: "the temporary directory of the system" can be /var/tmp.

**9. 2.4: "Compare the arguments of the check" can be read as the code's `run.arguments`, which a run that did not start does not have.** Kind: AMBIGUOUS.
- `Run.arguments` (line 335) is set only from the `command:` line (lines 636 to 645). Z04's `command:` line was cut, so its arguments are None and would never compare equal.
- Proposed: "Compare the arguments after `--` in the script's command line (the first line of the run), which a run that did not start has as well."

**10. 4.2 marks two points as the review's that the user already decided or confirmed.** Kind: WRONG ATTRIBUTION.
- 4.2 lists 2.2 and 2.7 (its third point) to be marked in plan §6 as the review's.
- 2.2 carries out the last block's 2.3, which the user confirmed; plan line 227 tags it "the user's decision of 2026-12-15", and N07 covers a copy made before the `--state` form.
- 2.7's third point carries out the last block's 2.12 and the user's decision 4.3; plan line 231 has it already.
- Proposed: "...2.4, 2.6 and the first two points of 2.7; 2.2 and the third point of 2.7 carry out rules that the user decided or confirmed on 2026-12-15 and keep those tags."

**11. 1.6: r1-broken does not show the defect the point names.** Kinds: WRONG FACT, AMBIGUOUS.
- Place: "begins like a line of an entry ... [r1-broken: three]".
- The three lines are a second "ok control" line and two whole lines of entries ("killed    reports not counted: tests failed: 1" and "SURVIVED  blocked tests not skipped: all tests passed").
- I read the record with the records script of the reviewer's repo-r clone: it lists both as lines of entries. Under the Wanted, only the control line loses its sample.
- Proposed: "In r1-broken the second line of the control gets no sample; the two whole lines of entries keep theirs (plan line 221: they cannot be told). Make a case with a line that only begins like one."

**12. 2.6 names only plan line 223, but line 200 also needs the change.** Kind: DROPPED FINDING (in part).
- Plan line 200 ends "only those of a run started with `--start-anyway` and of a trial are only listed". Report-R F5 named lines 200 and 223.
- Proposed: "say so at plan lines 200 ('... of a trial and of a run of another commit are only listed') and 223".

**13. 4.1 records only half of the user's decision.** Kind: MISSING.
- The user also decided that "find the cause and run the part again" stays for a control that failed or is `ok` with a test less. That half is only in 2.1, yet 3.6 records 4.1 in the plan.
- Proposed: append that sentence to 4.1.

**14. "Nothing is named" in 2.1 and "names nothing" in 2.4 cannot be literally true.** Kind: AMBIGUOUS.
- "Hold the same entries: ..." (plan line 231) still names part 2/3 and its run again in 2.12a, and part 7's runs in Z04.
- Proposed: "nothing is to be dealt with and nothing is to run again by name".

**15. 1.6, first point, conflicts with the mark of a cut line.** Kinds: CONTRADICTION, NIT.
- Place: "Nothing of a run is written into the record before its header."
- A run writes the mark of a cut line first (line 410, before the header at 412), as the last block's 1.8 asked.
- Proposed: "Nothing of a run but the mark of a cut line ...".

**16. Findings left out of the block.** Kind: DROPPED FINDING.
- The worker announced the T05 limit for this commit ("I'll document that limit in the next commit"; it is also report-R nit 10). It is not in the block.
  - Proposed for 2.7: "and the limit you reported: a line of pytest's output that ends with the mark of a cut counts among the lines cut of its run (T05); say so in the docstring and plan line 221."
- Leaving out report-R nit 10's other three points and report-P's records under /proc/sys is defensible: only a changed record or a deliberate path reaches them.

**17. 3.5 points to proposals that do not exist.** Kind: AMBIGUOUS.
- "each as proposed there": most of report-D's nits N1 to N11 propose no wording.
- "N3 ... is documented with 1.6": 1.6 covers only the early handler. It does not cover the refusal of control characters or `git status` writing to its error output being treated as "not read".
- Proposed: "...each as its text says, in your words where it proposes none; of N3 the early handler goes with 1.6, the other two into plan line 211 and the docstring (lines 153 to 155)."

**18. 3.6 "its trials" can be read two ways.** Kind: AMBIGUOUS.
- Proposed: "and the trials of the round of ea6c291, which this commit records (plan line 233); its own go to the next commit".

**19. 1.7, fourth point, reads as a statement of fact.** Kind: AMBIGUOUS.
- "The plan starts the helper with `python -B`" sounds like what the plan already does. Plan lines 234, 237 and 239 have no `-B`.
- Also, the inner run of `conditions` (line 239) is started without `-B` whatever the outer command has.
- Proposed: "the plan's commands of the helper get `python -B`, and `conditions` starts its inner run with `-B`."

**20. 2.5 gives no expected result for the new code.** Kinds: MISSING, NIT.
- Proposed: "With the new code W11 gives 0 and names nothing; c-deadlock read alone names nothing (exit code 1 stays: no run in the rules holds its entries)."
- Plan line 216 ("a run whose temporary directory ... gave is a trial") changes with plan line 222.

**21. Smaller points.** Kind: NIT.
- Section 0: the "control ok" sentence was under "Differed from the block", not "Decisions I settled myself" (report-D F1).
- 2.1 quotes "Find the cause and run the part again" as plan line 223. Plan line 223 says "the cause is found and the part runs again"; the quoted words are plan line 200's and the script's (lines 1243 to 1244).
- 3.4 quotes architecture line 437 as "every item carried out"; it says "every item of the round of 2884f2d carried out".
- 2.7, third point: the runs in the rules also exclude trials (`_in_rules`, line 865), and output line 1006 lacks this too. Say "neither started with the option nor a trial".
- 2.7, second point: keep "before the line of the control" (line 672).
- 1.2: the state is not written raw. It splits the value into a continuation line (line 623), so the state reads as none. The refusal line and the `--start-anyway` line are the raw ones.
- [o4-tempdir] does not show that the check worked in /var/tmp. That was the reviewer's own observation, not something in the record.

**Wave tank (not the block, but the block points the worker to it).**
- The review's directory is dated 2026-12-16; the review, its records and the user's decision are from 2026-12-15.
- reviews/2026-12-16-ea6c291/, tools/part-script/for-ea6c291/, cases-extra/ and the changes to the reader are not yet committed.
- The sanitizer replaced too much in o1, o2, o2b, o4 and n1. In o2b and o4 the `command:` line now reads "$REALTMP_ROOT $REALTMP_ROOT".

## Checked and found right

- **Line numbers checked against ea6c291** (well over fifteen):
  - tests/mutation_part.py: 341 to 349, 408, 412, 421, 425, 565, 571, 623, 639 to 642, 655 to 670, 680, 792 to 796, 813, 815, 948, and docstring lines 135 to 138.
  - docs/design/part_trials.py: 28, 239, 241.
  - tests/mutation_records.py: 6 to 9, 381 to 385, 425, 429, 795 to 807, 911, 1203, 1287.
  - Plan: 199 to 201, 207 to 209, 211, 219, 221 to 225, 227, 228, 231, 232, 239.
  - Architecture: 426, 433, 437, 440. Open items: 652.
- **Quotations** match, except those noted in 21.
- **Cases run with the script of ea6c291**, all as the block says:
  - Z01 and Z02 give 0.
  - A04, A05, N07 and N08 give 2.
  - Z07a gives 1 and Z07b gives 0.
  - Z04 gives 0, with "did not start" still named.
  - D16 and D26 give 1; D31 gives 0 and is only listed.
  - W11 gives 1, with entries 1 to 4 named.
  - M04 gives 1; Z03 gives 1.
  - cases-extra/Z08 gives 0, with the warning taken as the first line.
  - cases-extra/I03-renamed gives 0, while I03a and I03b give 1.
  - The worker's 2.12a gives 0, with "find the cause" named.
- **Records opened, matching the block**: m3-blockmark, m-blocked, n1-newline-dir, x3-hung-git, x4, x1-early, y1, y2, y8, r1-broken, e-conditions line 1, c-deadlock and a-byname-117 (control 360 s, entry 358 s, killed by 4 tests).
- **Section 0 figures** match baseline.log and the notes: 365.9 s and 365.1 s, mutation_list exit 0, fixizer with no trailer and parent 2884f2d.
- **Agreement with earlier rules**: 2.2, 2.3 and 2.5 agree with the last block's 2.3, 2.7 and 2.12. Ordering by run start does not break the 2.12 rules; `Item.order` still carries the rank by path, but line 425 is cited.
- **Report coverage**: every other finding of P, R and D is in the block. 3.1 covers F2 a to f.
- **Hygiene**: no e-mail address, personal name, model or vendor name, or session path. Only "fixizer" appears, as in earlier blocks.

## Not checked or unconfirmed

- I ran no part, so 1.1, 1.3 and 1.5 are judged from the code and the records only. That 1.5's case passes on ea6c291 is from the code, not a run.
- CI run 49504161198 and pytest-xdist's master at 3b61b5b come from the notes only.
- Report-D's line references outside plan §6 and the architecture and open-items lines listed above were not checked.
- The wave tank's tools were not run.
