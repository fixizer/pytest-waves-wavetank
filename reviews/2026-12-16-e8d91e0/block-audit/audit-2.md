# Audit 2 of `prompts/e8d91e0-followup.txt` (the rewrite after audit 1)

SP = $SP. Line numbers are those
of e8d91e0 ($SP/review). "Block N.M" is the rewritten block; "audit 1" is $SP/re8/A/audit-1.md.

## Checked and right

I checked every line number, function name, quotation and case result that the prompt listed against $SP/review, the
lens records and the reader's cases. All of them are right except the points in the findings below:

- 1.1: lines 1002-1003, 1012, 1100-1109, docstring 188-191, the y-bothfail record (one failure line, a state after
  listing the check, a run and two workers). The proposed approach is sound: `fail` waiting in `wait_if_taken` cannot
  deadlock. It is called only from `except` clauses, which hold no lock. `_taker` cannot be the calling thread, since a
  handler that takes the run never returns. Before the `command:` line only the main thread runs, so it never waits
  there.
- 1.2: lines 827 and 554, the bin-escape `git`, e1-escape (first line only), docstring 155-156 and 159-161, plan 212.
- 1.3: (a) lines 980 and 1016, usage 10-14, docstring 192-194, v4-failinside, report line 40; (b) y-header, lines 527-528
  and 537-538, docstring 141-143 and 147-149; (c) lines 466, 512 and 552, docstring 48-51, plan 210's attribution;
  (d) the first lines of s1/m-blocked-helper/s3, helper lines 17-20 and 40; (e) helper lines 684-688 and 695.
- 1.4: `main` 439-442, `_main` 545-546, docstring 197-199, y-failbefore (first line only), y-failcmd (first line and
  state before; the fault is a ValueError raised before the write of the `command:` line).
  - It is implementable without conflict. With `started` False, `fail` writes no held line (none exists before the
    `command:` line) and ends no process (`running` is False). It then writes the failure line, writes no state after,
    says the line with the traceback and calls `os._exit(3)`. That is exactly 1.4's "nothing else changes".
  - The early handler and a failure never both write: they share `_take()`, and a handler that takes the run exits.
  - The records script reads a failure line in each of the three places:
    - Between the header and the state before: as `run.failed` of a run that did not start.
    - After a partly written state before: the state's cut line makes it none (`_items` line 622), and the failure line
      after the cut mark is read.
    - After a refusal line: read, not reported at e8d91e0. It can arise only through finding 4.
  - No trial of the plan changes, given finding 2's note on trial (w).
- 2.1: AB06 and AB07 at e8d91e0 are exactly as stated; lines 1394-1401 (`_control_good`).
- 2.2: verified with `tools/script.sh` on all 18 AA cases.
  - AA09 and AA11 hold failure lines and are not reported at e8d91e0.
  - Every other case among the 416 with a failure line (AC06, AR02, U09, V07, V07b) is already reported.
  - The list is complete for the reader's cases.
  - Lines 716-717 are as stated.
- 2.3: the COMMIT form reads the checkout's list with `_list_of_tree` and the commit's list only in `_compare`. "The list
  of their checkout" is therefore unambiguous.
- 2.4 (plan 224 and 226; AH01 and AQ04 give 0), 2.5 (line 249, the sorts at 500 and 1050, docstring 64-68; AE02a gives
  1, AE02b gives 0), 2.6 (line 866; AQ01 names nothing, AQ02 reads "no state before"), 2.7 (line 1387, docstring line
  98, AC05).
- 2.8: (a) line 192, AJ03 reads (0); (b) AP04 reads (0); (c) AQ03 reads (1); (d) both real records exist under
  /root/pytest-waves-check/trials/r4/; (e) W04d; (f) lines 164-165.
  - I confirmed the exit code 2 of (f) on a whole record, not only on the form of the line. The record is
    $SP/re8/A/a2/comma/trial.txt: AQ01's trial moved to `/root/a,b/sub`, with a sample that shows
    `/root/a,b/sub/pytest.ini`. The output is "cannot read: ..., line 59: no line of tests/mutation_part.py in a form
    that it writes", rc=2.
- 3.1: arch 447's quotations; old outputs with "no run without words" (2 of them), absent from 2884f2d's script and
  present in ea6c291's; cases-table lines 29-32.
- 3.2: arch 426, 433, 445, 452 and open items 648.
- 3.3: I reproduced git 2.47.3's behaviour in $SP/re8/A/a2/g1 and ran the real `_hidden` of e8d91e0 on it.
  - Refused: an empty `dist/`, a `build/` holding only `__pycache__/`, `.venv/`, `tests/gone/` and `tests/a/` (holding
    only a nested `__pycache__/`), and `newpkg/` (holding only an ignored `x.egg-info/`).
  - Not named: an empty `tests/emptydir`.
  - Passes: `tests/gone2/` (`__pycache__/` beside an empty `sub/`) and `src/pytest_waves.egg-info/`.
  - The wording and the places (plan 209, 210, 212; part 99-107 and 842-845; arch 448) are right. No other place in the
    repository states the rule.
- Section 4 states and attributes the user's decisions 1 to 5 as relayed:
  - The reasons of 4.1 and 4.4 are marked as the review's.
  - 4.3 names no alternative.
  - 4.5 has its rejected alternative.
  - "About 72 minutes" is right.
- Section 0 figures match notes.md and baseline.log: 369.68/369.39 s, 1355 references, CI 49591520352, 63594ba, 119
  readings, 88 cases, L11, entry 119 at 363/353 s.

## Findings, most serious first

### 1. Section 0 (and the wave tank README) put 2.8 (f) on the path of a full check, which it is not (MEDIUM; new in the rewrite)

**What is wrong.** Block line 11 says: "No defect was found on the path that a full check takes, but a signal in the
moment between the first line of a run and its handler (1.3 (b)) and a file of the eight names whose path holds `,`
(2.8 (f))". The README of reviews/2026-12-16-e8d91e0, lines 11-14, says the same.

**Evidence.**
- The samples list `_configuration_files(temporary)`, which covers the temporary directory and its parents (part script
  lines 1212-1219).
- A part of a full check runs only with `/tmp` (docstring 86-88; plan 210 refuses another). Its files of the eight names
  are therefore `/tmp/NAME` and `/NAME`, and neither can hold `,`.
- A `,` needs a directory given for a trial. Block 2.8 (f)'s own case is "a trial in a directory whose name holds `,`".
- So the sentence contradicts 2.8 (f) and belongs to "the rest needs ... a directory chosen for a trial".
- 1.3 (b)'s second window (a signal after the last line of a refusal or a state alone and before the handlers are given
  back) is on the path, and is not named there.

**Proposed (block line 11):**
> No defect was found on the path that a full check takes, but a signal in the moment between the first line of a run
> and its handler, or between the last line of a refusal or a state alone and the giving back of the handlers
> (1.3 (b)); the rest needs a fault brought about in the script, a command of the state that leaves a process behind,
> a record changed by hand, a directory chosen for a trial (a `:` or a `,` in its path: 2.6, 2.8 (f)), or a command
> line that is not UTF-8.

The README's lines 11-14 change the same way.

### 2. Block 1.3 (b): "lines 527 and 528" invite blocking the signals across all the commands of a state alone (MEDIUM)

**What is wrong.** "They wait as well across the last line of a state alone and of a refusal and the giving back of the
handlers (lines 527 and 528, 537 and 538)".

- The last line of a state alone is the one write of its state, at line 794 inside `_Writer.state`.
- Line 527 reaches that write only after the commands of the state have run: rev-parse, status, the two `ls-files`,
  `pip list` and `df`. Each may take the 60 s limit, and three may hang.
- Blocking "across line 527" therefore holds the signals for the whole state alone.
- The docstring (141-143) and plan line 212 say that from the first line of a run until its `command:` line, which a
  state alone never has, a signal writes "cut off by signal N". That is what e8d91e0 does today.
- No trial of (a) to (x) sends a signal during a state alone, so the change would go unseen.
- There is a side effect as well. I checked that a command started while the main thread blocks the signals inherits
  them blocked, also through `setpriv`: SigBlk is 0x4003, that is SIGHUP, SIGINT and SIGTERM.

**The first window.** Its start should be pinned too. Trial (w) (`inject early`) sends SIGTERM during the look for a
cut line, at line 510, and expects nothing written. If the signals already wait there, that signal is delivered after
the handler is set and writes "cut off by signal 15".

**Proposed:**
> The signals wait from right after the look for a cut line (line 510, so that a signal before the first line still
> writes nothing: trial (w)) across the write of the first line and the setting of the handler, as they wait while the
> handlers are given back at the end of a part. They wait as well from the write of the last line of a state alone
> (the one write of its state, line 794, which line 527 reaches after the commands of the state) or of a refusal (line
> 537) until the handlers are given back (lines 528 and 538); not across the commands of the state, during which a
> signal still writes "cut off by signal N" (docstring lines 141 to 143, plan line 212).

### 3. Block 4.6 says 2.4 and 2.8 (d) need no decision, but neither is a correction by a decided rule (MEDIUM; process)

**The two points.**
- **2.4.** The block itself calls it "the review's reading on report-R 1, where the letter leaves it open".
- **2.8 (d).** It keeps unnamed the missing control of a run that selects no entry, and has the docstring and plan line
  224 say so.
  - Report-R 7 says that "the letter of 2.1 would name it".
  - Plan line 224's approved sentence names "a control ... that is missing because the check ended with an exit code
    before it".
  - So 2.8 (d) narrows an approved sentence. The user's rule of 2026-12-06 is: ask before changing an approved
    sentence.

**What the user decided.** By notes.md lines 58-63, the user's go covered the four points of the report, and 4.5 came
later. Neither reading was among them.

**Impact.** The exit codes do not change: 2.4 gives the safe 1, and 2.8 (d)'s entries are named by "missing" or by
their own rules. But 4.6 presents two open points as settled, and 3.6 would then record them without an owner.

**Proposed.** Ask the user before the block goes out, as was done for 4.5. Or, if the reviewer takes them as precisions,
reword 4.6:
> 4.6 Corrections by rules already decided, which need no decision: 1.1 to 1.3, 2.5 to 2.7, 2.8 but its (d), and
> section 3 but 3.3. 2.4 and 2.8 (d) are the review's readings (where the letter of plan lines 224, 226 and 228 leaves
> it open; and a narrowing of plan line 224 for a run that selects no entry, report-R 7), of which the user was told on
> [date]; the documents say "the review's reading", as plan line 208 does for the reading of a line SURVIVED.

### 4. Block 1.4: "a failure of any kind" does not exclude a signal; a catch-all would turn a late SIGINT into a failure line that 2.2 reports (MEDIUM-LOW)

**What is wrong.**
- After `give_back()`, SIGINT has Python's default handler again: at lines 528 and 538, and at line 1135 with the
  unblock at 1144.
- A SIGINT then raises `KeyboardInterrupt` inside `_main`, also from `_part`'s last lines.
- Today it reaches `main`, which re-raises it (lines 437-438). The script ends by the signal without a line, as
  docstring lines 147-149 say.
- The lens's y-afterlast-int shows this: exit code −2 and nothing after the state after (mybatch.log lines 311-313).
- If the catch that 1.4 adds in `_main` is `except BaseException` around that code, the script instead writes
  "tests/mutation_part.py failed: KeyboardInterrupt()" after the run's last line and exits with 3.
- 2.2 then reports that line, and the work stops for a signal.
- No trial of the plan sends SIGINT after the last line.

**Proposed addition to 1.4:**
> A signal is no failure: what is caught leaves out `KeyboardInterrupt` and `SystemExit`, as `main` does (lines 437
> and 438), so that a SIGINT after the handlers are given back still ends the script by the signal, without a line
> (docstring lines 147 to 149; the review's y-afterlast-int, exit code −2). A case of your own shows it.

### 5. Section 5: the cases of section 2 are not made cases of plan line 261, and 2.2's `--state` failure has no case (LOW-MEDIUM)

**What is wrong.**
- Section 5's first bullet makes the conditions of section 1 trials of the plan's list.
- Its second bullet only runs section 2's cases again. Each round so far added its cases to plan line 261 ("The cases of
  the points of the review of ea6c291 (2026-12-15), the same way: ..."); the last block's 3.3 asked for that
  explicitly.
- 2.2 also asks for a failure line in the record of the `--state` form to be reported. No case of the reader holds
  one: a grep over the 416 cases finds failure lines only in AA*, AC06, AR02, U09, V07 and V07b, never in a state
  alone. Section 5 asks only for "the cases that its text names".

**Proposed (section 5, second bullet, at the end):**
> ... and the cases of section 2, with one of your own for a failure line in the record of the `--state` form (2.2),
> join plan line 261 as the cases of the points of the review of e8d91e0 (2026-12-16), the same way.

### 6. Block 2.8 (e) can be read two ways on the report of a line STALE (LOW)

**What is wrong.**
- The sentence is: "gets nothing more named ([W04d]) but its failure line (2.2), and its line STALE and a name that
  the list lacks count as those of a run of the commit of the check (2.4)".
- That leaves open whether `_dealt`'s report "STALE ...: stop" (lines 1404-1408, today behind the `continue` at 1356)
  is named for such a run.
- 2.4 cites plan line 224, whose "With a report to the user" list holds "a line STALE of a run of the commit of the
  check".

**Proposed.** State one reading, for example:
> ... gets nothing more named ([W04d]) but its failure line (2.2) and the report of its line STALE (plan line 224, read
> by 2.4); over all records its line STALE and a name that the list lacks count as those of a run of the commit of the
> check (2.4); the docstring says so.

### 7. Block 2.5 does not say whose the new last key is (LOW; audit 1, finding 11, second half)

Which of "what the runs hold" ends the order is the implementer's choice, and plan line 226 attributes each key. Add:
> which part of what the runs hold decides is yours; plan line 226 says so.

### 8. Block 2.4's places omit plan line 232 (LOW)

Plan line 232 states the same rule: "no line of a run of the commit of the check, but those started with the option and
the trials, has a name that the list lacks". The list "plan lines 201, 224, 226 and 228" should add 232.

### 9. Block 3.6 does not name plan line 208 (LOW)

Plan line 208's heading reads "the user's decisions of 2026-12-12, 2026-12-14 and 2026-12-15", and its body gives the
decisions round by round. The last block asked for this place explicitly (its 3.6). Add:
> plan line 208 gets 2026-12-16 in its heading and the decisions after the review of e8d91e0

### 10. Block 2.6 wording (LOW)

- **The directory.** "The directory that the state's line `temporary directory:` names" is right, but that line's value
  carries a note in brackets after the directory (part script lines 774-780): GIVEN, " (not /tmp)", or " (not /tmp:
  this state did not look where the check works)". The df key has none (line 784). Say "its value without that note".
- **The last clause.** "And no state is passed over without being named" adds nothing: `_describe` already lists a
  state that reads as none. It could be read as asking for a new item. Replace it with "(AQ01 then names the
  `pytest.ini`; AQ02 reads its state before)".

### 11. Block 3.2: "report-D F10's wording" fits line 426 only (LOW)

For architecture line 433, the last block's 3.4 cited F8, which named the line but proposed no wording for it
($SP/rea6/report-D.md lines 94-109). Say:
> as the last block's 3.4 asked (report-D F10's wording for line 426, F8 for line 433)

### 12. Section 0 precision (LOW)

- **The trials.** Report-P ran (b) once, under `timeout -k 1.5`, and of (e) only `limits` ("Not tried: ...
  `conditions` in full"). Say "(b) under `timeout -k 1.5`, (e) its `limits`".
- **"Carried out".** "Every item of the last block is carried out" sits beside 1.1's "It breaks ... the last block's
  1.5" and 1.2's "It breaks the last block's 1.3". Say "carried out as asked; the corners in which the code still
  breaks them are 1.1 and 1.2".
- **Report-P 3.** "Beyond them: two defects ... and five smaller points" leaves out report-P 3, the refusal of a
  directory that holds only `__pycache__/`, which became 3.3. The README (lines 15-17) leaves it out as well.

### 13. Block 4.3: "until now both gave exit code 0 for such a list" is too wide for the records script (LOW)

The records script gives 0 only for records without a line of an entry, which is what 2.3 itself says: a state alone, a
refused start, an empty part. With lines, their names are names that the list lacks, and the exit code is 1. 3.6 records
4.3 in the plan, so say:
> until now the list script gave exit code 0 for such a list, and so did the records script for records without a
> line of an entry

### 14. Block 4.5 and README lines 25-26: "such a failure leaves no line" is too wide (LOW)

A failure to write before the `command:` line already writes its line where it can: 1.4 says so, and AA09 shows one.
Notes.md has it right ("other than a failure to write"). Say in 4.5:
> found that such a failure, but a failure to write the record, leaves no line

The README needs the same change.

### 15. README line 32: "67 files and the stacks of a watchdog" (LOW)

`records/` holds 66 records and `w-watchdog.txt.stacks`, 67 files in all. Say:
> 66 records and the stacks of a watchdog

### 16. Block line 7: "block-audit/ for the audit of this block" (LOW)

With this audit there are two. Say "the audits of this block", and in 2.8 (f) "found by the first audit of this block".

### 17. Block 2.2: audit 1's "it names no run that did not start" for the `--state` form was dropped (LOW)

2.2 says "before the `command:` line a run that did not start its check", and a state alone has no `command:` line.
Add:
> a failure line of the `--state` form names no run that did not start

### Note for the reviewer, not the block

The reader's index still expects 0 for AL-emptydist and AL-buildpycache ("the rule"). By 4.4 the rule is now the code's,
which gives 2. Update notes/cases-e8d91e0.txt and the reader's profile before the next reading.

## Audit 1's findings

| # | Point | Status | Why |
|---|---|---|---|
| 1 | 3.3: git's behaviour and the places | applied | Proposed wording adopted; arch 448 and `_hidden` 842-845 added; reproduced with git 2.47.3 |
| 2 | 2.2: AA09, AA11; "now" | applied | Both listed; "at e8d91e0" and "with the new code" defined in line 7; the list is complete for the 416 cases |
| 3 | 1.1: the two suggested fixes | applied | The safe variant adopted; docstring 188-191 and plan 210 cited |
| 4 | 2.2's reach | applied in part | `--state` form, failure before `command:` (now 1.4 and 4.5) and no-state-before run (2.8 (e)) covered; "it names no run that did not start" dropped (finding 17) |
| 5 | 1.3 (c): attribution, paths | applied | "Since 2026-12-15, a correction of the last block's 1.2"; the implementer's choice widened; Python and clone paths included |
| 6 | 3.2: framing | applied | "As the last block's 3.4 asked ... The review corrects its own instruction"; F10/F8 nit (finding 11) |
| 7 | Section 4: alternative, reasons, minutes | applied | 4.3 "no alternative was named"; 4.1 and 4.4 "the review's reason(s), on which the user decided"; 72 minutes |
| 8 | Section 0 overstatements | applied in part | Carried-out sentence and report name applied; 1.3 (c) moved to "needs"; 2.8 (f) wrongly put on the path (finding 1) |
| 9 | Section 5: the new conditions as trials | applied | For section 1 (with 1.4, 2.8 (f) and the empty list); inject.py named as the review's; section 2's cases not (finding 5) |
| 10 | 1.3 (a): the traceback texts | applied | Verbatim |
| 11 | 2.4 and 2.5: documents and attribution | applied in part | 2.4 fully; 2.5's documents yes, whose choice no (finding 7) |
| 12 | 2.6: second alternative | applied | Only "read whole" left; wording nit (finding 10) |
| 13 | 1.3 (b): second window | applied | But its line numbers invite blocking across the state's commands (finding 2) |
| 14 | Smaller wording points | applied | See the note below |
| aside | `,` in a path | applied | As 2.8 (f); confirmed on a whole record (exit 2); misplaced in section 0 and the README (finding 1) |

Notes on row 14:
- AB06 is stated through the "at e8d91e0" and "with the new code" form.
- 1.2 now says what the records script does after the bound, and names docstring lines 159-161.
- 2.3 says "the list of their checkout". A COMMIT's own empty list is thereby not refused.
- 2.8's two list points are kept.
- 3.6 says 4.1 to 4.5, which is now right: 4.5 is the user's fifth decision.

## What I did not check

- Nothing that needs the part script to run:
  - neither window of 1.3 (b) was tried;
  - the KeyboardInterrupt path of finding 4 rests on the code and on the lens's y-afterlast-int record.
- No suite, no mutation check, no part, no CI log, no pytest-xdist source, no other git version than 2.47.3.
- The reviewer's 119 real readings and the random combinations; the implementer's trials beyond the report's line 40
  and the two records of 2.8 (d).
- The wave tank as it will be published. I only compared four of the reader's files with $SP/re8/R: they differ only in
  `$SP` paths, and some files have uncommitted changes.
- The recommendation text that the user accepted. Finding 3 assumes notes.md lists all of it.
- Plan lines outside 194-261 and architecture lines outside 426-452.

## Files

- $SP/re8/A/a2/g1: a throwaway git repository for 3.3.
- $SP/re8/A/a2/comma: the record for 2.8 (f) and the script's output.
- $SP/re8/A/a2/plan-*.txt: folded plan lines.
- Nothing else was written.
