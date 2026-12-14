# Review of the documents of 2884f2d against the block `696098a-followup.txt`

Every document item of the block is carried out, and none against its sense. What remains is attribution left over from 3.7, one sentence of CLAUDE.md that the naming of 3.8 made wrong by a level, the record of the 2.3 runs, and cross-references inside plan §6. I ran no tests, no check and none of the scripts.

Root: `$SP/review`. Line numbers are those of 2884f2d. Short names:
- **plan** = `docs/design/pytest-waves-architecture-plan.md`
- **arch** = `docs/design/pytest-waves-architecture.md`
- **items** = `docs/design/pytest-waves-architecture-open-items.md`
- **CLAUDE** = `CLAUDE.md`

## Findings, most serious first

**1. WRONG ATTRIBUTION: arch:424 and arch:435 (block 3.7)**
- arch:424: "is replaced by the procedure of the plan document (§6), whose points the user decided on 2026-12-12 and which the user confirmed as a whole on 2026-12-14, with one reading that is the review's (below)."
- arch:435: "the attribution of the procedure, whose points the user decided on 2026-12-12 and which the user confirmed as a whole on 2026-12-14".
- "whose points the user decided on 2026-12-12" still gives every point of the procedure to that day, which is what 3.7 objected to. The points of 4.5 are missing in both.
- arch:417 has it right: "These are the points that the user decided on 2026-12-12; the procedure of the plan document around them, which the review wrote, was confirmed as a whole".
- Proposed 424: "is replaced by the procedure of the plan document (§6): the user decided some of its points on 2026-12-12, the review wrote the rest, and on 2026-12-14 the user confirmed it as a whole and decided what the review had added, one reading of which is the review's (below)."
- Proposed 435: "the attribution of the procedure: which points the user decided on 2026-12-12, that the review wrote the rest, and that the user confirmed the whole on 2026-12-14 (…)".

**2. CARRIED OUT IN PART: plan:206 (block 3.7)**
- "How the full check runs (the user's decisions of 2026-12-12 and 2026-12-14). The points of 2026-12-12 were decided then."
- This is the block's phrase to the letter, but it names no point. Under the heading only "Stray files" carries that date.
- For 2026-12-14 the heading does say which points (its parenthesis, and the dates on the bullets).
- Proposed: "Decided on 2026-12-12: a clone and a virtual environment of its own, each part at a higher priority on the fast cores, a record every 15 seconds beside each part, the logs on the disk and not below `/tmp`, the parts with the entries of `scheduler.py` first, and the rule for stray files (below). The review of e2d9689 wrote the rest: the command of a part, what its record holds, when a line does not count, what other sessions do and the checks at the end. After the review of 696098a …"

**3. CONTRADICTION BETWEEN PLACES: CLAUDE:19 (block 3.8, "name each")**
- "a configuration file of pytest above the temporary directory of the run (that of the system, or pytest's `--basetemp`) skips four cases, so give the run a temporary directory with no such file above it".
- With the directory named, "above" is one level short. A file in `/tmp` itself, or in the `--basetemp` directory itself, skips the cases too (`tests/test_node_ids.py:94`, `for directory in (project, *project.parents)`).
- plan:211 says "in the temporary directory of the system or in a directory above it"; plan:213 says "in it or above it".
- The sentence is the one of decision 2.10, so the fix must keep its meaning.
- Proposed: "a configuration file of pytest in the temporary directory of the run (that of the system, or pytest's `--basetemp`) or in a directory above it skips four cases, so give the run a temporary directory with no such file in it or above it, …".
- The same "above" alone stands in plan:203 (696098a's text, unchanged) and in the new clause of plan:75, "a file of the eight names above the temporary directory is looked for".

**4. CARRIED OUT IN PART: the record of what did not reproduce (2.3, 2.7), items:649 and arch:430**
- Both sets are given, each with whose it is. The implementer's conditions are given (items:647, "one run at a time, on the fast cores unless said otherwise").
- The audit's conditions are not: items:649 ends "(that audit's runs)". The audit's own record says "Runs were in batches of two or six small runs at once, load below 1" (wave tank, `reviews/2026-12-14-696098a/audit-block-696098a-followup.md`, B1). The block did not pass that on, so the words have to come from the review.
- arch:430: "… did not come back on the fast cores; in that project the endings that the round's runs had not shown, no end and a pass, were brought about by holding gw0 back at its start".
  - "on the fast cores" hides what items has. The two-wave rates came back on no kind of core (items:649: 90 of 90 with 3.8.0, 44 of 45 with 3.9.0). The usage error's runs without an end did come back on the slow cores (items:653, "no end in 2 of 12").
  - "in that project" points at the zero-base review's project, the last one named, and means the two-wave project.
  - One run had no end with no worker held back (items:649, "14 of 15 (the fifteenth had no end)"). The implementer's report says "only when gw0 was held back"; the document is right and the report is not.
- Neither set is presented as the truth. I found no statement about runs that neither set supports: arch:74 "no end in some runs" is supported by both (4 of 6; 2 of 12).
- Proposed arch:430: "The rates that the review's audit got in a project of one module in each of two waves did not come back on any cores: the internal error in 90 of 90 runs with 3.8.0 and in 44 of 45 with 3.9.0, one unpinned run with 3.9.0 having no end. The runs without an end of a usage error with pytest-xdist 3.8.0 in the project of the zero-base review did not come back on the fast cores or unpinned, and came back in 2 of 12 runs on the slow cores. In the project of two waves, no end and a pass were brought about by holding gw0 back …"

**5. CONTRADICTION BETWEEN PLACES: plan:206 against plan:215, 217 and 212**
- plan:206: "(Which line counts: the state after and the reach of the rule of the five tests; …); and the third point of Which line counts, for a line SURVIVED of a run that is marked".
- plan:215: "Two points more, with the reach of the rule of the five tests (Stray files):".
- The numbering is the block's. In the plan the reach stands under Stray files (212), and the line SURVIVED is the second point (217). The reading also covers a missing "this run" line.
- Proposed 206: "(the state after, under Which line counts; the reach of the rule of the five tests, under Stray files; …); and the point on a line SURVIVED under Which line counts, for a run that is marked or has no "this run" line, is the review's reading of the decision on entries whose lines differ, of which the user was told the same day."

**6. CONTRADICTION BETWEEN PLACES: plan:215 against plan:229**
- plan:215: "and its first line is not one of the first lines of the parts that the end of the check speaks of".
- plan:229 no longer speaks of first lines: "the runs without words of the commit of the check together hold entries 1 to 326".
- Proposed: "and it is not one of the runs without words that the end of the check speaks of."

**7. NO BASIS: plan:221 (block 3.10; plan:216)**
- "Without one: … a file of the eight names, a directory of a check or a tree that is not clean that a state shows, which is dealt with".
- The block has "a file … or a directory of a check …, which is removed before the next part". The tree is added (the script names it, `tests/mutation_records.py:655`) and is not among the reported decisions.
- For a state after, plan:216 says "stop and report", so "without a report" holds only for a state before.
- Proposed: "a file of the eight names or a directory of a check that a state shows, which is removed before the next part, and a tree that is not clean in a state before, which is cleaned (in a state after it is a difference, above); … and a file, a directory or such a tree until a later state before no longer shows it."

**8. WRONG ATTRIBUTION, small: plan:75 and arch:417**
- plan:75: "The procedure as a whole was confirmed by the user on 2026-12-14 …; the reading of that decision for a line SURVIVED of a marked run is the review's".
- arch:417: "… was confirmed as a whole by the user on 2026-12-14, and its reading for a line SURVIVED …".
- The reading is of the decision on entries whose lines differ (4.5), not of the confirmation (4.2). plan:76, plan:206, arch:426 and items:3 have it right.
- Proposed plan:75: "…; the user decided the same day what the review had added, and the reading of the decision on entries whose lines differ, for a line SURVIVED of a run that is marked or has no "this run" line, is the review's, of which the user was told (below)."

**9. CONTRADICTION BETWEEN PLACES, from the block's own wording: plan:190 against plan:201**
- plan:190: "and keeps those of its start when a release comes during it (below); new since the user's decision of 2026-12-12 is that such a change also runs by name".
- plan:201 gives keeping the versions to that same decision: "The versions of the check (the user's decision of 2026-12-12). … the environment of the check is not updated".
- Proposed 190: "…(above); new since the user's decision of 2026-12-12 are that it keeps those of its start when a release comes during it (below) and that such a change also runs by name, …".

**Nits**

10. plan:214: "After a line SURVIVED, those words hold only where a file of the eight names is among the reasons (Which line counts)". The review's reading is stated here with a pointer only. Proposed: "(Which line counts; the review's reading)".
11. plan:218: "reads all of these from the records but the first". It reads the commit too; what it cannot tell is that the commit is the reviewed one. Proposed: "reads all of these from the records, except that the commit is the reviewed one, which whoever starts the parts compares".
12. plan:207: "a directory CHECK of the check … `-m venv CHECK/env-xdist-3.8.0`". The old text said "a new virtual environment". `/root/pytest-waves-check/env-xdist-3.8.0` already exists (arch:419 names it as "not the second environment of the check"), and `venv` keeps what an existing directory holds. Proposed: "a new directory CHECK".
13. items:140: "A second environment keeps pytest-xdist 3.8.0 … (the plan document, §6)" now points at the description of the other environment.
14. arch:417, an unasked deletion. 696098a had "an accepted limit for 0.3.0, as old as 0.1.0, recorded without a test". The clause is gone, though arch:74 keeps "the first two since 0.1.0". arch:434 and 435 do not list this bullet among the in-place corrections.
15. plan:75: "(rejected: starting the check on e2d9689; on 2026-12-14 one more commit and its review came first, below)". The later event stands inside the rejected alternative. Proposed: close the parenthesis after "e2d9689", then "On 2026-12-14 one more commit and its review came before the check (below)."
16. plan:197: "with pytest-xdist 3.9.0 and with 3.8.0, in the second environment of the check". This reads as both runs there. Proposed: "with pytest-xdist 3.9.0 and, in the second environment of the check (How the full check runs), with 3.8.0".
17. arch:3: "…, and what decides how a run ends whose workers raise at the end of their sessions (§3; open item 9)." The clause has no verb. Proposed: add "was recorded".
18. arch:426: "(the last bullet below)". Two bullets list in-place corrections (434 and 435). Proposed: "the last two bullets".
19. items:3: "with corrections in items 11, 13 and 21". Item 13 got a decision (items:205). Proposed: "with corrections in items 11 and 21 and a decision in item 13".
20. items:649: "no end in 3 of 3 runs with 3.8.0 and 2 of 3 with 3.9.0". The third run's ending is not told.
21. items:648 and 653: "gw1 went down" for a worker that exits normally; "ended" fits.
22. items:652 puts "With the return code 4, 3.8.0 has no end" under "Not pytest-waves's to end".
23. plan:214: "a `pytest.ini` that was in the temporary directory for 8 seconds". Proposed: "of the system".
24. `src/pytest_waves/scheduler.py:211`: "whose verdict waits for theirs". Tests have no verdict. Proposed: "for their wave".
25. plan:211 names as "the rule of the five tests" a sentence that also covers "every entry that survived". plan:215 then says "a line SURVIVED is not sent back by it".
26. plan:230 states the implementer's own names (`docs/design/mutation-records/`, `stage-8/`, the record names) under "(the user's decision of 2026-12-14)". The block left the naming to the implementer, and the report lists it as its own decision. Nothing to change if the user confirms.
27. Not recorded: "The audit found no such entry among the 16 that it tried" (3.4). The block does not ask for it in so many words. If wanted, add at plan:212 "(that audit's runs)".

## The other questions of the brief

- **The review's reading.** It is marked as the review's at plan:75, 76, 206 and 217, arch:417, 424, 426 and 433, and items:3. Nowhere is it called the user's decision. It stands unmarked at plan:214 (nit 10) and in the docstring of `tests/mutation_part.py:113`.
- **Rejected alternatives.**
  - 4.4: both are at plan:88, "for the review's reasons, which the user accepted".
  - 4.5: plan:212 and plan:197 each have their "Rejected:". The rule of 2026-12-12 stays readable at plan:197.
- **Figures checked against the list and the sources.**
  - The list has 326 entries with distinct names, each with a space; 12 have `'` and 5 have `"`; only 114 is part of 115.
  - Parts 10 and 13 to 17 hold the `scheduler.py` entries; part 16 is entries 169 to 179.
  - 355 = 326 + 29, and 135 = 34 + 76 + 13 + 2 + 4 + 6.
  - The two files of the narrowed check hold 28 tests.
  - `xdist/dsession.py:209`-`:215` in 3.9.0 and `:298`-`:306` in 3.8.0 fit.
  - The three records named at arch:419 to 421 exist, with the environments the text says.
  - items:138's "1 of 8 … on the fast cores" is right (report-T's table), though the block words it the other way round.
- **How the documents are kept.**
  - Every sentence changed in place is 32206b2's or 696098a's, or states a rule or the present state (arch:39; plan:84, 87, 174, 176).
  - No decision and no rejected alternative is gone; the one deletion is nit 14.
- **Unchanged files.** README.md, CHANGELOG.md and pyproject.toml are unchanged by `git diff`; so are MANIFEST.in, the concept and review documents, and `tests/conftest.py`.
- **Code files.** `tests/mutation_check.py` and `scheduler.py` change in docstrings only.
- **Workflow.** There is one new step, in the job with `documents: true`, plus the comment at the top (lines 5 to 6 and 109 to 112).

## Block items

| Item | Where | Verdict |
|---|---|---|
| 2.1 | `scheduler.py:205-219`; arch:74, 254; items:641, 648, 652, 151 | done |
| 2.2 | `scheduler.py:209-213`; arch:74; items:641, 648, 649 | done |
| 2.3 | items:644, 645, 649, 650; arch:74, 430 | done; the record of the two sets in part (finding 4) |
| 2.4 | `scheduler.py:196-203, 213-215`; arch:74, 254; items:651, 151 | done |
| 2.5 | arch:74; items:650, 652, 655 | done (the alternatives bullet, items:656, is unchanged) |
| 2.6 | items:138; arch:98, 431 | done |
| 2.7 | arch:74; items:646, 653 | done |
| 2.8 | arch:419, 432; plan:214 | done |
| 3.1 | plan:201 | done |
| 3.2 | plan:207, 201; arch:419-421 | done (nits 12, 13) |
| 3.3 | plan:207-209, 211, 218 | done (nit 11) |
| 3.4 | plan:215-217, 212-213, 197, 229 | done, but for findings 5 and 6 and nit 27 |
| 3.5 | plan:214, 208; `tests/mutation_part.py:98-121` | done |
| 3.6, documents | plan:195, 196, 199, 207, 174; CLAUDE:25 | done |
| 3.7 | plan:206, 193, 75; arch:417, 424, 435; items:3 | in part (findings 1, 2, 8) |
| 3.8, line 188 | plan:190 | done (finding 9) |
| 3.8, line 207 and the three directories | plan:210, 207, 208, 211; CLAUDE:19 | plan done; CLAUDE:19 in part (finding 3) |
| 3.8, lines 197, 201, 212, 210 | plan:199, 203, 229, 227 | done |
| 3.8, lines 86 and 75 | plan:87, 75 | done |
| 3.8, 1970 minutes | CLAUDE:25; plan:176 | done |
| 3.8, `mutation_check.py` 28-29 | `tests/mutation_check.py:28-29` | done |
| 3.8, open items 458, 168, 5, 3; arch 3, 254, 39 | items:459, 168, 5, 3; arch:3, 254, 39 | done |
| 3.8, arch 143 | unchanged, as asked | done |
| 3.9 | arch:426-435; plan:76; arch:3; items:3 | done (nits 17, 18, 19) |
| 3.10, documents | plan:219-226, 229, 242 | done (finding 7) |
| 3.11 | plan:230, 87 | done |
| 3.12 | plan:231-242, 84, 87; `docs/design/part_trials.py` | done |
| 4.1 | items:655; arch:74, 426, 430; plan:76 | done |
| 4.2 | plan:206, 199, 207, 201 | done |
| 4.3 | arch:426; plan:75, 76 | done |
| 4.4 | plan:88, 87; arch:426, 429 | done |
| 4.5 | plan:206, 216, 212, 207, 221-226, 197, 230, 231 | done |
| 4.6 | `.github/workflows/tests.yml`; plan:174, 176; CLAUDE:25; items:205; arch:429 | done |
| 5, not in this commit | no `docs/design/mutation-records/`; plan:76; arch:426 | done |
| 1.x where the documents repeat them | plan:208, 210, 214; arch:428; `tests/mutation_check.py:65-69` | agree with the docstring of `tests/mutation_part.py` |

## Not checked

- The implementer's counts of its own runs and trials, beyond agreement between the documents and its report.
- The code of the three scripts, beyond the docstrings, `main()`, the marking function and the process list of `tests/mutation_part.py`, and the part of `tests/mutation_records.py` behind finding 7.
- The development version of pytest-xdist; only the installed 3.8.0 and 3.9.0 were read, at the cited lines.
- The conditions of the zero-base review's "4 of 6".
- The wave tank on GitHub; I read the local copy only.
- Document text outside the diff, except where a changed line points to it.

My working files are in `$SP/r288/D/`; nothing was written elsewhere.
