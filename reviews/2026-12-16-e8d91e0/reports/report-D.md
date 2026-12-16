# Review of the documents of e8d91e0 against `prompts/ea6c291-followup.txt`

**Verdict.** Every item of the block's sections 3 and 4 is carried out. Section 3.5 (N1 to N11) is fully done. For sections 1, 2 and 4, plan §6 and the docstrings describe what the code does, with these points checked against the code:
- form 4 and its key `HIDDEN`;
- exit codes 2, 3, 4 and 128 + N, and 5 for the helper's watchdogs;
- `LIMIT = 60`, `setpriv --pdeathsig KILL` started from the waiting thread with `killpg` at the limit, and the refusal without `setpriv`;
- the hidden-files rule (`git ls-files -v` plus `--others --ignored --exclude-standard --directory`, minus `__pycache__/` and `src/pytest_waves.egg-info/`);
- `_say` and `_own`, which never wait for the output;
- the text of the late-signal line and of the failure line;
- the six new helper commands.

The errors are in the record of the last round (arch §7) and in how dated records were corrected. Attribution has small problems.

I read only, and ran nothing but `git` and one Python check of the pipe-reopen claim; my files are in `$SP/re8/D/`. Line numbers are those of e8d91e0. Short names: plan, arch, items (the three design documents), part, rec, trials (the three scripts), report (`re8/worker-report-e8d91e0.md`).

## Findings, most serious first

**1. WRONG FACT and WRONG ATTRIBUTION: arch:447 (block 3.6, the record of the trials of the round of ea6c291)**
- arch:447 says: "and on the review's 110 cases of 2884f2d, three exit codes changed, as the fixes intended."
- These 110 cases are not the review's, and the comparison was not with 2884f2d.
  - They are the implementer's own records review in that round. `rea6/worker-report-ea6c291.md:130`: "rerun the ~110 reviewer cases against f530849's reader"; `:132`: "Three exit codes changed as the fixes intended".
  - `/root/pytest-waves-check/trials/r3/review-cases/{old,new}` hold the 110 cases. Three exit codes differ: `cut-this-run-unmarked-state-no-mark` 0→2, `glued-failed-line` 0→2, `stale-in-3.8.0` 0→1.
  - The "old" reader read form-3 records and printed "no run without words". The reader of 2884f2d does neither: it has no form and no such text.
  - The old reader's checkout is `b6bb4735…`, which is not 2884f2d.
  - The review of 2884f2d had 230 cases (`r288/report-R.md:104`).
- Proposed: "and on the 110 cases of its own review of f530849, read with the script of f530849 and with the fixed one, three exit codes changed, as the fixes intended."

**2. CONTRADICTION, and DELETED WHAT HAD TO STAY: arch:445 against arch:426, arch:433 and arch:452 (block line 5: "dated records get dated notes; what ea6c291 itself wrote is corrected in place")**
- arch:445 says: "The records above stay as written, except what ea6c291 itself wrote, which is corrected in place (the last bullet below)."
- But two sentences that 2884f2d wrote were rewritten in place (checked with `git show 2884f2d:…architecture.md`, lines 426 and 433):
  - arch:426 "as the plan document has it now" became "as the plan document had it then (2884f2d)".
  - arch:433 "with the names that they get" became "with the rule for their names (the user's decision of 2026-12-14; the names themselves are the implementer's)".
- arch:452 files both under "Corrected in place of what ea6c291 wrote". Three of its other items are also not ea6c291's own:
  - "an ending of 3.8.0 under the endings that pytest-waves does not end (open item 27)": 2884f2d put it there (its items:652), and it now has a dated note at items:648, so it was not corrected in place.
  - The plan's "part that started first" (old plan 219 and 228) is 2884f2d's text. It is a rule, so changing it in place is right, but it is not "what ea6c291 wrote".
- Proposed: keep 2884f2d's words and add dated notes:
  - arch:426: "as the plan document has it now (2026-12-15: as it had it then, at 2884f2d)";
  - arch:433: "with the names that they get (2026-12-15: the rule for their names is the user's decision of 2026-12-14; the names themselves are the implementer's)".
  - In arch:452, list these two, and the 3.8.0 ending, under "with dated notes, in what 2884f2d wrote".
- If the user prefers report-D's replacement wording in place (F10 proposed it), arch:445 must at least say "…except what ea6c291 itself wrote, which is corrected in place, and two clauses of the record of the review of 696098a, which 2884f2d wrote, as the review asked".

**3. WRONG FACT: arch:447 (block 3.6)**
- arch:447 says: "Each point of the round was tried with the scripts of ea6c291 and of 2884f2d, and each failed with those of 2884f2d and passed with those of ea6c291." It also says: "on 88 cases made from real records, … each as the rules give it".
- Case 2.12a (N05: a part run again and cut off before its control) gave exit 0 with ea6c291 and with 2884f2d. Source: `/root/pytest-waves-check/trials/r3/ea6c291/cases-table.txt`, "rules: part 2/3 holds entries 2 and 3, named to run again; exit 1 / new: exit 0".
- Plan:200 gives 1, as the user's decision of 2026-12-15 (4.1) upheld. The report's table shows "my 2.12a | 0 | 1".
- Proposed: "…each as the rules give it but 2.12a, a part run again and cut off before its control, which gave exit code 0 where What a full check is gives 1 (the reading of ea6c291 that the user's decision of 2026-12-15 rejected, above)…".

**4. CONTRADICTION, small: when a traceback is printed (block 1.5: "say … when a traceback is printed")**
- The usage (part:10-14) says: "whose traceback stands in the error output, but when the record cannot be written or the ending of the failure fails itself".
- Plan:210 says: "3 a failure of the script itself, which it says in one line, with its traceback in its error output unless the record could not be written". part:192-194 says the same.
- The code (`_Ending.fail`) skips the failure line, the state after, the output line and the traceback when the failure line's write raises something other than `RecordError`. That is the helper's `failinside` case.
- Plan:210's "the record gets … the line "tests/mutation_part.py failed: ..." and the state after" also needs this exception.
- Proposed for plan:210 and part:192-194: "…with its traceback in its error output unless the record could not be written or the ending of the failure failed itself, after which it may say nothing…"

**5. WRONG ATTRIBUTION, small: plan:209 (block 3.1: "the search for files marked assume-unchanged or skip-worktree … which untracked files count is the user's, 1.4")**
- Plan:209 says: "That the command of a part looks for them, rather than the clone being said to have none, is the implementer's choice of the two that the review gave."
- "Them" now covers the untracked files that git ignores as well. Refusing those is the user's decision (1.4, x4 refused).
- Proposed: "That the command of a part looks for the files marked so, rather than the clone being said to have none, is the implementer's choice of the two that the review gave; that it finds the untracked files that git ignores follows from the user's decision above."

**6. WRONG ATTRIBUTION, ambiguous: plan:228 (the report, "What differed from the block")**
- Two additions carry only a "since" tag:
  - "…and, since the review of ea6c291, a copy made before the check started, which reads as a run that did not start, and a line cut inside a character)";
  - "…and so are two runs at two places of a record of which one did not start its check (since the review of ea6c291); the user's decision of 2026-12-15)".
- Both are the implementer's, the second from its own amendment review. The second sits inside a parenthesis that closes with the user's tag, so it reads as the user's.
- Proposed: "(the implementer's, since the review of ea6c291)" at both.

**7. CARRIED OUT IN PART, NIT: rec:104-110 (block 2.7, third point; CLAUDE.md "find every place")**
- rec:104-110 still says: "and over all records: whether the runs without words together hold every entry of the list, … whether every name of the list has a line that counts and no line has a name that the list lacks".
- The usage, plan:228 and the output line were narrowed; this place was not.
- Proposed: "whether the runs without words of the commit of the check, with its versions, neither started with --start-anyway nor a trial, together hold every entry …, and no line of a run of the commit of the check, but those started with --start-anyway and the trials, has a name that the list lacks".

**8. NITs**
- **(a) Plan:209 and arch:448.** Plan:209 says "without it no part starts (the user's decision of 2026-12-15)"; arch:448 says "without `setpriv` a part does not start". `--start-anyway` still starts one. Proposed: "without it a part refuses to start".
- **(b) Plan:247 (l).** "a command of the state that cannot be run (`git` not on the PATH)" does not say that the PATH keeps `setpriv`. The report: "Trial (l)'s directory without git now holds `setpriv`, so that only git is missing."
- **(c) Plan:257 (v).** "(since the review of ea6c291; until then by a tool of the trial's own)": (v) is new, so "until then" refers to nothing. Proposed: "(the comparison with the script of ea6c291, which `inject` cannot patch, by a tool of the trial's own)".
- **(d) "First way".** Plan:210 says "with `select` alone, the first way"; arch:448 says "since `select`, its first way". The block named "a descriptor of its own" first, so these read as the block's first way. Say "the way first tried, in a local commit".
- **(e) Arch:445, "each with a record that shows it".** The git variables were shown "at unit level" (block 1.6), and 1.5 had "Cases of your own". Proposed: "most with a record that shows it".
- **(f) Arch:447 (b).** It does not say that the cut-off by the time limit of this environment, which plan (b) names first, was not made in that round. Only b2 to b5 are in `trials/r3/ea6c291/records/` and `parts.sh`.
- **(g) Plan:241 (f).** "…when a clone after `pip install -e .` … was tried as well, which starts…" records a run inside the description of a trial; the next commit records those runs.

## Attribution and dates
- **4.1** is at plan:200, with its rejected alternative and "as ea6c291 did", and at plan:224-225 and arch:445.
- **4.2:** every point is tagged "the user's decision of 2026-12-15", and each named rejected alternative is present:
  - plan:210 (1.1, 1.7);
  - plan:209 (1.4, `.claude/settings.local.json`);
  - plan:201 (both 2.1 failure points, 2.6);
  - plan:222 (1.6 fourth point, 2.4);
  - plan:212, 197, 221 (1.3, 1.6);
  - plan:224, 226 (2.1, 3.8.0, 2.3).
  - Plan:208 says these decisions are tagged "as well". No rejected alternative was removed: plan 25→36, arch 2→3, items 85→85.
- **The implementer's own choices are marked**, except findings 5 and 6:
  - plan:212: 60 s, `setpriv` from the waiting thread, `killpg`, the late-signal line, the cut-mark text and its write after a failed write;
  - plan:210: the two ways of the output, the closing note on terminals, the refusal of command lines, the numbers 3 and 4, the mark;
  - plan:222: whole lines, and `--part` "since 2884f2d".
- **The rule cited for the helper commands** exists:
  - plan:90 ("What the procedures of the project rely on is in its own repository: … how the command of a part is tried", the user's decision of 2026-12-14);
  - plan:234 ("`docs/design/part_trials.py`, the project's own helper for what takes more than a few commands; … the reviewer's tools are no part of them");
  - origin: block 696098a, 3.12 and 4.4. Arch:450 cites it fairly.
- **Plan:221** puts the records script's "`git status` that writes to its error output read as not read" under "(the user's decisions of 2026-12-15)". The report lists it as differing from the block. It follows from "read as the command of a part reads it" (an earlier decision) plus 4.2, so it is acceptable.
- **Earlier decisions** (2026-12-12, 2026-12-14 including "the rule for the names of the records", the first set of 2026-12-15) are named at plan:208, plan:233 and arch:433. The review's reading of a line SURVIVED stays the review's (plan:208, 219; arch:426, 433).

## The implementer's two questions
- **Q1 (when a failed control stops being named).** The documents state (b), and the code does (a).
  - Plan:224: "A control is named until its part has run again with the versions of its run and not with the option".
  - Plan:225: "(…, is named above, until it has run again)".
  - rec:93-95: "…is named until the part has run again."
  - The code (rec:1394-1403) clears the control only after a later run with a good control, of the commit of the check and no trial.
  - The sentence dates from 2884f2d. Choosing (a) changes an approved sentence, so the user decides.
- **Q2 (a script failure with no control line).** The documents state (b), and the code does (b).
  - Plan:201: "So does a part whose check ended with an exit code before the line of its control … A part whose script failed after the line of its control is reported to the user…"
  - Plan:224 reports only "a run whose script failed after the line of its control".
  - rec:96-97 says the same.
  - The code reports only when there is a control line (rec:443-448, 1271-1273).
  - Choosing (a) would widen the user's decision of 2026-12-15 (2.1). The plan's own reason for the report, "since the same script runs every part", supports (a).

## Table

| Block item | Where carried out (e8d91e0) | Verdict |
|---|---|---|
| 1.1 | plan:210, 212; part:34-45, 182-186; arch:448 | done; 8d |
| 1.2 | plan:210; part:8-9, 45-51 | done |
| 1.3 | plan:209, 210, 212, 221, 256; part:113-114, 151-165, 262-264; CLAUDE.md:25; rec:527-534 | done; 8a |
| 1.4 | plan:209, 210, 212, 241; part:99-107; rec:13-14 | done; 5 |
| 1.5 | plan:210, 257; part:10-14, 188-201; arch:448 | done; 4 |
| 1.6, points 1 to 7 | plan:212 (1, 2); plan:210 and part:8-10 (3); plan:222 and part:255-260 (4); plan:210 and part:118-119 (5); plan:210, 212 and part:219-220 (6); plan:197, 210, 215, 221, 260, part:66-70, rec:115-118 and list:35-37 (7) | done |
| 1.7 | plan:210, 217, 223, 234, 238, 240, 246, 259; trials:15-20, 34-36, 46-48, 66-71 | done |
| 2.1 | plan:200, 201, 224, 225; rec:89-102 | done; Q1, Q2 open |
| 2.2 | plan:228; rec:119-123 | done; 6 |
| 2.3 | plan:226; rec:64-68 | done |
| 2.4 | plan:217, 222, 224; rec:100-102 | done |
| 2.5 | plan:217, 223; rec:84-85 | done |
| 2.6 | plan:201, 224, 226; rec:85-87 | done |
| 2.7 | plan:222 (points 1, 2, 4); plan:228, rec usage and output (point 3) | in part; 7 |
| 3.1 | plan:209, 210, 212, 222 | done; 5 |
| 3.2 | plan:220, 228, 229, 201; rec:6-11 | done |
| 3.3 | plan:241, 254-259, 260, 261 | done |
| 3.4 | plan:208, 233; arch:433; items:648, 652; arch:426, 437 | done; 2 |
| 3.5 (N1 to N11) | plan:77, 213, 224, 226, 210, 212, 240, 74, 238; arch:443, 403, 3, 440, 439; part:32-34; trials:34-36, 60-66 | done |
| 3.6 | arch:445-452; plan:78, 208, 209; arch:3; items:3 | done; 1, 2, 3, 8e, 8f |
| 4.1 / 4.2 / 4.3 | as in "Attribution and dates" | done |
| README, CHANGELOG, pyproject.toml, .github | `git diff --stat` empty | unchanged |

**Other checks.**
- Commit e8d91e0: fixizer, no trailer, parent ea6c291. Only the eight expected files changed.
- Figures (326, 29 parts, 592, 355, 1970, 2 MB) are unchanged.
- Changed sentences older than ea6c291 are rules or procedure brought up to date in place, or dated records given dated notes (plan:74, arch:403, items:648), except arch:426 and arch:433 (finding 2).

## Not checked
- No tests, no mutation check, no document scripts, and none of the scripts or helper commands were run.
- The trials of this round and CI run 49591520352.
- The count "3 of 3 … (4 with 3.8.0 alone)" at items:648 against the original runs.
- The OS claims (`tostop`, `select` on a terminal), by reasoning only; I tested only that a pipe whose reader has gone can be reopened.
- Code paths beyond those the documents describe.
- The wave tank's cases.
- The source of pytest-xdist.
