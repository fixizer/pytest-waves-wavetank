Audit of $SP/prompts/ea6c291-followup.txt (sha256 735b7834…), diffed against the published 2fa23fe. I checked each item against the decision list, the M reports and the code and plan at ea6c291. Nothing was run but read-only git and grep. Nothing was written outside $SP/rea6/A3/ (only worddiff.txt is there).

The decision list is carried out except for one item (finding 2). Three findings are serious: 1, 2 and 3. Most serious first:

1. CONTRADICTION. 1.5 says "the record gets, in this order, the lines that the reading thread has read and a 'this run' line that is held, the line that says what failed …". 1.1 says "neither the handler nor `_fail` takes a sample or anything out of the queue".
- The old 1.5 rested on the old 1.1, where the reading thread wrote the lines itself ("as at a cut-off (1.1)"). The revision dropped that mechanism but kept the promise.
- A failure in the sampling thread runs `_fail` there (lines 783–786). Lines still in the queue cannot reach the record before the failure line. Once `_fail` sets `owner`, the main thread's writes are dropped.
- The same holds for a failed `samples.take()` at line 815 while lines wait in the queue.
- Only the reading thread's own failure, which is queued after its lines, meets the promise.
- Proposed: "the record gets, in this order, the lines that the loop has taken from the queue (for a failure of the reading thread, every line it read, since its failure stands after them in the queue), a 'this run' line that is held, the line that says what failed, and the state after where it can be written. Lines still waiting in the queue are lost, as at a signal (1.1)." The other way is to route the sampling thread's failure through the queue as well; the block would have to say so.

2. MISSING (decision). The decision list has, for 2.1, "a script failure before the control is a failed control (named as the stricter alternative)".
- In 2.1 the rule stands untagged: "…and for a run whose script failed before the line of its control". It does not say it is the stricter way and names no rejected alternative.
- 4.2's 2.1 parenthesis lists only "when a control is missing because the part was cut off, a run with pytest-xdist 3.8.0 that is cut off, and a failure of the script after the control reported".
- Proposed, in 2.1: "(the user's decision, 4.2, the stricter of two ways; rejected: reading it as a part cut off, whose entries run by name)". Add "a failure of the script before the control read as a control that failed (the stricter way)" to 4.2.

3. MISSING / CANNOT BE DONE as written: 1.4 makes a key of the state false.
- The key at line 292 reads "hidden from git status (assume-unchanged, skip-worktree, ignored other than by a .gitignore file):". Under "ignored or not" it would now list files that a .gitignore ignores.
- tests/mutation_records.py takes the keys from the script (lines 734 and 744) and reads form 3 only.
- If the key changes and the form stays 3, every state of an ea6c291 record reads as none. That covers the last round's trial records and the reviewer's cases: R/gen.py hardcodes the old key and form 3.
- If the form becomes 4, those records give exit code 2.
- Either way, the expected results of 2.1 to 2.7 "read with the script of ea6c291 and with the new one" (Z01/Z02 give 2, Z07a = Z07b, W11 gives 0, Z04 clears) change for a reason that has nothing to do with them. Plan 233 also reruns the records trials "when the format of the record changes".
- Proposed (recommended): the key says what it now lists, the form becomes 4, and the cases of 2 are read in form 4 (the reviewer's generator gets the new key). The other way: the key keeps its text and the docstring says what it lists. The block has to pick one.

4. AMBIGUOUS / CONTRADICTION: 1.6, second point ("the handlers stay until the state after of a normal end is written … exits with 128 + N").
- (a) It does not cover the time from the end of the check (line 818) to the start of that state: the "exit code" line and `sampler.join()`. In that time the kept `cut_off` handler would end the processes and write a second kind of state. That goes against 1.5's "A failure after the check has ended ends no process", whose point is that the state after shows and reports what was left.
- (b) It does not say whether the record notes the signal; otherwise only the exit code of the command shows it.
- (c) With 1.5's "whichever starts first does it, and the other does nothing": if a signal is noted and then the state after fails, it is unclear whether `_fail` writes its line and which exit code (3 or 128 + N) wins.
- (d) The old "with the `--state` form" was dropped. The time limit's SIGKILL, 1.5 s later, still leaves "exit code: 0" without a state after.
- (e) Docstring lines 131–133 ("Once the check has ended … a signal ends the script as it ends any Python") are not named.
- (f) 1.1's "the loop, its queue, … the threads and the handler stay as they are" contradicts 1.5 (the reading thread queues its failure; the handler and `_fail` coordinate) and 1.6 (the handler is kept and defers).
- Proposed:
  - In 1.6: "From the end of the check until the state after of a normal end is written, a signal ends no process and writes no state: the normal end writes its 'exit code' line and its state after once, and the script then exits with 128 + N (say whether a line notes the signal); a failure in that time is as 1.5 says, and the exit code is then 3. A kill in that time still leaves no state after: the `--state` form writes it. Docstring lines 131–133 change with it."
  - In 1.1: "stay as they are, but for what 1.5 and 1.6 change".

5. WRONG ATTRIBUTION / CONTRADICTION (old text left in): paragraph 0 and 3.1.
- Paragraph 0 still says "The review confirms your decisions of 'Decisions I settled myself' … They stay yours in the documents (3.1)". Since 4.2, the helper "not told" is reversed (1.7), the `git status` error-output rule is the user's (1.6), and the rule of hidden files is the user's (1.4). The early handler moves (1.6) and the control-character refusal widens (1.2).
- 3.1 still lists "the search for hidden files (plan line 208)" as yours. Under 1.4, which untracked files count is the user's decision; only the search for files marked assume-unchanged or skip-worktree ("as now") stays the implementer's.
- Proposed:
  - Paragraph 0: "…confirms them, but the helper's not being told changes by the user's decision (1.7), and the rule of hidden files (1.4) and `git status` with error output (1.6) become the user's; the rest stay yours (3.1)".
  - 3.1: "the search for files marked assume-unchanged or skip-worktree (plan line 208; which untracked files count is the user's, 1.4)".

6. WRONG FACT (expected result): 1.4's "a clone after `pip install -e .` and a run of the tests starts".
- 1.4 itself says ".pytest_cache/ … then refuse a start". A run of the tests is `python -m pytest` (CLAUDE.md), with no `-p no:cacheprovider` in pyproject.toml, so it writes `.pytest_cache/` with its own `.gitignore` holding `*`.
- The workspace clone has exactly that: `git ls-files --others` lists `.pytest_cache/.gitignore`, `CACHEDIR.TAG`, `README.md` and `v/cache/*`. CI's job does the same.
- $SP/x39/repo holds only `src/pytest_waves.egg-info/*` and `__pycache__/` because the review ran `-p no:cacheprovider` (rea6/baseline.sh, x39/run1.sh).
- Proposed: "a clone after `pip install -e .` and a run of the tests with `-p no:cacheprovider`, which leaves only `__pycache__/` and `src/pytest_waves.egg-info/`, starts; after a plain `python -m pytest` its `.pytest_cache/` refuses the start". Also say that 1.4 applies to the checkout of tests/mutation_records.py (plan 220: "read as the command of a part reads it").

7. MISSING / WRONG FACT: the change to tests/mutation_list.py.
- Plan 233: "the trials of `tests/mutation_list.py` … run again when those scripts change". Section 5 has none of the trials of plan line 253. Section 6 has only two runs.
- "one line of tests/mutation_list.py": the script runs git in two places (`_git` at line 274, `_git_bytes` at line 283) and does not import `os`.
- The plan's description of the list script (line 196, or 253) is not among the places that "say so" (only 209 and 220).
- Proposed: "a few lines"; in 5, "the trials of tests/mutation_list.py (plan line 253) again, and one with GIT_DIR/GIT_WORK_TREE pointing at another clone"; plan line 196 says it too.

8. WRONG ATTRIBUTION (beyond the decisions). 4.2 says "the user decided them as this block words them", but the user answered the recommendations, and some wording goes beyond them:
- 1.1 "in the handler": the handler shows no line, and plan 211 says "never to its output (since 2026-12-15)". M2's wording was "in the loop, in `_fail` and at the end".
- 2.4 "while a run with the option that did not start is not named itself": M3's optional point, not in the decision. It is a correction by plan 216 ("used in no rule"). By the same rule a trial that did not start should not be named either, and the block does not say so.
- 2.3: the tag "(the user's decision, 4.2)" sits on "the order across runs is that of the wall clock, which is assumed not to go back", which is M3's side note.
- Proposed: "the user decided them on 2026-12-15 as the reviewer recommended (points/); this block carries them out". Drop "in the handler". Move the 2.4 clause to 4.3 as "a run with the option or a trial that did not start is not named (plan 216)". Put 2.3's tag after "Wanted".

9. AMBIGUOUS: 1.3's "(the way is yours: say which)".
- It stands right after "set through `setpriv --pdeathsig KILL` … started from the thread that waits", while the same item fixes setpriv as a needed tool with a refusal reason of its own (decided).
- If "the way" means how the parent-death signal is set, another way makes the setpriv sentences moot.
- Proposed: "(setpriv is the way; how it is started from that thread and how the expiry ends the group are yours: say which)".

10. CONTRADICTION / AMBIGUOUS: 2.1, smaller points.
- (a) "A run with pytest-xdist 3.8.0 that is cut off … stays named 'run it again with pytest-xdist 3.8.0'" also covers a 3.8.0 part, which plan 225 sends again "as a part with the versions of the check". Limit it to a run by name.
- (b) The clearing run lacks "of the commit of the check, neither started with the option nor a trial", which 2.4 and lines 1236–1240 have.
- (c) "none and no exit code" also matches a run with a line "tests/mutation_part.py failed". Say that the failure line takes precedence.
- (d) "a part whose script failed after the line of its control": the reason ("the same script runs every part") holds for a run by name too. Say "a run of the script".
- (e) "So two places change" is no longer true: 2.1 now has the 3.8.0 rule, the failure lines and the report. Say "Among the places that change".

11. AMBIGUOUS / CANNOT BE DONE: 1.2 adds "and so would the path of the Python and of the clone".
- Those paths stand in the header (line 412) and the `command:` line (line 767), which "stay exact". With a newline in them the record still breaks, and the Wanted gives no remedy.
- Proposed: "a Python or clone path with such a character is refused before anything is written, as `_arguments` refuses an argument", or record it as a limit.

12. AMBIGUOUS: 1.1's "in m3-blockmark the run of entry 2 is marked for memory and that of entry 1 is not, and its line does not count". The nearest antecedent of "its" is entry 1. Proposed: "the line of entry 2 does not count (it runs again by name) and that of entry 1 counts".

13. NIT: tags and attributions.
- The in-line "Wanted (the user's decision, 4.2)" of 1.6's last point covers the records-script half, which 4.3 calls a correction.
- `-c core.fsmonitor=false` is asked for the state only. The records script's own `git status` (line 463) is not covered, though plan 220 says it reads "as the command of a part reads it".
- 4.3 dropped the old catch-all ("What else this block asks corrects … by the rules already decided"). 1.7's first, third and fourth bullets, 2.5, and the documentation half of 1.6's second point now have no attribution. Restore the sentence.

14. NIT: places.
- 1.6, sixth point: the control-character refusal of a command line belongs to the usage and plan 209, not to "plan line 211 and the docstring, lines 153 to 155" (the "not read" list).
- 1.5: "say 'while the check runs'" is narrower than its own window "once it has written the `command:` line". Say "from the `command:` line until the check has ended".

15. NIT: 1.1's hint "(a descriptor that does not block …)". Setting O_NONBLOCK on fd 1 changes the open file description it shares with the shell on a terminal, and `os._exit` restores nothing. Say "a descriptor of its own, or select/poll before each write, as the risk review's toy does".

16. NIT: rejected alternatives and plan 207.
- 4.2 says "each with the alternative that it names as rejected", and 3.6 says "with its date and the rejected alternative". 1.3, 1.5, three of the four 1.6 points, 2.1's 3.8.0 rule and 2.3 name none. Add "where one is named".
- Plan 207 says "each of which says 'the user's decision of 2026-12-15' below" of the round of 2884f2d, and the decisions of 4.2 carry the same date. 207 needs "after the review of ea6c291, the same day …".

17. NIT: reviews/2026-12-15-ea6c291/points/ is still untracked in the local wave tank. It is not in 2fa23fe, though the block says it "are in" the wave tank. Push it before the block is sent.

Checked with nothing to report:
- The rest of the decision list: 1.1 to 1.7 except as above; 2.3, 2.4 (but finding 8), 2.6 and 2.7; the five added decisions; the list of corrections in 4.3.
- Every line number cited in the block at ea6c291.
- 1.3's expected results (x3 takes three limits; `_hidden` stops at its first failure).
- 2.1's "until a later run with the same arguments and versions has ended with its exit code" can be read from `exit_code` and `versions`. A failed control in that later run stays named by lines 1235–1244.
- The procedure of plan 208 and 214 leaves only `src/pytest_waves.egg-info/` and `__pycache__/` in the clone, as 1.4 needs. The worker's trial clones (/root/pytest-waves-check/trials/r3/ea6c291/*) have their environment outside, with only `tests/__pycache__/` untracked.
- setpriv is util-linux 2.41.5 at /usr/bin. GIT_EDITOR is the only GIT_ variable set here.
