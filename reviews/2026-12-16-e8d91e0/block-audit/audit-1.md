# Audit 1 of `prompts/e8d91e0-followup.txt`

SP = $SP. Line numbers are
those of e8d91e0 ($SP/review). "Block N.M" is the block under audit; "last block" is `prompts/ea6c291-followup.txt`.

## Checked and right

Every line number, function name and quotation of the block was checked against $SP/review. All are right except
the three named in findings 1 and 5 below: `_fail`/`_part` lines 1002-1003, 1012, 1100-1109; `_command` line 827;
`_answer` line 554; `_arguments` line 552; usage lines 10-14; docstring lines 48-51, 99-107, 141-143, 155-156, 192-194;
helper lines 17-20, 40, 684-688, 695; records lines 66, 93-95, 96-97, 98, 104-110, 192, 249, 500, 866, 1050, 1055,
1106, 1387, 1394-1401; plan lines 201, 209, 210, 212, 224, 226, 228, 234, 260; architecture lines 426, 433, 445,
447, 452; open items line 648; cases-table lines 29-32.

I also ran these case outcomes with `tools/script.sh` on e8d91e0. Each matches what the block says it gives at
e8d91e0:

| Case | Result at e8d91e0 |
|---|---|
| AB07 | 0, lists the failed control of part 7 |
| AB06 | 1, names 68 to 78 and the failed control |
| AH01, AQ04 | 0 |
| AE02a / AE02b | 1 / 0 |
| AQ01 | 0, the `pytest.ini` not named |
| AQ02 | "no state before" |
| AC05 | 0 |
| AJ03, AP04 | read |
| AQ03 | read, 1 |
| B09, B10, Q13 | no control named |
| W04d | nothing named after "no state before" |
| AL-emptydist, AL-buildpycache | 2 |
| empty list (a copy of `clones/emptylist`) | list script 0; records script 0 with the state, refused and part records |

The part-lens records match the block: y-bothfail, e1-escape, y-header, v4-failinside, f15, and s1/m-blocked-helper/s3 (their first lines name `part_trials.py part`). Section 0's
figures (369.7/369.4 s, entry 119 at 363/353 s, CI 49591520352, 63594ba, 119 readings, 88 cases, L11) match notes.md
and the reports.

## Findings, most serious first

### 1. Block 3.3 describes `git ls-files --directory` wrongly, and two of its places are wrong or missing (HIGH)

**What is wrong.** The block says "git names a directory none of whose files is tracked as one entry ... and a
directory that is empty, or that holds only a `__pycache__/` ..., refuses a start".

- An empty directory that no pattern ignores is not named at all, and does not refuse.
- A directory that holds no tracked file is named as an entry of its own only when git ignores all of its content,
  or ignores the directory itself.

As worded, the block would put a false rule into plan lines 209, 210 and 212 and into the docstrings.

**Evidence.** git 2.47.3, in a throwaway repository $SP/re8/A/gitdir with the project's `.gitignore`. The command is
`git -c core.fsmonitor=false ls-files -z --others --ignored --exclude-standard --directory`. What it lists:

| Tree | Listed |
|---|---|
| empty `tests/emptydir`, not ignored | nothing (`git status` empty) |
| empty `dist/` (ignored) | `dist/` |
| `tests/gone/` holding only `__pycache__/x.pyc` | `tests/gone/` and `tests/gone/__pycache__/` |
| the same plus an empty `tests/gone/sub/` | only `tests/gone/__pycache__/` (passes) |
| untracked `newpkg/` with `__pycache__/` and an empty `data/` | only `newpkg/__pycache__/` (passes) |
| untracked `logs/` with only an ignored `a.log` | `logs/` and `logs/a.log` |

I also ran the real `_hidden` of e8d91e0 (a copy in $SP/re8/A/code, with `_hidden(command)` pointed at that tree). The
tree held `tests/emptydir`, `empty1/empty2`, `tests/gone` (only `__pycache__/`), `tests/gone2` (`__pycache__/` plus an
empty `sub/`), an empty `dist/` and `tests/__pycache__/`. The answer was `(['ignored dist/', 'ignored tests/gone/'],
None)`.

The block's wording also departs from both reports. Report-P 3 says "an untracked directory whose contents are all
ignored". Report-R 4 says "an empty **ignored** `dist/`".

**The places.**
- `tests/mutation_records.py` lines 13-14 name the form 4, not the rule. The records script states the rule only by
  reference, at lines 114-118 ("read as tests/mutation_part.py reads it"), and needs no change.
- Missing: `_hidden`'s own docstring (tests/mutation_part.py lines 842-845, "A directory that git ignores as a whole
  is one entry").
- Missing: architecture line 448 ("A clean tree has no untracked file, ignored or not, but below `__pycache__/` and
  `src/pytest_waves.egg-info/`"). e8d91e0 wrote it, so by block line 5 it is corrected in place.
- Plan line 212 does not give the rule. It gives the key ("whose key ... says what it lists"). That claim is what
  needs rewording, since the key names files and the list holds directories.

**The user's decision.** The decision's own summary says "an empty directory ... refuses a start". Its operative
part is "the documented rule is reworded to what the code does". The code refuses only an empty directory that git
ignores, so the precise wording stays within the decision. List it to the user as a precision.

**Proposed wording for 3.3:**
> ... say what the code does: `git ls-files --others --ignored --exclude-standard --directory` names as an entry of
> its own a directory that git ignores (by a pattern, as `dist/`, `build/` or `.venv/`), empty or not, and an
> untracked directory all of whose content git ignores. Such a directory counts as a whole, so that only `__pycache__/`
> directories and `src/pytest_waves.egg-info/` pass. An ignored directory that is empty (an empty `dist/`) or holds
> only a `__pycache__/` (`build/`), and an untracked directory that holds only a `__pycache__/` (as a checkout that
> removes a directory leaves it), refuse a start until they are removed. An empty directory that no pattern ignores is
> not named and does not refuse, nor is a directory whose `__pycache__/` stands beside an empty directory (git
> 2.47.3). The places: plan lines 209 and 210, and line 212 where it says what the key lists; tests/mutation_part.py
> lines 99 to 107 and `_hidden` (lines 842 to 845); architecture line 448, which e8d91e0 wrote. tests/mutation_records.py
> reads its checkout with the same function and needs no change ([f15-pycache-only-directory]; [AL-emptydist],
> [AL-buildpycache]).

### 2. Block 2.2: the AA list leaves out AA09 and AA11, and "now" means two things (HIGH)

**What is wrong.**
- AA09 and AA11 each hold a line "tests/mutation_part.py failed" of a run that is neither started with the option nor
  a trial. By the decision, both are reported after the change, but the block lists neither.
- In 2.1 and 2.3 "now" means e8d91e0. In 2.2, "[AA10] is reported now" means the new code, while "named as it is now"
  and "as now" in the same sentence mean e8d91e0.

**Evidence.**
- AA09's `part-07-of-29-again.txt`: line 57, "tests/mutation_part.py failed: the record cannot be written: [Errno 28]
  ...". It stands after the state before ("started with --start-anyway: no") and before any `command:` line: a failure
  before the `command:` line, which the decision names explicitly.
- AA11's `part-07-of-29.txt` is AA10's run: line 62, "tests/mutation_part.py failed: RuntimeError('the state after')".
  Then comes a run again of the part with a good control.
- The script now: AA09 names "it did not start its check: run it again" with no report; AA11 names "no state after:
  write it ..." with no report.

**Proposed wording:**
> With the new code AA10 is reported, and so are AA01 to AA03, AA09, AA11, AA12, AA16, AA17 and AA18, each still named
> as at e8d91e0; AA04 to AA08 and AA13 stay as at e8d91e0 (reported); AA14 and AA15 stay unreported (a trial, a run
> with the option).

### 3. Block 1.1's two suggested fixes: one breaks a documented rule, and the other can deadlock if applied to the handlers (HIGH/MEDIUM)

**(a) "only the thread that took the run clears `running`".** At a normal end no thread takes the run, so `running`
would stay True after the check has ended.
- A failure at the exit-code line or in the state after (lines 1121-1129) would then reach `if self.running:
  _ending_processes()` (line 1012) and end what the part left.
- That breaks the docstring (lines 194-197, "After the check has ended, a failure ends no process") and plan line 210.
- It also breaks trial (v) `stateafterfail` ("nothing is ended, and the `--state` form shows the process").

**(b) "a thread that does not take the run waits (`wait_if_taken`)".** This is safe in `fail` only.
- A handler runs in the main thread, also while that thread holds the record's RLock inside `_Writer.write` (lines
  735-738).
- Suppose the sampler took the run (line 951 sets `owner`) while the main thread was past line 736. A SIGTERM then
  runs `cut_off` there.
- If the handler then waited for ever (`threading.Event().wait()`, line 957), it would keep the RLock. The taker's
  `fail` would block for ever in its first write (line 1009 → 735), and nobody would reach `os._exit`.
- The script would hang with the processes of the part running, which is the outcome 1.1 is meant to remove.
- In `fail` itself the caller holds no lock (it is called from `except` clauses after the `with` blocks have released
  theirs). The sampler join (line 1112) is not reached in a way that waits for a waiting thread: the only possible
  taker is the main thread, which exits.

**Also.** The rule that y-bothfail breaks most directly is the docstring (lines 188-191) and plan line 210: "whatever
fails in the script ... ends the processes of the part". The block cites only the last block's 1.5.

**Proposed wording for "The new code":**
> ... for example, `fail` waits (`wait_if_taken`) when it does not take the run, so that `_part` never goes on past a
> `fail` of its own to clear `running`; the handlers still return at once when they do not take the run, since a
> handler can run while the main thread holds the lock of the record, which the thread that took the run needs; and
> the main thread still clears `running` when the check has ended, so that a failure after the end ends no process
> (trial (v), `stateafterfail`). It breaks the docstring (lines 188 to 191) and plan line 210 ("whatever fails ...
> ends the processes of the part") and the last block's 1.5 ...

### 4. Block 2.2's reach: three cases it does not settle, one of which conflicts with 2.8 (e) (MEDIUM)

- **A failure line in the record of the `--state` form (a state alone).** It is "a line of a run neither started with
  --start-anyway nor a trial", so the decision covers it. The records script does not read the script's lines of a
  state alone (`_run`, lines 716-717: `if run.kind != "a part": return run`). The part script can write one: `_main`
  line 545-546 → `fail` when the state alone cannot be written. 2.2's list of places ("before the `command:` line, ...")
  does not name it, and "before the `command:` line a run that did not start its check" does not fit a state alone.
- **A failure of the part script between the first line of a run and its `command:` line that is not a failure to
  write.**
  - Such a failure writes no line into the record. `main`, lines 439-442, sends the traceback and the line to the
    output only, as the docstring (lines 197-199) and plan line 210 say.
  - The part lens's records show it: `y-failbefore.txt` holds only its first line; `y-failcmd.txt` holds its first line
    and its state before. The log is $SP/re8/P/out/mybatch.log lines 374-392.
  - So 2.2 cannot report such a failure: the run reads as one that did not start its check, without a report, although
    the same script failed.
  - Either the plan says so as a limit of the decision, or the user decides whether the script writes its failure line
    into the record from the first line on. That would be new behaviour, so the block should not ask for it unasked.
- **A run without a state before that has a failure line.** 2.2 says it is reported. 2.8 (e) says "A run named 'no
  state before' gets nothing more named; the docstring says so". Today `_dealt` reports "no state before" and
  `continue`s (lines 1354-1356) before the failure check (line 1380), and 2.8 (e) would document exactly that. 2.4 also
  makes the STALE line and the unknown names of such a run count.

**Proposed addition to 2.2:**
> A failure line of the `--state` form is reported as well; it names no run that did not start. A run without a state
> before is reported for its failure line as well (2.8 (e) is narrowed by this and by 2.4). A failure before the
> `command:` line that is not a failure to write the record leaves no line ([y-failbefore], [y-failcmd]); it is not
> reported, and plan line 201 says so (whether the script should write such a line is the user's to decide).

**Proposed 2.8 (e):**
> A run named "no state before" gets nothing more named but its failure line (2.2), and its line STALE and a name that
> the list lacks count as those of a run of the commit of the check (2.4); the docstring says so.

### 5. Block 1.3 (c) misattributes the rule to the user (MEDIUM)

**What is wrong.** "(the user's decision of 2026-12-15 on 1.2)" is wrong.
- The last block's 1.2 was a correction: it is marked "(a correction, 4.3)", and its 4.3 lists "1.2" among the
  corrections. Its 4.2 list of the user's decisions does not hold 1.2.
- Plan line 210 records the rule as "since 2026-12-15; the refusal of such a command line is the implementer's".
- The last block's 1.6 (sixth point) says "a command line with control characters is refused (yours; ...)".

**Also.** The first line also holds the path of the Python (line 512), and the `command:` line holds the path of the
clone (`str(CHECK)`). Line 466 refuses both for control characters, and a non-UTF-8 byte there shows as "?" the same
way. 1.3 (c) covers only the command line.

**Proposed wording:**
> Such a command line, or a path of the Python or of the clone with such bytes, is refused as one with a control
> character is (exit code 2, nothing written), by the rule that the command lines are written as they are (plan line
> 210; since 2026-12-15, a correction of the last block's 1.2); that it is refused, rather than written otherwise, is
> the implementer's choice, widened by this review, and plan line 210 says so.

### 6. Block 3.2 presents the in-place change of architecture lines 426 and 433 as e8d91e0's deviation, but the last block asked for it (MEDIUM)

**Evidence.**
- The last block's section 3: "The places are those of reports/report-D.md, with its proposed wording, which is the
  measure unless a point says otherwise."
- The last block's 3.4: "Architecture line 426's 'now' is that of 2884f2d (F10)" and "(F8: plan lines 207 and 232;
  architecture line 433)".
- The last round's report-D F10 ($SP/rea6/report-D.md lines 106-109) proposes the in-place replacement "as the plan
  document had it then (2884f2d)".
- e8d91e0's own line 452 says "(... and, as the review asked, the record above of the review of 696098a, which 2884f2d
  wrote)".
- This round's report-D 2 itself offers keeping the in-place wording with a fixed line 445 as the alternative.

**Proposed wording:**
> Architecture lines 426 and 433 are records that 2884f2d wrote; e8d91e0 changed them in place as the last block's 3.4
> asked (report-D F10's in-place wording, which its section 3 made the measure), against that block's own line 5 and
> while line 445 says ...; the review corrects its own instruction: 2884f2d's words come back, with dated notes; ...

### 7. Section 4: a rejected alternative and two reasons that are not in the user's decisions as relayed (MEDIUM/LOW)

- **4.3**, "Rejected: leaving it to the count that the list script prints." Decision 3 as given names no rejected
  alternative. 3.6 then asks to record "its rejected alternative" in the plan, which would put an invented alternative
  under the user's name. Keep it only if the recommendation the user accepted named it. Otherwise, write "(no
  alternative was named; until then the list script printed '0 entries' and exit code 0)".
- **4.1's reason** ("In the case of the question, ... rejected for a part that is cut off") and **4.4's reason** ("it
  would change a checked part ... does not have") are the review's (report-R Q1; the recommendation). Mark each "(the
  review's reason, on which the user decided)", so that the plan does not record them as the user's own.
- **4.1's "about 78 minutes".** Part 7/29 holds entries 68 to 78 (11 entries; AB06 names exactly those). With its
  control that is 12 runs at about 6.0 minutes, so about 72 minutes. 78 minutes is the plan's upper bound for the other
  parts (plan line 194). The figure comes from report-R Q1. Proposed: "about 72 minutes for part 7".

### 8. Section 0 overstates three things (MEDIUM/LOW)

- **"Every item of the last block is carried out."** Report-D 7 rates the last block's 2.7 (third point) "CARRIED OUT IN
  PART" (records lines 104-110), which this block's own 3.4 fixes. Report-R names the plan's "a run" against the last
  block's 2.1 "a later run" (this block's 2.7). The last block's section 0 qualified the same sentence ("but in part
  its ..."). Proposed: "Every item of the last block is carried out, but in part its 2.7, third point (3.4 below), and
  the 'later run' of its 2.1 in the documents (2.7 below)."
- **"No defect was found on the path that a full check takes: each point below needs a fault ..., a command of the
  state that leaves a process behind, a record changed by hand, or a directory chosen for a trial."**
  - 1.3 (b) is a signal in a window on the real path; injection only made it reachable on demand.
  - 1.3 (c) is a typed command line.
  - Neither fits the list. Add: "but a signal in the moment between the first line of a run and its handler (1.3 (b))
    and a command line that is not UTF-8 (1.3 (c))". The same sentence stands in the wave tank's
    `reviews/2026-12-16-e8d91e0/README.md`.
- **"every case of the last block's section 1 gave on e8d91e0 what your report says".** 1.3 (a) says that the
  report's summary overstates `failinside`. Say "what your report-e8d91e0.md says".

### 9. Section 5 does not make the new conditions trials of the plan (MEDIUM/LOW)

**What is wrong.** Plan line 234 (the user's decision of 2026-12-14) runs the plan's trials again "whenever the code of
`tests/mutation_part.py` changes". The trials need "`docs/design/part_trials.py` ... for what takes more than a few
commands", and "the reviewer's tools are no part of them".

The conditions of 1.1 (two failures at once) and 1.3 (b) (a signal before the handler) need fault injection. The
helper's `inject` has no such point: its points are early, stateafter, betweenloop, reader, stateafterfail, failinside,
signalinfail and samplerfail (helper lines 74-92). 1.2 needs a git that escapes, and 2.3 an empty list.

Section 5 says "reach it your own way". It does not say that these become trials in the plan's list, nor that they go
through the helper. The last block's 3.3 asked for exactly that ("Add them, with this round's cases of 1 and 2"), and
the last round lost an amendment on it.

**Proposed addition to 5:**
> The conditions of 1.1, 1.2, 1.3 (b), (c) and (e), and a list without an entry, become trials of the plan's list
> (plan lines 234 to 261), through the helper where they take more than a few commands, as (s) to (x) did.

Also: 1.3 (b)'s "`inject header`" is the review's inject.py, not the helper's `inject`. Say "(the review's inject.py,
point `header`)".

### 10. Block 1.3 (a): which way the three texts on the traceback go (LOW/MEDIUM)

**What is wrong.** After the fix, `fail` goes on past any failure of its writes, so plan line 210's promise holds:
- the record gets the failure line and the state after;
- the traceback is printed unless the failure was that the record could not be written.

1.3 (a) does not change that promise; it restores it. But the pointer "(report-D 4)" leads to report-D 4's proposed
wording, which adds "or the ending of the failure failed itself, after which it may say nothing". That describes the
code before the fix.

**Proposed:**
> The usage (lines 10 to 14), the docstring (lines 192 to 194) and plan line 210 then say one thing of when the
> traceback is printed, as the fixed code does: the usage drops "or the ending of the failure fails itself" (report-D 4
> found the three apart; its proposed wording describes the code before this fix).

### 11. Blocks 2.4 and 2.5 change readings without asking the documents to say them (LOW/MEDIUM)

- **2.4.** Plan lines 224 and 226 say "a line STALE of a run of the commit of the check", and the docstring (lines
  85-87) says "of any other run of the commit of the check". A run without a state before is not known to be one.
  - Add: "plan lines 201, 224, 226 and 228, the usage and the docstring say that a run without a state before is
    read, for these two rules, as one of the commit of the check".
  - Also say whose reading it is. It is the review's, on report-R 1, since the letter of plan lines 224 and 226 leaves
    it open.
- **2.5.** "The order ends with what the runs hold" adds a last key. Plan line 226 and the docstring (lines 64-68) list
  the keys, so they get it too. Say whose choice it is.

### 12. Block 2.6's second alternative is new behaviour and under-specified (LOW)

**What is wrong.** "the command of a part refuses such a directory at its start ... and the records script names such
a state as not read" adds a refusal that no document or decision has.
- A real part already refuses any temporary directory but `/tmp`. Only the helper's `tempdir`/`conditions` and the
  `--state` form, which "writes its state whatever directory it finds", meet a `:`.
- It does not say which of those refuse, nor where and with what effect a state is "named as not read".

The first alternative is complete and simple. Reading the key whole is possible because the key is
`df -h ` + the directory of the line `temporary directory:` + `:`. Splitting at the last `:` fails when df is not read.

**Proposed:**
> The key is read whole (the directory that the state's line `temporary directory:` names, followed by `:`), so that
> both states read and no state is passed over without being named.

**Aside, in no report.** A `,` in the path of a file of the eight names breaks the sample and "this run" line forms.
`_FILE` is `/(?:[^,]*/)?...` (records lines 164-165). So such a record is "no record" (exit 2, loud). A trial in
`/root/a,b` with a `pytest.ini` during a sample would hit it. I tested the `sample` form: "/root/a,b/sub/pytest.ini" →
no match.

### 13. Block 1.3 (b): the same window after the last line of a state alone and of a refusal (LOW; from the code, not run)

**What is wrong.** "as they wait while the handlers are given back" holds only at the end of `_part` (lines
1133-1144).
- In `_main`, after a state alone (lines 527-528) and after a refusal (lines 537-538), `give_back()` runs without the
  signals waiting.
- A signal between the last line and `give_back()` runs `early`, which writes "cut off by signal N" after the run's
  last line and exits with 128 + N.
- That is against the docstring (lines 147-149: after its last line a signal ends the script "without a line in
  RECORD").

The records script passes over such a line: a state alone is not parsed (line 716), and a refused start stays refused.
So the harm is to the docstring only.

**Proposed addition to 1.3 (b):**
> ... and they wait as well across the last line of a state alone and of a refusal and the giving back of the
> handlers (lines 527-528, 537-538).

### 14. Smaller wording points (LOW)

- **2.1, AB06.** Add "then". Today AB06 names entries 68 to 78, the failed control, and the directory that the cut-off
  left (exit code 1). Then it names only the entries and the directory.
- **1.2.** Say what `tests/mutation_records.py` does after the bound: `_git` raises, so exit code 2 and its one line.
  Also say that "a state in which git hangs takes three limits" (docstring lines 159-161, plan line 212) changes with
  the bound.
- **2.3.** Say which list `tests/mutation_list.py COMMIT` refuses: that of the checkout, and whether a COMMIT whose list
  is empty refuses as well.
- **2.8.** Report-R 7's two list-granularity points (every run that started before the `--state` form is named; a file
  of both states is named once) are left out without a word. Say they stay as they are.
- **3.6.** "the user's decisions of 4" should be "4.1 to 4.4": 4.5 is no decision. The rejected alternative of 4.3 is
  as in finding 7.

## Answers to the specific questions

- **Does 2.2 conflict with plan lines 201, 224, 226, 228 or with the trial and option exclusions?** No conflict.
  - Plan lines 201 and 224 must be widened, as 2.2 says.
  - 226 and 228 are untouched: a report does not change the exit code.
  - Trials and runs with the option stay excluded.
  - Gaps: finding 4 (a state alone; failures that leave no line; the clash with 2.8 (e)).
- **Does 2.1 interact correctly with 2.2 and with plan line 200?** Yes.
  - With 2.2, a failure before the control is both a failed control, cleared by a run again, and a report that stays.
  - A run again cut off before its control clears the failed control and names its own entries (AB06).
  - This agrees with plan line 226's "also when that run is cut off" for a part with 3.8.0.
- **Does 1.1's fix risk a deadlock?** Only if the waiting is put into the handlers (finding 3 (b)). In `fail` it is
  safe, and the sampler join cannot meet a waiting thread. The other alternative breaks a rule (finding 3 (a)).
- **Does 1.3 (a) change what plan line 210 promises?** No. It makes the code keep the promise. Only the usage's extra
  clause changes (finding 10).
- **Does 3.3 match `git ls-files --directory`?** No (finding 1).
- **Attribution.** Wrong in 1.3 (c) (finding 5) and 3.2 (finding 6). Not in the relayed decision: 4.3's rejected
  alternative, and 4.1's and 4.4's reasons (finding 7). Decisions 1 to 4 are otherwise stated as relayed.
- **Basis in the documents.** Every point has a basis but:
  - 2.6's second alternative (finding 12);
  - the new tie key of 2.5 and the reading of 2.4, which have one but must be documented and attributed (finding 11).

## What I did not check

- The wave tank as it will be published. Locally `reviews/2026-12-16-e8d91e0/` holds the three reports, `records/`,
  `records-of-the-reviewer/a-byname-119.txt`, and the tools named in section 5. I did not check that `cases.py` writes
  exactly 416 cases.
- The recommendation text that the user accepted. Finding 7 is conditional on it.
- Anything that needs the part script to run: finding 13 is from the code only.
- The test suite, the mutation check, CI, the pytest-xdist sources, and other git versions than 2.47.3.
- The reader's cases other than those named above, and the random combinations.
- The implementer's trial records beyond 2.12a, h-quoted.txt and part-0-and-2.txt (I checked only that the last two
  exist) and report line 40.

Files of mine: $SP/re8/A/gitdir (the throwaway repository), $SP/re8/A/code (copies of the two scripts),
$SP/re8/A/hidden_probe.py, $SP/re8/A/emptylist (a copy of the lens's empty-list clone). Nothing else was written.
