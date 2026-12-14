# Follow-up: the revision of `696098a-followup.txt` after the second audit

Read: `$SP/prompts/696098a-followup.txt` of 14:54:55 KST (44,335 bytes, sha256 `fa196347...`), against `696098a-followup-before-audit2.txt`. It did not change while I read.

Three of the problems below come from wording that I proposed in my report: B1, B3 and B6. B5 corrects a statement of mine that was inexact.

## (a) The twenty findings

1. Resolved at the moment of relaying, if the branch is gone by then. At 15:00 KST `git ls-remote` still showed `refs/heads/claude/review-696098a-handoff`.
2. Resolved once the final text is pushed. At 15:00 KST the wave tank's `main` was still `b25c5d9`, with the old text in `blocks/`. If the block changes again after this follow-up, push that text.
3. Resolved.
4. Resolved. One phrase is left: C3.
5. Resolved (marked as the review's). Two readings are left: C4.
6. Resolved.
7. Partly resolved. Left: 3.7's list misses two things (B12), and 4.4's sentence reads two ways (B9).
8. Resolved.
9. Resolved. Left: B3 and C5.
10. Partly resolved. Left: B1, B2, C1, C2, C7, C9.
11. Resolved.
12. Resolved.
13. Resolved.
14. Resolved.
15. Partly resolved. Left: B5, B6, B7.
16. Resolved, but the new exit-code sentence has B4.
17. Resolved, but see B10 and B11.
18. Resolved.
19. Resolved.
20. Resolved, except the "(4.4)" behind "in the sdist" (B12) and "one commit further" (B11).

## (b) What the revision made wrong or contradictory

**B1. 3.10, "What stops the work", with "The exit code is 0 only when ... nothing stops the work".** Four of the five stops have no end. All records are read at the end (last bullet), and 3.11 commits "also the runs whose lines do not count". So after one control that failed, the exit code is never 0 again, although line 197 makes "find the cause and run the part again" the ordinary way. The trial "a part that ran twice, the first time with a control that failed" has no expected exit code.
- Proposed: "A stop is open until a later run has a line that counts for every entry of the stopped run (for a line STALE, for that entry); a run without a state after is open until the `--state` form has been run. Only an open stop keeps the exit code from 0, and the script names the closed ones as well."

**B2. 3.10, the stop "a run without an end, until the `--state` form has been run", and the second bullet, "a cut-off; no end and no state after, for which it names the `--state` form".** A cut-off whose state was not written (1.1: "it may still be cut off") is neither of the two. By 1.1 and line 207 it needs the `--state` form "before anything else is done", so it belongs on the side that stops the work.
- Proposed, in both places: "a run without a state after (cut off before it was written, or killed), until the `--state` form has been run".

**B3. 3.10, second bullet, "in a state before, a directory or a process left: after a cut-off the directory of the check is expected".** This now leaves out a state after. A process of a check in a state after a normal end means that another check ran beside the part (line 211). A process left after a cut-off means that the stop did not reach it (1.7 removes the directory only "when no process of a check is running").
- Proposed: "a directory or a process of a check in any state, except the directory of the part's own check in the state after a cut-off, of which the script says that it is removed before the next part (1.7)".

**B4. 3.6, "1 when not (with a commit, that is the case of line 194)".** This is wrong when the 1 comes from an entry. A docstring changed inside the text of entry 39, 57 or 58 leaves the trees equal and makes the entry stale: exit code 1, and not the case of line 194. An uncaught error of the script also ends Python with 1.
- Proposed: "1 when not; the output says which condition failed, and only other files or trees of src/ are the case of line 194. An error of the script itself ends with 2."

**B5. 3.11, "(tried: such a file under docs/ is collected, and fails when a line of it begins with `>>>`)".** Inexact, and it came from my report. Tried again in a scratch project:
  - a record named `test-a-plain.txt` gives no test;
  - a line with `>>>` after its time stamp gives none;
  - a line that begins with `>>>` after spaces makes the file one test, which passed or failed by the line below it.

  No line that the script writes begins that way today, so the rule on names is a cheap precaution for the number of tests.
- Proposed: "(tried: pytest reads such a file under docs/ for doctests; a record gives none, since its lines begin with their time, but a line of a state that began with `>>>` would make the file a test and change the number of tests)".

**B6. 3.11, "for an `=` in a listed command line ... When a record holds such a thing, nothing is edited and nothing is committed".** Every run of the tests has `--tb=no` in its command line (`tests/mutation_check.py`, line 2612), and 5 of the 18 process lines in the review's records hold an `=`. Read literally, any record that lists a run of the tests stops the commit.
- Proposed: "for the value of a variable (every `=` in a listed command line is looked at; an option such as `--tb=no` is none), a token, the name or the address of a person, the path of a session. When a record holds one of these, ..."

**B7. 3.11, "A record holds ...".** The list lost the command line of the check, which the script writes in full (`command:`, `tests/mutation_part.py`, line 251).
- Proposed: add "the command line of the check in full".

**B8. 3.10, "the checks of line 212 as 3.4 restates them (...)".** 3.4 restates nothing: it tells the worker to "say how the checks of line 212 take it, and a part that ran twice". The plan and the script can then differ. The restated third check also lost one direction of line 212.
- Proposed, 3.4: "...: plan §6 restates the three checks of line 212 as 3.10 has them." 3.10: "... every name of the list has a line that counts, and no line that counts has a name that the list lacks".

**B9. 4.4, "The alternatives, with the review's reasons, which the user followed: ...".** "Rejected" is gone, and "which the user followed" can be read as the alternatives. CLAUDE.md wants rejected alternatives kept as such.
- Proposed: "Rejected, for the review's reasons, which the user accepted: ...". If the user did not see the reasons: "Rejected by the user's decision; the reasons are the review's: ...".

**B10. 3.12 against 1.8.** 3.12 gives `timeout -k 1.5 -s TERM` as the way that plan §6 reaches the stop, "tried with a parent and a child". No trial of 1.8 stops a part that way: (b) uses the harness's limit, and the `timeout` of (f) is about the start. The plan would describe a stop under which the script was never tried.
- Proposed, 1.8 (b): "... under the harness's own time limit and under `timeout -k 1.5 -s TERM`, which is the way that plan §6 describes (3.12), and the same with SIGTERM to the script alone ...".

**B11. 3.12, "the entries and the test files stand in the file, not in variables", beside 1.8 and the introduction.** The tools that 1.8 points to (gap.sh, limits.sh, narrowed-check.patch) set them through `NARROW_ENTRIES` and `NARROW_TESTS`, so the patch is not the copy that 3.12 describes. And the introduction's "one commit further" does not fit "two such commits".
- Proposed, 3.12: "(the patch of the wave tank takes them from variables and is not this copy)". Introduction: "(those of the narrowed check on clones of it with the commit of the narrowing on top)".

**B12. 3.7's list of points not confirmed.** It says "the script" where 3.3 and 3.10's last bullet give a time and a place for both scripts. It leaves out that the scripts are in tests/ "and so in the sdist": the user's decision in the brief names the sdist only for the records, and 3.6 still puts "(4.4)" behind that clause. I found nothing listed there that the user had decided.
- Proposed, 3.7: "... when and where the two scripts run (the exception to line 205), and that they are in tests/ and so in the sdist". In 3.6, move "(4.4)" behind "in the repository".

## (c) Sentences that can still be read two ways

**C1. 3.10, "What stops the work".** It covers two things: a stop with a report to the user, and a wait until something is dealt with. Line 197 says of a control only "find the cause and run the part again".
- Proposed: "What stops the work. With a report to the user: a line STALE; a state after that differs; a run whose `pip list` is at fault. Without one, until it is dealt with: a control that failed or is short; a run without a state after."

**C2. 3.10 (twice) and 3.3, "that of the first part".** By line 210 the first part to run is 10/29, not 1/29.
- Proposed: "the part that started first".

**C3. 3.10, "every control line that counts".** No rule says when a control line counts.
- Proposed: "the control line of every run of the checkout's commit, the runs with 3.8.0 included, gives the number of tests".

**C4. 3.4, "it sends an entry back once".** Is that the first line of the entry that meets the rule, or the first such line that would otherwise count?
- Proposed: "the first line of an entry, by time, that meets the rule is sent back, whatever else that line shows; no later line of the entry is".

**C5. 3.4, "a run whose state after does not show ... has no line that counts: stop and report".** A run that has no state after yet also "does not show" them, and line 196 keeps its lines.
- Proposed: "a run whose state after shows another commit, a tree that is not clean, or another Python or `pip list` than its state before has no line that counts: stop and report. A run without a state after has none until the `--state` form has written it."

**C6. 3.6, the trial "in a clone after `pip install -e .` and a run of the tests".** Only the form with a commit compares files, and no result is given.
- Proposed: "..., against e2d9689 (the same answer as in the fresh clone)".

**C7. 3.10, "any other difference is named as a fault".** Whether a fault stops the work is not said, and the stop list names "a part" only.
- Proposed: "a run, part or by name, whose Python or `pip list` is neither that of the part that started first nor that of the second environment stops the work".

**C8. 3.7, "the procedure as a whole was confirmed on 2026-12-14", next to "Not confirmed yet".** Section 5 also lists the review's points whether or not the relaying message confirms them.
- Proposed, 3.7: "... and that the procedure was confirmed on 2026-12-14, except the points marked as the review's". Section 5: "... the points that 3.7 calls the review's, unless the message confirmed them, ...".

**C9. 3.10, "says of each what it is (a part K/N of the whole list, a run by name, ...)".** A run without words and without `--part` is none of the five. gap.sh, load.sh and limits.sh start the narrowed check that way, so the trials (d) and (e) of 1.8 leave such records.
- Proposed: add "a run of the whole list".

**C10. 3.10, the exit code.** "Not 0" means both "not passed yet" and "the script could not read a record or the list".
- Proposed: "2 when the script cannot do its work, as in 3.6".
