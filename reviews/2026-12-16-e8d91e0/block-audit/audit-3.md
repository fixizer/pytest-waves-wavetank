# Audit 3 of `prompts/e8d91e0-followup.txt` (the changes after audit 2)

SP = $SP. Line numbers are those
of e8d91e0 ($SP/review, clean). "Block N.M" is the block now; "audit 2" is $SP/re8/A/audit-2.md. Throwaway files:
$SP/re8/A/a3/ (`sig/blockthread.py`, `out/*.txt`, `plan-*.txt`).

## Checked and right

Every line number, quotation and claimed behaviour that the changes added, against $SP/review, the records and the
reader's cases:

- 1.3 (b): line 510 (`writer.end_cut_line()`), 512 (first line), 518 (handlers), 527 (`writer.state(... "alone")`),
  528 and 538 (`give_back()`), 537 (refusal line), 794 (the one write of a state, in `_Writer.state`); docstring
  141-143 and 147-149; plan 212 ("From the first line of a run until its `command:` line, the handler writes only
  'cut off by signal N'"); trial (w) is plan 258, and the helper's `inject early` signals inside the patched
  `end_cut_line`, before the real one runs (part_trials.py 447-456), so a wait from after line 510 leaves (w) as it is.
- 1.4: lines 437-438 (`except (SystemExit, KeyboardInterrupt): raise`); y-afterlast-int ends at its state after, and
  mybatch.log line 312 gives "exit code -2".
- 2.4: plan 201, 224, 226, 228 and 232 all state the STALE rule or the rule of the names that the list lacks; the
  usage (records 6-11) and docstring 85-87 too. AH01 and AQ04 give rc=0 at e8d91e0 (run again).
- 2.6: part 774-784 (the three notes after the directory, one of which holds a `:`; the df key has no note).
- 2.8 (d): plan 224's "a control ... that is missing because the check ended with an exit code before it"; B09, B10
  and Q13 name nothing for the missing control at e8d91e0 (run again); mutation_check.py 2507-2515 ends such runs with
  exit code 1 before the control, for any run with the same arguments.
- 2.8 (e): W04d at e8d91e0 names only "no state before: no line of it counts".
- 3.2: last round's report-D F10 proposes wording for arch 426; F8 names arch 433 without wording.
- 3.6: plan 208's heading. Section 5: plan 261's "The cases of the points of the review of ... the same way".
- Section 4 states 4.1 to 4.6 as relayed. 4.7: see finding 4. 4.8's "found them" is right (4.5 by audit 1, 4.6 and
  4.7 by audit 2).

## Findings, most serious first

### 1. Block 1.3 (b) with section 5: a trial through the helper's `inject` cannot show the two waits (MEDIUM; new with the windows)

**What is wrong.** The block asks for the two windows as trials "through the helper" (section 5). It does not say that
the wait of the main thread holds a signal only when no other thread takes it.

- The helper's `inject` starts a watchdog thread before `script.main` (part_trials.py 530-545). That thread does not
  block the three signals.
- The helper's `fire` signals the whole process (`os.kill(os.getpid(), ...)`, line 440), as `kill -TERM PID` does.
- While the main thread blocks a signal sent to the whole process, the kernel delivers it to another thread that does
  not block it:
  - In window 1, SIGTERM still has its default action, so the whole process ends: −15 and the first line alone.
  - In window 2, the C handler of Python runs in the watchdog thread, and the main thread then runs `early` although
    it blocks the signal. `early` writes "cut off by signal N" after the last line.
  - Both are what e8d91e0 gives, so such a trial fails on correct code.
- The real script has no other thread in either window: nothing before `_part` starts one, and `communicate` uses no
  thread on POSIX. The fix in the script is therefore right; only the trial misleads.
- The review's inject.py blocks the three signals in its watchdog for this reason (its lines 178-181, with a comment).
  The block names inject.py only as "one way".

**Evidence.** `a3/sig/blockthread.py`, run with Python 3.13.5 and with 3.15.2 (x39). The main thread blocks the three
signals, a second thread sleeps, and the process signals itself:

| Disposition of SIGTERM | Second thread blocks? | Result |
|---|---|---|
| default | no | dies at once (143), not held |
| default | yes | held, dies at the unblock |
| Python handler | no | "HANDLER RAN while the main thread blocks", exit 0 |
| Python handler | yes | held; the handler is given back first, then dies at the unblock |

**Proposed (end of 1.3 (b)):**
> In these moments the script has no other thread, so the wait of its main thread holds a signal sent to the process.
> The helper's `inject` runs a watchdog thread beside it that does not block the three signals (part_trials.py lines
> 530 to 545). A signal that a trial sends to the process there (`fire`, line 440) goes to that thread instead: it ends
> the process before the handler is set, or runs the handler while the main thread waits, as at e8d91e0. So the
> watchdog blocks the three signals when it starts, as the review's inject.py does (its lines 178 to 181); this changes
> nothing for the other points, whose signals come while the main thread takes them.

### 2. Block 4.8 lists 2.8 (e) as a plain correction, but its first clause narrows the letter of plan line 224, and only the docstring is to say it (MEDIUM; process, the same kind as audit 2's finding 3)

**What is wrong.**
- 2.8 (e): "A run named 'no state before' gets nothing more named ([W04d]) but its failure line (2.2) and the report
  of its line STALE ...; The docstring says so."
- 4.8: "Corrections by rules already decided, which need no decision: ... 2.5 to 2.8 but 2.8 (d) ...".
- Plan line 224 names, without a report, "a run without a state after, for which it names the `--state` form with the
  Python that ran the part". No rule says that a run without a state before gets nothing more named. Plan 217 says
  only that it has no line that counts.
- W04d has neither state.
  - The reviewer's reader by default (`no_before_stop=no`, "named as for any run") names "no state after: run the
    --state form" (`a3/out/W04d-mine-default.txt` line 39).
  - With `no_before_stop=yes` (the script's profile) it names nothing (`W04d-mine-stop.txt`).
  - The script names only "no state before" (`a3/out/W04d-...txt`).
  - Report-R 7 lists this as a nit.
- So the clause is the review's reading (the code's behaviour kept), not a correction by a decided rule.
- Because 2.8 (e) asks only the docstring to say it, plan 224 (the line whose sentence 4.7 changes) would keep the
  opposite. The implementer's search by CLAUDE.md would then meet a docstring that contradicts plan 224.
- The exit code does not change.

**Proposed.** Ask the user before the block goes out, as for 4.6 and 4.7.
- Recommendation: keep the code. Such a run is reported to the user, who decides what is done with it. The next state
  before shows whatever its state after would show (a process, a file, a directory), so naming the `--state` form
  closes no blind spot.
- Rejected alternative: naming for it what plan line 224 names for any run, as the reader does by default.

Then:
> (e) ... The docstring and plan line 224 say so (the user's decision of 2026-12-16, a new point of section 4).

and 4.8 reads "... 2.5 to 2.8 but 2.8 (d) and the first clause of 2.8 (e) ...".

If the user is not asked, 4.8 must still leave the clause out, and 2.8 (e) must say "the review's reading, which plan
line 224 then says", as plan 208 does for the reading of a line SURVIVED.

### 3. Block 1.3 (b): "so that a signal before the first line still writes nothing" claims more than the wait it sets (LOW; new)

**What is wrong.** The wait starts "right after the look for a cut line (line 510)". A signal that comes after line 510
and before the write of line 512 (line 511 and the making of the header) is held. It is then handled by `early` after
line 518, which writes "cut off by signal N" after the first line. Docstring lines 147-149 say: "Before the first line
of a run ... a signal ends the script ... without a line in RECORD". Only a signal during the look (trial (w)) still
writes nothing.

**Proposed:**
> The signals wait from right before the write of the first line, its text made before it (after the look for a cut
> line, line 510, so that a signal until then still writes nothing: trial (w)), across that write and the setting of
> the handler, ...

### 4. Block 4.7 and 2.8 (d): the change to the approved sentence is not stated as the user decided it, the two "approved sentences" can be confused, and one place is missing (LOW)

- **The change is not stated.** The decision is "... which changes the approved sentence of plan line 224". Block
  4.7 says "the approved sentence of plan line 224 says so". The block's own idiom reads that as "is made to say so",
  but it does not say that the user changed an approved sentence. The README says it ("an approved sentence of the
  plan changed"), and 3.6 records 4.7 in the plan.
- **Two sentences.** 4.1 says "the approved sentence stays": the sentence on when a named control stops being named.
  4.7's sentence is a different one of the same line: the one that names a control missing because the check ended
  before it. In the docstring both are one sentence (records 93-95), so "the approved sentence stays" (4.1) and "the
  approved sentence ... says so" (4.7) can be read as contradicting each other.
- **The reason.** 2.8 (d)'s "since no line of it can count" is not in the decision as relayed, whose reason is in its
  rejection ("which no run with the same arguments could clear"). Mark it as the review's, as 4.1 and 4.4 do, or drop it.
- **Plan line 225.** Its parenthesis states the same rule: "a part whose control failed, or is missing because the check
  ended or the script failed before it, is named above, until it has run again". 2.8 (d) names only plan 224 and the
  docstring. Plan 201 ("So does a part whose check ended with an exit code before the line of its control ... run the
  part again") states it for the parts of a full check, which never select no entry. Say whether 201 stays.

**Proposed 4.7:**
> A run that selects no entry needs no control and gets no name for a missing one (2.8 (d)). This changes the approved
> sentence of plan line 224 that names a control missing because the check ended with an exit code before it, which
> then says so; that a named control stays named until its part has run again (4.1) stays. Rejected: naming it as that
> sentence has it now, which no run with the same arguments could clear.

In 2.8 (d), the places become "plan lines 224 and 225 and the docstring (lines 93 to 95)".

### 5. Section 0 (line 11) and the wave tank README: "the rest needs" leaves out what some points need, and the README keeps the unqualified "carried out" (LOW)

- **Two conditions are missing from the list.**
  - 1.3 (d) and (e) need a command of the helper (`blocked`, `blockmark`), which is none of the five things listed.
  - 2.3 needs a list without an entry. The README itself calls the empty list a corner (line 20).
- **1.1.** Report-P 1 ("How real") says that a persistent failure of a sample can give two failures at once for real.
  "A fault brought about in the script" is how the review reached it, not what it needs.
- **README lines 9-10.** "Every item of the block is carried out, but in part ..." lacks what block line 11 now adds:
  "1.1 and 1.2 below are defects of its 1.5 and 1.3 that its cases did not reach".

**Proposed (line 11):**
> ... the rest needs a failure of the script, brought about by the review (for 1.1, two at once, which a sample that
> keeps failing could also give), a command of the state that leaves a process behind, a record changed by hand, a
> trial (a directory chosen for one, with a `:` or a `,` in its path: 2.6, 2.8 (f); the helper's own commands: 1.3 (d),
> (e)), a list without an entry (2.3), or a command line that is not UTF-8.

The README changes in the same way, and its line 10 gets ", and the two defects of `tests/mutation_part.py` below are
corners of its 1.5 and 1.3 that its cases did not reach".

### 6. Block 2.8 (e): "count as those of a run of the commit of the check" (LOW)

"Count" is the documents' word for a line that counts. Plan 217 says a run without a state before has no line that
counts, and 4.6 says "is read ... as". Proposed: "are read as those of a run of the commit of the check".

### 7. Block line 7's promise is not kept for 3.3's cases (LOW)

Line 7 says "sections 2 and 3 say what those decisions change for the cases that they name". The index expects 0 for
AL-emptydist and AL-buildpycache ("the rule"). Under 4.4 they give 2, which they give at e8d91e0 (rc=2, run again).
3.3 names them without a code. Add to 3.3:
> (AL-emptydist and AL-buildpycache, for which the reader's index expects 0 by the rule as it stood, give exit code 2,
> at e8d91e0 and with the new code)

### 8. Block 4.6: "where the letter of the plan left it open" (LOW)

This is not in the decision as relayed, and the lenses disagree on it. Report-R 1 reads the letter of plan 201 and 228
as giving 1. The block (2.4) reads plan 224 and 226 as leaving it open. If 3.6 records 4.6, the plan would carry the
review's reading as part of the user's decision. Drop it, or say "(the review's reading: plan lines 201 and 228 and
plan lines 224 and 226 read differently for such a run)".

## Answers to the questions of the prompt

**3. Consistency.**
- 2.4, 4.6 and 2.8 (e)'s STALE and name clauses agree with each other and with 2.2: the failure line is reported, and
  a failure line of the `--state` form names no run that did not start.
- 2.8 (d) and 4.7 agree with 2.1 and 2.2. The exit codes do not move: B09, B10 and Q13 give 1, 0 and 1 both ways.
  2.1's "missing because the check ended ..." carries 2.8 (d)'s exception only by 2.8 (d). That is consistent;
  "(but 2.8 (d))" in 2.1 would make it explicit.
- Section 0 agrees with 2.4 ("a record changed by hand") and with 4.3 to 4.7 ("five more points").
- 4.8's list is right but for 2.8 (e)'s first clause (finding 2). Every other point of sections 1 to 3 is either a
  decision of section 4 or a correction by a decided rule:
  - 1.3 (c) is the implementer's choice, widened by the review and attributed.
  - 2.5 is the implementer's choice inside the user's rule of 2026-12-15.

**4. Section 0 and the README.** Both are supported by the reports and checks but for finding 5. Line 14 matches
report-P's list of trials (b), (c), (e) `limits`, (f), (l), (m), (p) and (r) to (x). The README's 66 records, "the
audits" and the three later decisions agree with notes.md.

**5. The windows.**
- **No command, no child.** Neither window, as worded, holds a signal across a command of a state or starts a child
  while the signals wait:
  - Window 1 covers lines 511-518.
  - Window 2 covers the one write of a state alone (794), what follows it in `_Writer.state` (795-801:
    `shutil.which` starts no process) and line 528, or lines 537-538.
  - Their failure paths end in `fail`, which before the `command:` line writes no state after and ends no process
    (`started` and `running` are False), and in `os._exit`.
- **One misreading.** Line 794 is in `_Writer.state`, which also writes the states before and after. A wait started
  there for every form would, after a state before, reach the check (line 1048), whose processes would inherit the
  signals blocked. The text says "of a state alone", which excludes it; "(for the form alone only)" after "line 794"
  would remove the last doubt.
- **The real gap is finding 1:** the helper's threads, not the script's.
- **1.4's exclusion cannot be misread.** It names both exceptions, the place where `main` already does it, the moment
  (after the handlers are given back) and a record. Between the first line and the giving back, SIGINT runs a handler
  of the script (with window 1 closed), so no KeyboardInterrupt arises where a failure line is due. Applying the
  exclusion also to the existing `except BaseException` clauses of `_part`, `fail` or `cut_off` would change nothing,
  for the same reason.

## Audit 2's findings

| # | Point | Status | The block now / why |
|---|---|---|---|
| 1 | Section 0 and README: 2.8 (f) off the path; second window | applied | Line 11: "... or between the last line of a refusal or of a state alone and the giving back of the handlers (1.3 (b)); ... a directory chosen for a trial (a `:` or a `,` in its path: 2.6, 2.8 (f))"; README 11-15 the same. The list stays incomplete (finding 5). |
| 2 | 1.3 (b): the windows' bounds | applied | "from right after the look for a cut line (line 510 ...: trial (w))", "from the write of the last line of a state alone (... line 794, which line 527 reaches after the commands of the state) or of a refusal (line 537) until the handlers are given back (lines 528 and 538)", "They do not wait across the commands of a state ... would inherit them blocked." New issues: findings 1 and 3. |
| 3 | 4.6: 2.4 and 2.8 (d) are no plain corrections | applied, by asking the user | 2.4 "The user's decision of 2026-12-16 (4.6)", 2.8 (d) "(4.7)", 4.8 "2.5 to 2.8 but 2.8 (d)". 2.8 (e)'s first clause is of the same kind (finding 2). |
| 4 | 1.4: KeyboardInterrupt and SystemExit | applied | Verbatim, with "[y-afterlast-int], exit code −2" (checked) and "a case of your own shows it". |
| 5 | Section 5: section 2's cases to plan 261; a `--state` case | applied | "The cases of section 2, with one of your own for a failure line in the record of the `--state` form (2.2), join plan line 261 ... the same way." |
| 6 | 2.8 (e): one reading of the STALE report | applied | "but its failure line (2.2) and the report of its line STALE (plan line 224, read by 2.4)". Nit: finding 6. |
| 7 | 2.5: whose last key | applied | "Which part of what the runs hold decides is your choice, and plan line 226 says so." |
| 8 | 2.4: plan line 232 | applied | "Plan lines 201, 224, 226, 228 and 232". |
| 9 | 3.6: plan line 208 | applied | "and plan line 208, whose heading names ..., gets those of 2026-12-16". |
| 10 | 2.6 wording | applied | "its value without the note in brackets that may follow it ...; tests/mutation_part.py lines 774 to 784", "AQ01 then names the `pytest.ini`, and AQ02 reads its state before". |
| 11 | 3.2: F10 and F8 | applied | "(for line 426 report-D F10's wording ...; for line 433 its F8)". |
| 12 | Section 0 precision | applied | Line 14 "(b) once under `timeout -k 1.5`, ..., of (e) `limits`", "and the refusal of a directory that holds only a `__pycache__/`, which stays (3.3)"; line 11 "1.1 and 1.2 below are defects of its 1.5 and 1.3 that its cases did not reach". README line 10 not qualified (finding 5). |
| 13 | 4.3 too wide | applied | "until now the list script gave exit code 0 for such a list, and so did the records script for records without a line of an entry". |
| 14 | 4.5 and README too wide | applied | 4.5 "but a failure to write the record"; README 27-28 "which but for a failure to write the record leaves no line in it". |
| 15 | README 67 files | applied | "66 records and the stacks of a watchdog" (66 + 1 checked). |
| 16 | "the audits" | applied | Line 7 and 2.8 (f) ("found by the first audit ..., and tried by the second ..."). |
| 17 | 2.2: `--state` failure names no run that did not start | applied | "a failure line of the `--state` form names no run that did not start". |
| note | The reader's index for AL-emptydist and AL-buildpycache | applied in part | Line 7 and README 44-46 say the index predates section 4; 3.3 does not give the code (finding 7). |

## What I did not check

- Nothing that runs the part script. Neither window of 1.3 (b) was tried with the script or the helper. Finding 1 rests
  on the code of the helper and on `a3/sig/blockthread.py` alone.
- No test suite, mutation check or part.
- I did not compare the wave tank's copy of the reader with $SP/re8/R.
- Text that did not change after audit 2 was checked only where a change leans on it: 1.1, 1.2, 2.1, 2.2's AA list,
  2.3, 2.7, 3.1, 3.3 to 3.5, section 5's first bullet (whose "fcases.sh for 3.3" names a condition that its list of
  trials does not hold) and section 6.
- I did not check whether the text of plan 224 that finding 2 concerns was approved by the user. Finding 2 holds
  either way, as a reading presented as a plain correction.
- The cases' exit codes beyond AH01, AQ04, W04d, B09, B10, Q13 and AL-emptydist/AL-buildpycache.
- The reader's default for W04d (`tools/mine.sh`), read-only.
- Plan lines outside 194-261.
