AUDIT OF prompts/e2d9689-round-before-full-check.txt

Outcome: the block's facts hold. Every line number, quotation, entry number, part figure and pytest-xdist source claim I checked is right, and the runs of 1.3 (a) to (e), (g) and (i) reproduce. The problems are in the instructions: three errors, one conflict with CLAUDE.md, several ambiguities and some unnamed places.

Paths: SP = the scratchpad, A2 = $SP/x39/audit2 (my logs in A2/logs, drivers in A2/tools). Nothing was written outside A2, and no process is left running.

## Findings

**1. error — 4.3, "Expect with 3.8.0: ... the cases of the new test with a stop option pass".**
- False for the test as 4.1 describes it and as the candidate is built, where each case also runs the control.
- Evidence: the candidate (zb/B/candidate/test_candidate.py) in a copy of the repo:

| src | 3.9.0 | 3.8.0 |
| --- | --- | --- |
| e2d9689 | 4 passed | 4 passed |
| entry 117's change | 3 cases fail at line 40 (exit 4, not 2) | 3 cases fail at line 47 (control: exit 3, not 4) |
| write-then-raise | same as above | same as above |

- With 3.8.0 the assertions on the stopped run (lines 40-43) hold; only the control fails. Logs: A2/logs/cand-*.log.
- Correction: either say "with 3.8.0 the stop assertions hold and each case fails at its control (internal error, exit code 3)", or make the control a case of its own in 4.1, after which 4.3's sentence is true.

**2. error — 2.3, "An entry killed with 3.8.0 only stays".**
- It contradicts the first sub-bullet ("killed ... got with the versions of the check"): such an entry never gets that verdict, so the check could never pass.
- It contradicts the sentence before it and CLAUDE.md line 25 ("one of three ways"), which has no "stays".
- It is not among the user's decisions; decision 7 says only that such an entry runs with 3.8.0 before it is handled.
- Correction: drop the sentence, or put it to the user as a new rule.

**3. error (order) — 3.1, 4.4, 4.5, 4.6 and 8.**
- 3.1 builds the environment "from the clone of the check", and 8 makes that clone "at the commit of the check". That commit is this round's last and does not exist while 3 and 4 run.
- 4.4 runs with the wrapper of 8, whose record wants a commit and an empty `git status`. Its results go into architecture §7 and plan §6 (4.5, 4.6), so into a later commit.
- Correction: state the sequence. Commit 1 holds the test and the entry; 4.3 and 4.4 run on it and their records name it; the documents follow. The clone of the check is made at commit 1 and moved to the last commit before the first part, with `pip list` compared again.

**4. ambiguous (order) — 7, "Architecture §7: the record".**
- Plan line 173 says the versions each job ran with are recorded in §7. The new job first runs after the push, and 6.2 itself says a commit cannot record its own run.
- Correction: §7 records the job and the decision; the versions of its first run go into the report and into §7 with the next documents commit.

**5. imprecise — presented as decided, but not in the decisions given to me.**
- 6.3: "(an accepted limit ..., without a test, a change of the code or a sentence in the README)". Decision 2 says nothing about the README; "README unchanged" is decision 5, about the session-finish exception. Whether a run that never ends gets a README sentence is the user's call.
- 2.3: "comments and docstrings apart" (the decision says "same syntax trees", and docstrings are in the tree); "nor what those tests use from tests/conftest.py or from their own module".
- 2.9: "and the new entry of 4.2"; "on the day its first part starts".
- 2.10: the placement in CLAUDE.md.
- 8: the rules for other sessions, written into plan §6. The thresholds are marked as the review's proposal; this rule is not.
- Every "Rejected: ..." clause. These are fine if the approved recommendations named them; I could not check that.
- Last bullet of 2: "The review settled two points" understates. The user approved the new test, the entry, 326/29 and no entry for `*_`, and the new test is not in section 2 at all.
- 6.2 cites that unnumbered bullet as "decision 2", which reads as 2.2. Number it.

**6. imprecise — 2.3, when a "killed" verdict holds.**
- Missing condition: the entry's text must still stand exactly once.
- Entries 39, 57 and 58 carry docstring text in their old text; entries 84, 154, 159, 175, 181, 182, 288, 311, 318 and 325 carry comments.
- So a comment or docstring change can make an entry STALE while "the entry is as it was". Section 5 has the condition for this round only.

**7. ambiguous — 4.5 against 8: 28 or 29 parts.**
- With 326 entries in 28 parts, entry 177 is in part 16/28 (entries 175-186, 13 runs). That part is within 90 minutes when 13t + 10.6 ≤ 90, so t ≤ 6.1.
- The block's own measurement with the priority is 353 s, about 5.9 minutes (timing.log). The rule of 4.5 could then give 28, while 8 hardcodes `--part K/29` and the user approved 29.
- Correction: say 29 stays unless 4.4 shows it is not enough (12t + extra > 90).

**8. ambiguous — section 6 header, "Corrected in place are only ...".**
- Many instructions change standing sentences in place without a "becomes":
  - 6.1: architecture lines 87 and 92.
  - 6.2: plan lines 163, 164 and 186; architecture lines 3, 142 and 146.
  - 6.4: architecture line 97.
  - K1, K3 and the third place of K4.
  - 4.5, 7 and 8.
- K6: architecture line 401 is a dated record that "has the same wording". The block does not say whether it gets a note or a correction.
- Correction: standing text is updated in place; dated records get notes, except where 6.5 gives a "becomes".

**9. imprecise (conflict with CLAUDE.md) — 8, the command of a part "kept outside the repository".**
- CLAUDE.md's last sentence: a new procedure or script is documented and kept in the repository. The block defers this to the review without a reason; give the reason or ask the user.
- Step 4 of "When changing the documents" keeps reversed rules. The block does not say that the replaced sentence of plan line 187 stays readable as the rule until 2026-12-12.
- Section 6 names no place for the rejected alternatives of 2.1, 2.2 and 2.5; 6.4 has no place for decision 2.5 at all.

**10. missing — places that state the same thing and are not named.**
- src/pytest_waves/scheduler.py:192-202, the docstring of remove_node: "A worker that exits normally has finished the items it was sent before the shutdown command". This is the missed condition of 1.3 (e), in src/, while section 5 says "Nothing else in src/ changes". No entry's text overlaps these lines.
- Architecture line 252 (§7): "only when pytest-xdist has shut the workers down, in a run that is being stopped or has crashed". This is the conclusion of open item 10; it needs a dated note.
- Plan line 194 and docs/design/group_stop_evidence.py:16-18: "pip install pytest-dependency in the test environment". This contradicts 3.1 (no third plugin) and 3.5 (an environment of its own).
- Dated records missing from the "stay" lists (nit): architecture line 394 and plan line 73 (28 parts); plan lines 229, 233 and 237 (nine jobs); open item 25 line 612 and architecture line 397 (exit code 2).

**11. imprecise — 8, what the script and the samples allow.**
- "The code of the script does not change": the file changes twice in this round (docstring, new entry). Say "main() and the functions do not change".
- "By name, alone" is impossible for entry 114 by words: its name is contained in entry 115's, and main() selects by substring. `--part 1/2 "distribution left on for the plan"` does it.
- The wrapper is specified as `--part K/29`, but 4.4, 2.3 and 2.9 use it for runs by name. Say it passes its arguments on.
- "An out-of-memory kill" during an entry's run cannot be told: the 15-second samples as listed lack the oom_kill counter.
- PYTHON* and PYTEST* variables are recorded but have no rule. _environment() passes os.environ on, so PYTEST_ADDOPTS would reach every inner run. Require them unset.
- "Remove [the directory that holds control/]" could delete another session's live run. Remove it only when no mutation_check.py process is running.

**12. ambiguous or missing — 2.3, 2.7 and 8.**
- A part whose control FAILS (main() returns before any entry) is neither "cut off" nor an entry's line; no rule covers it.
- "Runs again ... with 3.9.0 and with 3.8.0" for a STALE line runs nothing.
- "A control run of their own": one run of the script for all entries without a line, or one each?
- The block does not say when the line of a rerun under 2.7 counts; as written the rule repeats.
- A cut part has no "after" record.

**13. ambiguous — 6.1, "Record that as undecided".**
- Where: open item 11, the review document, or a new item 28? The report line calls it an "item".

**14. Nits.**
- 4.6: "Collection errors" (architecture line 173) is under "Tests for both execution modes". A parallel-only test belongs under line 185.
- 6.2: "3.9.0 since 2026-12-12" in plan line 163. PyPI has it from 2026-12-11T10:54Z, CI from run 48901301112 (created 2026-12-11T23:51Z), and the worker's move is later. Name the event.
- 6.1: "as decided on 2026-12-03 (architecture, line 97)". The date is in line 3.
- 4.3: "`-rf` ... as the script does". The script passes `--no-waves -q -p no:cacheprovider --tb=no -rfE`.
- 9: "3.9.0 in its latest jobs" holds only while it is the latest release. Say whether a failed development job counts in "10/10".
- 3.4: the 3.8.0 environment is also needed for 4.4 and during the check.
- 3.5: "record the result (plan §6)" does not say where.
- 7: the new job is not continue-on-error, so a pytest release that 3.8.0 cannot run with will hold a release. Say that this is intended.
- 1.3 (d): my three runs of s1 with -n 3 gave "6 passed, 3 errors". "4 passed, 3 errors" is the zero-base review's project; name it for "try the runs yourself".

## Checked and found right

- **Line references and quotations:** all of them are exact — README 64 and 76; CLAUDE.md 19, 25, 31; plan 31, 74, 163, 164, 172, 180, 186-192; architecture 3, 31, 41, 71, 86, 87, 92, 97, 142, 146, 296, 396-401; open items 3, 5, 53, 135, 136, 138, 150, 151, 163, 164, 193, 196, 199, 314, 316, 408, 452, 576, 591, 624, 625; review document 72, 90, 278; scheduler.py 133, 136-137; plugin.py 216-220; test_node_ids.py 12-25, 93, 96-101, 239, 364; test_whole.py 11-15.
- **Section 2 against the decisions:** 2.1 has the decided text word for word. 2.4, 2.5, 2.6, 2.8 and 2.10 match apart from the points in finding 5.
- **pytest-xdist:**
  - `git diff da9a305 v3.9.0 -- src/` is empty; 5467a24 differs only in the --maxprocesses help; master has nothing after the tag.
  - The argument came with #1388 (ffa67fe); #1402 only moved it.
  - dsession.py:310 and 209-215, and protocol.py:24-29, read as the block says.
  - Line mappings: 298-306 → 315-327, 257-262 → 266-278, 252-255 → 255-258.
  - The other unversioned citations (dsession.py 83-90, looponfail.py 206-218) are the same in both versions.
  - The changelog is dated 2026-12-08 and has #1252 and #1416.
- **CI:** run 48901301112 had 9 jobs with 588 passed each and the versions as listed. Run 48765332037 was created at 10:36:58Z. main is at 903aef4 and is not protected.
- **Entries:**
  - The list has 325; 117, 118, 162 and 176 are as named.
  - The 22 entries equal zb/A's set; entry 117 fails 55 + 5 + 76 = 136 tests with 3.8.0 and one with 3.9.0; 102, 122 and 147 are flaky with both versions.
  - run1.log has the six entries killed and 588 passed in 357.82 s.
  - Every entry applies once at e2d9689.
  - The new entry's old text (the write line plus `return`) stands once in plugin.py. It goes after 118 in source order and becomes 119.
- **Parts for 326 entries:** 29 parts, 355 runs. Part 16/29 is entries 169-179 and holds 177. The scheduler.py entries (103, 104, 146-188) are in parts 10, 13, 14, 15, 16 and 17.
- **Reruns** (both versions unless said):
  - `*_` taken out: the exact TypeError and exit 3 with 3.9.0; 4 passed with 3.8.0.
  - (b): all variants, 5 of 5.
  - (c): 3 of 3.
  - (d): s1, 3 of 3.
  - (e): h1 has no end within 40 s in 3 of 3, also with the code of v0.1.0 and 3.8.0; with --no-waves exit 3. h2 gives "5 passed" with 3.8.0 and exit 4 with 3.9.0.
  - (i): 4 skipped, and 4 failed with CI set.
  - 6.1's claim on line 87: without `--continue-on-collection-errors` pytest's own stop ends the run, exit 2.
  - Write-then-raise with 3.9.0: only the channel test fails (reviewer B's log covers the parallel cases of every file).
- **Section 8 on this machine:** `nice -n -10 taskset -c 4-7` works as root; cores 4-7 are the fast ones; /proc/pressure/cpu and oom_kill exist; / is a disk with 801 GB free. The environment holds a token, so recording only the named variables is right and safe. check_docs.py checks quotations from the concept only, so the README change and item 27 do not break it.

## Could not check

- The candidate on Python 3.11 with pytest 9.0.0, and on Windows.
- (d), second way (the teardown error of a fixture left over).
- (f), 817 of 820.
- The zero-base runs of (b) and (e) with workers held back.
- "82 to 118 s" in (g).
- K1's runs with `--doctest-ignore-import-errors`.
- The 31 kinds of stray file in section 0.
- Whether the "Rejected" clauses were in the approved recommendations.
- The whole-suite claims beyond the logs.