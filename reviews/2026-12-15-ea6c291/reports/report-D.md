# Review of the documents of ea6c291 against `prompts/2884f2d-followup.txt`

Almost every document item of the block is carried out. These are the problems:
- A settled rule is now contradicted by a sentence that the implementer added.
- Several of the implementer's own choices are labelled "the user's decision of 2026-12-15".
- One requested qualifier is missing at the exit code.
- The plan gives two measures and two STALE outcomes.
- The records-script trials of section 2 did not join the plan's list.
- One statement about exit code 3 is wrong.

I ran no tests, no mutation check and no script. Line numbers are those of ea6c291. Short names:
- **plan** = `docs/design/pytest-waves-architecture-plan.md`
- **arch** = `docs/design/pytest-waves-architecture.md`
- **items** = `docs/design/pytest-waves-architecture-open-items.md`
- **part** = `tests/mutation_part.py`
- **rec** = `tests/mutation_records.py`
- **trials** = `docs/design/part_trials.py`

## Findings, most serious first

**F1. CONTRADICTION of a settled rule: plan:199 and plan:201 against plan:223 and plan:224 (2.11, third bullet; the implementer's "control ok" decision)**
- plan:199 is under "What a full check is (the user's decision of 2026-12-12…)": "A part that is cut off, by the limit of two hours or by a restart, keeps the lines that it printed. Its entries without a line run by name, in one run of the script, which has its control run and a record of its own (below)."
- plan:201: "Rejected: … running a cut part again whole, which would be cut again at the same entry if the part is too long."
- plan:223 adds "or that is missing", which is new in ea6c291: "Without one: a control that failed, that is `ok` and does not give the number of tests, or that is missing, after which no line of that run counts, the cause is found and the part runs again".
- plan:224 is the new sentence: "the entries of a run without words that have no line there, …, when its control is `ok` (a part whose control failed or is missing is named above, until it has run again)".
- The code does what plan:223 and plan:224 say: rec:1287 `if run.words or not run.control_ok: continue`, and rec:1235-1244 name the part until a later run with the same `arguments` has a good control.
- So a part cut off by a restart before the line of its control gets two instructions: run its entries by name (199) or run the part again (223), which 201 rejects.
- If the entries are run by name as 199 says, the control stays named for ever, since a run by name has other arguments.
- The block described the rule without the condition, though it said "as the script has it". The report lists the sentence only under "Differed from the block".
- The user decides, because 199 is the user's rule (CLAUDE.md: contradicting a settled rule is not done this way).
- Options:
  - (a) Make the script follow 199, and drop "or that is missing" and "when its control is `ok`".
  - (b) Recommended: add to 199 "A part cut off before the line of its control has no line; it runs again as a part, since none of its entries ran" (with the user's decision), and limit 201's rejection to a part cut off after its control.

**F2. WRONG ATTRIBUTION: the implementer's own choices tagged "(the user's decision of 2026-12-15)" (block 0 "They stay yours in the documents (3.1)"; report "Decisions I settled myself")**
- **(a) plan:208**: "…which `git status` does not show; the command of a part looks for both (the user's decision of 2026-12-15)."
  - Block 1.9 offered two ways: "Say in the docstring that a clone made for the check has neither, or look for them". Choosing to look for them is the implementer's ("hidden files are searched for").
  - Proposed: "…looks for both (what a clean tree does not see: the user's decision of 2026-12-15; that the command looks for both is the implementer's choice of the two that the review gave)".
- **(b) plan:209**: "Its exit codes (the user's decision of 2026-12-15): … 3 …; 4 …".
  - Block 1.8 left the numbers open; 3 and 4 are the implementer's.
  - Proposed: "(the user's decision of 2026-12-15; the numbers 3 and 4 are the implementer's)".
- **(c) plan:209**: "the mark `| ` in front of it, which no line of the script has (the user's decision of 2026-12-15)".
  - Block 1.10 said "say which mark", so the mark itself is the implementer's.
  - Proposed: append "; the mark is the implementer's".
- **(d) plan:211**: "first writes the mark ` <<the line was cut here>>` … and so does a run before it writes again after a write of its own that failed; … (the user's decision of 2026-12-15)."
  - The text of the mark is the implementer's.
  - The clause about a failed write came from the implementer's own second review ("Differed from the block").
  - Proposed: mark both as the implementer's.
- **(e) plan:221**: "How it reads a record (the user's decision of 2026-12-15). … (a sample and a "this run" line whole, …)" and "…it stops at a `--part` that it refuses, and such a run holds no entry."
  - "Only whole" is the implementer's choice.
  - "A `--part` that the check refuses holds no entry" is 2884f2d's own decision, which block 0 said stays the implementer's.
  - 2.8 and 2.13 are corrections under existing rules, not 4.7 points.
  - Proposed: tag those clauses "the implementer's" or "since 2026-12-15".
- **(f) plan:209**: "A process of a check or of the script is told by what it runs (the user's decision of 2026-12-15): … and neither is `docs/design/part_trials.py`, which runs the code of the script for a trial, so that no trial runs beside a part or beside another trial."
  - 1.3 itself is a correction under the existing rule; 4.7 lists only "what 1.3 leaves untold".
  - The helper not being told is the implementer's choice ("Counting them is the stricter alternative"). It stands unmarked under the user's tag, and the stricter alternative is recorded nowhere.
  - Consistency with block 1.7: there is no conflict. 1.7's "tell such a run" is about the records, and the state's "(given by docs/design/part_trials.py tempdir)" with rec:381-385 does that. This sentence is about the process list.
  - Proposed: "(since 2026-12-15; what this leaves untold, the user's decision of 2026-12-15)" and, after the helper clause, "(the implementer's choice; counting it as a run of the script is the stricter one, left to the user)".

**F3. CARRIED OUT IN PART: 2.12, third bullet ("Plan lines 225 and 229 get "with the versions of the check and not started with the option"")**
- plan:231 got it. plan:227 did not: "Its exit code speaks of the verdicts: 0 when the runs without words hold every entry of the list, …".
- The same wording stands in rec:6-7 ("0 when the runs without words hold every entry of the list").
- The code counts only runs in the rules (rec:960-965).
- Proposed for plan:227: "0 when the runs without words of the commit of the check, with its versions and not started with the option, hold every entry of the list, …". Make the same change in rec:6.

**F4. CONTRADICTION: the measure (2.12, second bullet)**
- plan:225 has the new measure: "the run without words that started first, …, neither started with the option nor a trial".
- plan:219 still says: "and that `pip list` is the same as in the part that started first."
- plan:228 still says: "The part that started first is the measure of all the others, so a check that is started again … is a new check".
- Proposed:
  - plan:219: "…is that of the measure (the script of the records, below)".
  - plan:228: "The measure (above) is that of all the others, …".

**F5. CONTRADICTION, from the block's own words in 2.1: plan:200 against plan:225**
- plan:200: "A line STALE counts as a line (the user's decision of 2026-12-15): alone it gives the entry the verdict STALE".
- plan:225: "Three kinds of entry get no verdict from it and are reported…: …; and an entry with a line STALE (since 2026-12-15)."
- The code (rec:985-987) reports such an entry with no verdict, as "(the verdict of its lines that count: STALE)".
- Proposed for plan:200: "alone it gives its lines the verdict STALE, with which the entry is reported (below); with a line of another verdict the lines differ…".

**F6. CARRIED OUT IN PART: 3.5, last sentence ("The trials of this block (5) join the list")**
- Trials (i) to (r) for section 1 were added (plan:243-252).
- The records-script list (plan:254) only gained "on records that the script of the part of the same commit wrote". None of the cases of 2.1 to 2.13 was added, including the three that block 5 names: "a record that fills inside a marked "this run" line, one that fills inside a time, and one that fills inside a `command:` line outside a quote".
- plan:240 (f) adds only the `.git/info/exclude` case. The assume-unchanged and skip-worktree cases that the report ran (f8, f9) are missing.
- Proposed: add the section-2 cases to plan:254, and those two files to (f).

**F7. WRONG FACT: exit code 3 (1.8)**
- plan:209: "3 a failure of the script itself, such as a record that cannot be written, after which it has ended the processes of the part as the handler does and said what failed without a traceback".
- arch:440: "The script's own failures exit with 3, after the processes of the part are ended".
- part:135-138: "…and exits with 3, as for any other failure of the script itself."
- In the code, `main()` (part:346-349) runs `traceback.print_exc()` and returns 3 without `_end_processes()`. That path is reached by any failure outside the loop of the part: the first sample (part:769), `Popen` (part:770), and the state before, alone or after (part:414, 418, 833).
- Block 1.8 asked for no traceback only "where the cause is the file of the record".
- Proposed for plan:209: "3 a failure of the script itself: where the record cannot be written, or anything fails while the check runs, it has ended the processes of the part as the handler does and said in one line what failed, without a traceback; any other failure prints its traceback as well".

**F8. WRONG ATTRIBUTION: a decision of 2026-12-14 is no longer named (plan:207)**
- 2884f2d had "the names and the search of the records" among the points of 2026-12-14. ea6c291 has only "the search of the records".
- The block of 696098a, 4.5, decided on 2026-12-14: "The names of the records, the search of them before the commit, …". Its 3.11 gave the rule: names that pytest does not read and no `:`.
- Block 3.1 asked only to say at plan:230 that the names themselves are the implementer's. plan:232 now attributes the naming rule to no one. arch:433 still has "with the names that they get".
- Proposed:
  - plan:207: "the rule for the names of the records and their search".
  - plan:232: "(the user's decision of 2026-12-14, with the rule for their names; the names of the directory and of the records below are the implementer's)".

**F9. CARRIED OUT IN PART: 3.6, items line 652**
- The 3.8.0 ending still stands under "Not pytest-waves's to end": "…; 3.8.0 takes it for a worker that exited normally, and its run has no end, as with the return code 0 (above)."
- Proposed: move it to items:648 ("…with the return codes 0, 1, 3 and 5, and 4 under 3.8.0: no end").

**F10. CONTRADICTION: a "now" of 2884f2d that moved (arch:426)**
- arch:426: "the procedure of the full check is the user's as the plan document has it now".
- 2884f2d wrote this sentence; it is not in 696098a. "Now" now includes the 2026-12-15 rules. plan:207 made the same correction ("as it then stood").
- Proposed: "as the plan document had it then (2884f2d)".

**F11. WRONG FACT, small: arch:437 against block 0**
- arch:437: "…and every item of the round of 2884f2d carried out."
- Block 0: "…carried out, its 3.7 in part (3.1)".
- Proposed: add ", its attribution of the procedure in part".

**Nits**
- **N1.** 4.1 in the plan. plan:77 says "…the full check follows the review of this commit, on the user's go." without "as the user decided" and without "rejected: starting the check on 2884f2d", which plan:75 and plan:76 gave for their order decisions. 4.1 and its rejected alternative stand only in arch:437.
- **N2.** plan:207 says "each of which says "the user's decision of 2026-12-15" below". Three 4.7 points do not:
  - plan:223 "(these since 2026-12-15)", for another split;
  - plan:225 "(since 2026-12-15)", for two lines in one second;
  - plan:211, the parenthesis on the `--state` form and "that the two agree is not checked" (1.7), which has no tag.
- **N3.** Implementer's decisions that are documented nowhere:
  - arguments with control characters are refused (part:434-435);
  - error output of `git status` counts as "not read" and so refuses a start (part:650-651). plan:211 and part:153-155 list only three ways.
  - the early handler (part:398-408): between taking the lock and starting the check it writes "cut off by signal N" and exits with 128 + N, with no state after. That differs from part:103-111, and part:131-133 does not cover it.
- **N4.** Block 1.9, third bullet: plan:212 "which are `/tmp` and `/`, since the command takes `TMPDIR` out" got no word on when the directory is not `/tmp`. Block 1.7, "the plan says how the script tells it": plan:211 says only "whether `docs/design/part_trials.py` gave it", not that the helper sets the directory in the script's code.
- **N5.** plan:239: "Each condition is taken away again before the next run." against trials:40-41: "one out-of-memory kill more (which stays)". The code never writes `vmstat` back.
- **N6.** plan:223 lacks "a run without a state before" among the reports (rec:1209-1211 reports it). For a tree or a process in either state it names only "a run started with the option", while the code (rec:1159, 1180, 1187) and rec:68-71 treat trials alike.
- **N7.** arch:443 "Corrected in place of what 2884f2d wrote: … (`CLAUDE.md`; the plan document, §6); and smaller wording of … open items 9". The plan:204 sentence was 696098a's: it is a rule, so correcting it in place is right, but the label is wrong. Open item 9 (items:140) got a dated note, not an in-place correction.
- **N8.** The search of CLAUDE.md "When changing the documents", step 1: two dated records keep the "above" of 3.2 with no note. arch:403: "One such file left above the temporary directory during a part would make them fail…". plan:74: "four cases depend on the files above the temporary directory".
- **N9.** Wording:
  - arch:3 "or the conditions of a run to no one" is unclear.
  - arch:440 "A second run on a record that another run writes holds no lock" is unclear.
  - part:31 "tests/mutation_records.py reads the records of this form only." stands in the paragraph of the second form.
- **N10.** trials:21-22 and plan:237 "…exits with 3": the helper's watchdog now shares 3 with the script's own failure.
- **N11.** arch:439 (e) omits that in the round of 2884f2d the `tox.ini` fell into the control's run. The worker report of 2884f2d records that as a difference.

## Attribution

The 4.7 points are given to the user in these places:
- plan:207: "and the user confirmed the same day the points with which that review settled what the rules left open, each of which says "the user's decision of 2026-12-15" below".
- plan:77: "applies the rules as the user decided and confirmed them: …, and the readings that the review settled (§6)".
- arch:437: "and the user confirmed the points with which the review settled what the rules left open".
- items:3: "the procedure of the full check, which the user completed the same day".
- Per point in plan §6, each tagged "the user's decision of 2026-12-15":
  - 198 (2.10)
  - 209 (1.4 refusal, 1.3, 1.10, 1.2, 1.8)
  - 211 (1.4, clock, cut mark)
  - 213 (2.2)
  - 216 (2.7, 2.6, the 2.11 reading "which is the review's reading of the decision before it", the trial)
  - 217 (2.7, 2.12 fifth bullet)
  - 221 (2.4)
  - 225 (measure)
  - 227 (2.3)
  - 208 (hidden files)
- The commit message says the same.

With the confirmation that the coordinator relayed, this is right except N2, which is inconsistent, and F2, which goes beyond 4.7.

The 4.2–4.6 decisions are named with their rejected alternatives:
- 4.2: plan:200
- 4.3: plan:216
- 4.4: plan:220
- 4.5: plan:209
- 4.6: plan:224

The review's reading of a line SURVIVED stays the review's at plan:75, 207, 215 and 218; arch:417, 424, 426, 433 and 443; and items:3. No new text gives it to the user. part:182-184 states it unmarked, unchanged since 2884f2d.

The implementer's own decisions:
- Marked as the implementer's: plan:228 ("the implementer's choice of the two that the review gave") and plan:232 (the names).
- The rest are unmarked or tagged as the user's (F2).

The 2026-12-12 points are named at plan:207. The 2026-12-14 points are named at plan:207, except "the names" (F8).

On the implementer's rule-touching decisions:
- Exit codes 3 and 4: documented in plan:209 and part:7-12. Not a public name, and consistent with 1.8. The numbers are over-attributed (F2b), and the plan's description is wrong (F7).
- Form 3 and its marks: documented in plan:209 and plan:211, part:18-22 and rec:11-12. Consistent with 1.8 and 1.10. Over-attributed (F2c, F2d).
- Control characters: undocumented (N3); no rule changed.
- Hidden files: documented. A stricter reading of a clean tree, within 1.9's options. Over-attributed (F2a).
- "Control ok": documented. Contradicts the settled rule of plan:199 (F1), so the user decides.
- part_trials runs not told: documented at plan:209 and part:93-96. Consistent with 1.7 (see F2f). Unmarked as the implementer's, and the alternative is not recorded.

## Table

| Item | Where at ea6c291 | Verdict |
|---|---|---|
| 0, BROKEN part runs again: say so | plan:198 | done |
| 1.1 | arch:440; plan:77; part:921-926 | done |
| 1.2 | plan:209; part:9, 33-38 | done |
| 1.3 | plan:209; part:88-101; trial (k) plan:245 | done; F2f |
| 1.4 | plan:209, 211, 217; part:86, 111-113, 153-156 | done; N3 |
| 1.5 | plan:211; part:105-111 | done |
| 1.6 | plan:211; (n) plan:248 | done |
| 1.7 | plan:209, 211, 216, 217; part:65-72; trials:24-28 | done; N4 |
| 1.8 | plan:209, 211; part:7-12, 33-45, 135-140 | done; F7, F2b, F2d |
| 1.9 clock / hidden files | plan:211; part:163-165 / plan:208, 209; part:77-80, 156-158 | done; F2a |
| 1.9 docstring and `/tmp` | part:65-72, 124-131; plan:209, 211 | in part (plan:212, N4) |
| 1.10 | plan:209; part:20-22 | done; F2c |
| 2.1 | plan:200, 223, 224, 225 | done; F5 |
| 2.2 | plan:213 | done |
| 2.3 | plan:227 | done |
| 2.4 | plan:221, 227; rec:32-56, 84-89 | done; F2e |
| 2.5 | plan:231 | done |
| 2.6 | plan:216, 224 | done |
| 2.7 | plan:216, 217, 221; rec:50-56 | done |
| 2.8 | plan:221 | done; F2e |
| 2.9 | plan:222, 223 | done |
| 2.10 | plan:198 (pointer at 224) | done |
| 2.11 | plan:216, 220, 224; rec:68-71 | done |
| 2.12, first bullet | plan:222, 223 | done |
| 2.12, second bullet | plan:225 | done, but F4 |
| 2.12, third bullet | plan:225, 231, 195 | in part (F3) |
| 2.12, fourth bullet | plan:225 | done |
| 2.12, fifth bullet | plan:217, 223 | done |
| 2.12, sixth bullet | plan:228 | done |
| 2.13 | plan:221; code | done |
| 3.1 | plan:207, 75, 232; arch:417, 424, 435 | done; F8 |
| 3.2 | CLAUDE:19; plan:75, 204; rec:110 | done; N8 |
| 3.3 | items:649, 653; arch:430 | done |
| 3.4 (all eight bullets) | plan:216, 191, 223, 219, 198, 215, 212, 223 | done |
| 3.5, (b)/(d) addressing; pgrep; (e) copies and helper; records of the helper | plan:233, 236, 239; trials:43-45, 76, 154 | done |
| 3.5, trials of 5 join the list | plan:243-252 for part; plan:254 for rec | in part (F6) |
| 3.6: plan 207; items 140; arch 417; plan 75; arch 3; arch 426; items 3, 649, 648/653; scheduler | plan:208; items:140; arch:417, 443; plan:75; arch:3, 426; items:3, 649, 648, 653; scheduler.py:211-212 | done |
| 3.6, items 652 | items:652 | in part (F9) |
| 3.7 | arch:3, 437-443; items:3; plan:77 | done; F11, N1 |
| 4.1 | arch:437 | done; N1 for the plan |
| 4.2–4.6 | plan:200, 216, 220, 209, 224 (each with Rejected) | done |
| 4.7 | plan:207, 77; arch:437; tags in §6 | recorded as the user's; N2, F2 |
| Not in this commit | no `docs/design/mutation-records/` | done |
| README, CHANGELOG, pyproject.toml, workflow | `git diff --stat` empty | unchanged |

Kept documents:
- No rejected alternative was removed: the counts per file are 20→25 (plan), 1→2 (arch) and 85→85 (items), and none of the old ones is missing.
- Every sentence changed in place is 2884f2d's, or states a rule or a procedure.
- items:140 (696098a's sentence) got a dated note.
- Commit metadata: fixizer, no trailer, parent 2884f2d.

## Not checked

- No tests, no mutation check, no document scripts, no scripts at all.
- The implementer's trial records (`/root/pytest-waves-check/trials/r3/ea6c291/`) and CI run 49504161198.
- items:649 "whose third run ended with the internal error, gw0 having been ready first after all": the logs of those runs are not among what I could reach.
- arch:439 was checked only against `r288/worker-report-2884f2d.md`, and arch:430 against items:649 and 653.
- The code was read only where a document makes a claim. Not every path of `_items`/`_runs` was checked.
- The wave tank's 2026-12-15 reports and cases, beyond the definitions of M04 and n5.
- The source of pytest-xdist.

My working files are in `$SP/rea6/D/`.
