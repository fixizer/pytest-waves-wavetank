**Audit of blocks/v2.txt** (2026-12-25, 21:50 to 22:07 KST, so longer than ten minutes). I only read: no run, no file written, no process touched. Two `git status` calls in your scratchpad clones (n6w, wavetank) ran without `--no-optional-locks`. What I say about the worker's code49 to code51 comes from reading the code, not from running it.

**Result: 11 errors, 11 improvements.** Errors 1 to 4 are all in 2.1. They are urgent, because at 22:01 the worker was still writing tests and entries for the code that 2.1 sorts.

While I worked, `handover-v3.txt` and `places-v1.txt` (21:56) replaced v2. I audited v2. In [brackets] I say where the same words stand now. I did not audit the two new texts otherwise, apart from the note after the findings.

Short names:
- S = $SP
- R6 = /root/pytest-waves-check/r6
- PLAN and ITEMS = S/n6w/docs/design/pytest-waves-architecture-plan.md and ...-open-items.md
- BIF = S/wavetank/blocks/322bc21-after-check.txt
- PROMPT = /root/pytest-waves-review-records/handoff/2026-12-24-move/3-new-worker-prompt.txt
- result--N = R6/rev18/result--N.json, findings counted from 1

## Errors

**1. 2.1: the two bullets put one piece of code on both sides.** [v3 2.1, unchanged]
- Words: "leave out what is written for it already: the module class that takes its tests with session.genitems (finding 1) is one", against "the whole run that passes on 322bc21 and is the error now (tests taken with session.genitems ...)", which is to be put right in the code.
- Finding 1 of result--1 contains both cases. The module class: "so that is no regression". The other: "`pytest` gives "5 passed" on 322bc21 and 86f3cea, and the error on tree47 and now".
- The worker cures both with one method, `_taken_over` (R6/pass9/code49.py 131, 139–150). tests41.py has a test for each (lines 99 and 148).
- The skeptic's condition `_reached` (result--2, verdict 1) also covers both, except where the module has the directory above as its parent.
- "By class" has the same problem. Findings 2 and 3 of result--1 are regressions by class only, but `_through` (code49.py 45–72) has one rule for modules and classes.
- To obey, the worker would have to add conditions that keep a case wrong.
- Wording: "For every other case add no code of its own; what the code for a case above puts right with it stays, and the point says so."

**2. 2.1: "So are, of rev18, ..." reads as the complete list, and much is missing.** [v3 2.1]
- By the block's own line ("right on 322bc21 ..., wrong now") these belong there too:
  - result--4 (written 21:52, after v2; v3 does not have it either):
    - Finding 1: `pytest test_m.py::fast` passes now; "tree47, 86f3cea and 322bc21 give the right error".
    - Finding 3, by class: "86f3cea and 322bc21 give the error too".
    - Finding 6: exit 3, ValueError of `os.path.commonpath`, a call that is not in plugin.py of 322bc21 or 86f3cea.
    - Finding 7: "322bc21 names `checks.py::TestK`; 2 passed"; the path named now runs no test of the group.
  - result--1, finding 4: the command named is "not found" now; on 322bc21 "2 passed".
  - result--3, findings 1 and 2: the run by the path of the file passes on 322bc21 and is refused now.
  - R6/rev17/verify-code.json, verdict 2 and also_found 2.
- result--4 ran 322bc21 only for findings 1, 3 and 7 and for part of its random projects (its "not_reached"). So its findings 2, 4 and 5 cannot be sorted by this line without a run on 322bc21.
- Wording: "So are at least, of rev18, [your two], findings 1, 3 (by class), 6 and 7 of result--4, finding 4 of result--1 and findings 1 and 2 of result--3; of rev17, verdict 2 and also_found 2 of verify-code.json. Where a finding compares with tree47 only, run it on 322bc21 first."

**3. 2.1: "right on 322bc21 or on 0.2.1, wrong now" does not say by which rule.** [v3 2.1]
- The near reading is "passes there, is an error now". D3 refuses such runs on purpose (R6/report/decisions.md):
  - point 2, `--nf`: "Before, it passed with one test fewer"
  - point 4: "it passed on 322bc21 because of the copy"
  - point 6: "On 322bc21 the whole run passed"
- Read that way, it contradicts 1.2: "Take nothing back now."
- The other way round, a case that was wrong on 322bc21 too, but that 7.1 to 7.8 decide, falls under "add no code".
- Wording: "..., by the rules as D3 has them (points 1 to 6 stay), and what 7.1 to 7.8 already decide."

**4. 2.1: "For every other case add no code, ... record it ... as undecided ..., and put it on the list".** [v3 2.1]
- By the letter this also covers findings that are not behaviour: result--1 findings 5 to 9 and result--3 findings 3 to 8 (missing tests, an entry, false sentences).
- Wording: "Missing tests and entries, and false sentences on behaviour that stays, you put right as before."

**5. 3.6: the script would refuse its own trial.** [places 4.1 against 4.4]
- Words: "none beyond the number that the user has confirmed", then "Try it: ... two parts of the narrowed check side by side through the new script".
- The user has confirmed no number, and the plan has one part at a time (PLAN 210, 211).
- Wording: "none beyond the number that it is given (2 for this trial, otherwise 1 until the user has confirmed another)". For places 4.4, put its own number.

**6. 3.6 and 5: two consequences are not stated.** [places 4.1; v3 section 4]
- "A record has to show that its part ran in namespaces": no line can be added from outside, since "a file with any other line ... is no record" (PLAN 223). So tests/mutation_part.py, the form of the record (now 4) and tests/mutation_records.py all change.
- "The trials below run again whenever the code of `tests/mutation_part.py` changes" (PLAN 235), so all of (a) to (z). But 6.3 has only "The trials that 3.5, 3.7, 4.2 and 4.3 name" (BIF line 80).
- Wording, 3.6: "(a line that tests/mutation_part.py writes: the form becomes 5, and tests/mutation_records.py reads it)".
- Wording, 5: "6.3 (if the user takes the commit of 3.6: all trials of plan line 235, and new ones for its script)".

**7. 3.3: the set of tests can make 3.4 choose too high a number.** [places 2.2]
- Words: "holds the tests whose runs took longest (your run-times.txt)".
- That file is from the old machine (23 December) and has 637 of about 1,540 tests.
- 24 of its 30 longest runs are from tests/test_parallel.py, whose tests sleep 0.5 to 2 seconds. Such a set mostly waits, so its runs an hour grow with more runs at once than those of the real suite do.
- Wording: "The set is every n-th test of the suite, so that one run takes about a minute, and with them the tests whose runs took longest (run-times.txt, from the old machine)."

**8. 3.3: "Where it shows work of Windows, these rounds run again" has no end and no threshold.** [places 2.3]
- If the user does not answer and uses the PC, the rounds repeat for ever.
- The probe also misses light work: "8 threads of Windows 10.2 ms, 16: 10 to 18.7" (R6/NOTES.md 296).
- Wording: "Where it shows work of Windows (more than 1.4 times the fastest quarter, as in hostwatch.py), these rounds run again, once; then give both. Say that 8 busy threads of Windows did not show."

**9. 3.4: "Then run the whole suite once at that number" has no way out.** [places 3.1]
- Nothing says what follows when a test fails there or a run takes more than 10 seconds. The number 2 is never measured, so when 3 falls out only 1 is left.
- Wording: "When a test fails there or a run takes more than 10 seconds, take the next smaller number, and again; when 3 falls out, measure 2."

**10. 4.2 leaves out one of the five things CLAUDE.md asks for.** [v3 3.2]
- CLAUDE.md: "report what was assumed, what the run showed, the places to fix, a proposed fix and why the rest of the work does not rely on it". 1.2 rests on this very rule.
- Wording: add "why the rest of the round does not rely on it;".

**11. 4.3 "(1 to 6)" and 1.2 "for these" both miss changes.** [v3 3.3 and 1.2]
- The point that 1.2 adds (SystemExit) is a change already made too (ITEMS 676; R6/report/settled.md line 8), and 4.3 misses it.
- Points 2 and 6 are also "for the user to confirm" (ITEMS 675, 697), but "for these" covers only the missed conditions.
- Wording, 1.2: "change for points 1 to 6 and for this one is a proposal". Wording, 4.3: "(1 to 6, the one of 1.2 and those of 2.1)".

## Improvements

**12. 3.6** [places 4.3, 4.5]: the first bullet changes "the docstring" in the commit, but the last lists docstrings and printed texts as only proposed. Wording: "..., and of the docstrings and printed texts that this commit does not change". Add plan line 241 to the list ("a load of 15.99 and 16.00").

**13. 2.1** [v3 2.1]: "(a test given in the report of another directory or file ...)" is too wide. A plain test given in another file is rightly the error now. Wording: "(a test given in the report of a directory that the hook makes the parent of its module, and a collector with the node id of the class or the path of its file, given in another file or at the end: findings 2 and 3 of result--1)".

**14. 2.2, 3.2, 3.7**: "reader" means an agent in 2.2 and tests/mutation_records.py in 3.2 and 3.7. Wording, 2.2: "after the last of your reviews read it"; 3.2: "tests/mutation_records.py (below: the reader)".

**15. 3.5** [places 3.4]: "the failing tests that the records list run once more against their entries, all of them": all entries or all failing tests?
- A record lists at most four for an entry (PLAN 227; `found.failed[:4]` in tests/mutation_check.py). That is enough for this purpose.
- "About an hour" is plausible: 0.75 s a test here (R6/wsl/base/summary.txt: 1020 tests in 188 to 194 s with -n 4), so about 3.5 to 4.5 s an entry times 864, or 50 to 65 minutes one after the other.
- Wording: "the failing tests that the records list (at most four for an entry) run once more, for every entry; an entry of which none fails again runs again by name, alone."

**16. 5** [v3 section 4]: 6.2 would run several parts at once before the plan allows it, since "the documents" come after it. Wording: "One commit or more then takes in the decisions, with the sentences of plan section 6 that they change, and the review".

**17. 2.4** [v3 2.4; places 3.3]: it forbids "the measurements for the figures (3.4 of the block in force)", but BIF 3.4 is the number of parts and the time of a run with its second look, and block 3.4 asks for the number of parts and the length of the check. Wording: "..., but for what 3.4 and 3.6 below ask".

**18. 4.2** [v3 3.2]: "the runs that pass today and would end with an error". For points 1 to 6 they already are errors on D3. Wording: "the runs that pass on 0.2.1 or 322bc21 and end, or would end, with an error".

**19. 5** [places 3.5]: "compare a run ... with the time of a run at the same number of parts, not with its control alone" changes PROMPT line 20 ("more than one and a half times the control of its part") without saying so. Wording: add "(this takes the place of the control in that rule of the prompt; the rest of it stays)".

**20. 4.5** [places section 3]: ask for the alternatives too, since the plan records each decision with its rejected alternative (PLAN 209): one part as now, a larger -n, or a change of the refusal itself in place of namespaces.

**21. 3.7**: the reader names a killed part's directory "until a later state before no longer shows it" (PLAN 225), so by the letter no part could start again. Places 4.1 and 4.2 now leave this to the worker to settle, which is enough.

**22. 3.2** [places 1.3]: reviews/2026-12-25-side-by-side/ is still untracked in the local wave tank clone. Push it before the block goes out.

**Seen in v3 only:** its 3.5 asks for "What section 4 of blocks/322bc21-after-check-places.txt names". The measurement and the proposals (number of parts, limit, what gets weaker) are in 2.4 and section 3 there. Wording: "What 2.4 and sections 3 and 4 of ... ask for".

## Findings of the two earlier audits neither taken in nor clearly left out

Audit 1 (1-facts.md):
- Finding 4: plan line 241 (see 12).
- Finding 7: a recommendation on -n 4 in point 13. PROMPT line 19 asks for one; 3.8 only says that it stays. Say "for -n 4 in point 13, say that it stays by 7.5 and that nothing else was measured".
- Finding 15, third item: the push of the trials (see 22).

Audit 2 (2-rules.md):
- Finding 2, two parts: "what 7.1 to 7.8 already decide" on the side of the code (see 3), and what is left out stays as a patch beside its point.
- Finding 14, second half: what needs more than a local change when 6.1 fails goes to the head of the list, and D3 is handed over with it. 2.3 has no such way out.
- Finding 16: "why the rest of the round does not rely on it" (see 10).
- Finding 18: whether the form of the record becomes 5 (see 6).
- Finding 20: the worker's rule for kills of earlier commits is weaker than PLAN 198. Section 5 keeps "your rule" without saying that this is on purpose.

All other findings of both are taken in or visibly left out. I did not compare v2 with the third audit, 3-namespaces.md.

## Checked and found right

Title and introduction (what is the user's decision and what is not); 1.1; the quotations and references in 1.2; the cases that 2.1 names; 2.2 against the worker's notes; 2.3; 3.1; 3.2 against your trial records; the arithmetic, deadlines and tools in 3.3; the figures in 3.4; the reasoning of 3.5; the plan lines cited in 3.6 (the same in the worker's checkout); 3.7 against PLAN 202, 219 and 225; 3.8; the order in 5 apart from 16. Not checked: whether code49 to code51 is correct, and the counts in audit 2, finding 20.
