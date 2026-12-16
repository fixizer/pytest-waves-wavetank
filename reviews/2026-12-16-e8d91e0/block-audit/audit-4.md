# Audit 4 of `prompts/e8d91e0-followup.txt` (the changes after audit 3)

SP = $SP. Line numbers are
those of e8d91e0 ($SP/review, clean). "Block N.M" means the block now. Throwaway files are in $SP/re8/A/a4/:

- `patched.py` runs tests/mutation_records.py of $SP/re8/R/repo (clean, e8d91e0) with `_dealt` extended for a
  started run without a state before:
  - reading **L**: the list after the colon in 2.8 (e), taken as closed;
  - reading **G**: everything of `_dealt` after line 1356 that does not read `run.before`.
- `x1/` holds X1: F21's record with run #1's state before given the hidden key of form 3, as W04d's states have it.
- `out/` holds the outputs.

## Findings, most serious first

### 1. Block 2.8 (e): the list after the colon is narrower than "what plan line 224 names ... where that does not need its state before". Read as closed, it names a `--state` form that nothing clears (MEDIUM: the text; only records changed by hand reach it)

**What is wrong.**
- After line 1356, `_dealt` gives a run with a state before four things that do not read `run.before`:
  - 1364-1366: a run that can get no state after any more. `no_after_any_more` is set per record, lines 672-678.
  - 1367-1371: the `--state` form. Only its Python comes from the state before.
  - 1372-1376: a run that started its check before the `--state` form wrote the state after.
  - 1380-1383: the failure line.
- Plan lines 218 and 224 name all four, for any run.
- 2.8 (e)'s list has the `--state` form, the failure line and STALE. It leaves out 1364-1366 and 1372-1376.
- So the sentence reads two ways: as the general clause, or as its closed list. 4.8's "correction by rules already
  decided" holds only for the general clause. For the closed list it is again a narrowing of the letter (audit 3,
  finding 2, smaller).

**Evidence.** Read as closed, "a missing state after, with the `--state` form" also names the form where a run
that started its check stands after the run in its record. Lines 676-678 then never give it a state after, so the
name outlives the form. This is the kind of name 4.7 rejects ("which no run with the same arguments could clear").

| X1 | Output (`out/X1.-.txt`, `.L.txt`, `.G.txt`; rc 1 each) |
|---|---|
| at e8d91e0 | #1 gets only "no state before" |
| L | adds "#1: no state after: write it before anything else, ... --state 'after the part was cut off'", although #3 (13:15:40) is that form's state, written after #2 started its check (12:09) |
| G | adds "#1: ... no state after can be written for it any more" |

**Two smaller points of the same sentence.**
- "gets nothing more named at e8d91e0" holds for `_dealt` after line 1354 only. The states loop and the samples
  (lines 1305-1345) already name, for such a run, what a readable state after or a sample shows.
- The line for no state after any more (1365-1366) ends "and its entries run again by name", which plan 218 also
  says.
  - `_again` gives that only for runs of `in_rules` (lines 1456-1467).
  - For a part without a state before, the entries are named as missing over all records, so the part runs again
    (X1.G: "missing 68 to 78", "TO RUN AGAIN BY NAME none").
  - So the item brings one more choice. Recommended, (i): for such a run the line drops that clause. That is a
    reading, so it is marked as the review's, and 4.8 leaves it out.
  - Rejected, (ii): `_again` names those entries as well, by the letter. The part's run again makes that by-name
    run needless.

**Proposed** (second sentence of (e)):
> With the new code such a run gets, besides, as any run does, what plan line 224 names where that does not need its
> state before (lines 1364 to 1376 and the failure line): the report of its failure line (2.2) and of its line STALE
> (2.4); a missing state after, with the `--state` form, the Python taken from the first line of the run, or, where a
> run that started its check stands after it in its record, that no state after can be written for it any more (the
> review's reading: without "and its entries run again by name", since its entries, which no line of it holds, are
> named over all records); and the report of a run that started its check before the `--state` form wrote its state
> after.

Also: "while plan line 224 exempts no run from what it names" instead of "names for any run". Plan 224 limits
several of its items to some runs.

### 2. Block 2.8 (e): what W04d, AH01 and AQ04 give with the new code is not stated. For AH01 and AQ04 the new code names a `--state` form although their records hold a state after (LOW)

L and G give the same here (`out/*.L.txt`, `*.G.txt`).

- **W04d** gets, besides, "no state after: write it ... /root/pytest-waves-check/stage-8/env/bin/python
  tests/mutation_part.py RECORD --state 'after the part was cut off'".
  - The exit code is 1 both ways.
  - This is what the reviewer's reader gives by default (`no_before_stop=no`).
- **AH01 and AQ04** get the same `--state` line, and AH01 its STALE report.
  - The script reads states by their place (lines 707-715). The one state of these runs is labelled "state
    after", but it is read as their state before: `_state(item, "before")` is None, for lack of the niceness and
    option lines. So the run reads as having neither state.
  - The reader takes that state by its label ("state after from own") and names nothing for it.
  - The exit codes are 2.4's.

**Proposed** (after the second sentence of (e)):
> [W04d], [AH01] and [AQ04] then name the `--state` form as well, which changes no exit code; the last two because
> the one state of their records, labelled "state after", is read by its place as their state before (lines 707 to
> 715), where the reviewer's reader reads it by its label.

### 3. Block 1.3 (b): the wait now rests on "the script has no other thread", which 1.2's bound could break (LOW)

- 1.2 leaves open how its bound is made.
- A bound made with a thread that is left behind (one that reads the escaped command's output) would still run in
  the moment after the last line of a state alone whose command escaped ([e1-escape] through the `--state` form).
- A signal then goes to that thread and runs `early` while the main thread waits, which is the result at e8d91e0.
- `communicate(timeout=...)` after the kill starts no thread on POSIX, as line 821 shows.

**Proposed** (1.2): "the wait after the kill is bounded as well, by no thread that outlives the command (1.3 (b))".

### 4. Nits that read two ways (LOW)

- **1.3 (b), "this changes nothing for the other points".**
  - Audit 3's reason was dropped, and "points" can mean the helper's points or the block's.
  - Proposed: "for the helper's other points (`early`, `stateafter`, `signalinfail`), whose signals come while the
    main thread takes them".
  - Optional: mask the signals in the main thread around the watchdog's start, so that the watchdog inherits the
    mask. That leaves no moment before the watchdog blocks the signals itself.
- **2.1, "(...; a run that selects no entry is not named: 2.8 (d))".**
  - It hangs on "as the approved sentence says", so it reads as what that sentence says today. 4.7 changes that
    sentence.
  - Proposed: after "or the script failed before it", put "(but a run that selects no entry: 2.8 (d))".
- **2.8 (d), "the review's reasons: ..., and no run with the same arguments can show a control".**
  - 4.7 gives the second reason as the decision's own ("which no run with the same arguments could clear").
  - Proposed: "the review's reason: no line of such a run can count; and, as 4.7 has it, no run with the same
    arguments can show a control".
- **2.8 (e), "the Python taken from its first line".**
  - In the records script, "its first line" (line 1414, `run.first`) and "first line of the check" (line 1504) are
    the check's line, which holds no Python.
  - The Python is the first word of the run's first line: `run.shown[0]`. Line 512 writes `sys.executable` there,
    the same path as the state's line 763.
  - `started` needs a first line that splits and was not cut, so the word is always there.
  - Proposed: "the Python taken from the first line of the run, the first word of its command line".

## Checked and right

- **Audit 3's findings** are applied as proposed: 1 (1.3 (b)), 3 (the start of the first wait), the "(for the form
  alone only ...)" of its answer 5, 4 (4.7 verbatim; in 2.8 (d) plan lines 224 and 225, line 201 stays, the reason
  marked), the pointer for 2.1 of its answer 3 (but see finding 4), 5 (line 11 and README 9-17), 6 (2.8 (e) "are
  read as"), 7 (3.3) and 8 (4.6).
  - The README takes "defects of" where audit 3 proposed "corners of"; the meaning is the same.
  - 2 was answered otherwise (findings 1 and 2 above).
- **1.3 (b) references:**
  - part_trials.py: the watchdog is lines 530-542, its start 544 and `script.main` 545; `fire` is lines 437-440,
    with `os.kill(os.getpid(), SIGTERM)` at 440.
  - inject.py lines 178-181 block SIGTERM, SIGINT and SIGHUP in its watchdog. The wave tank's copy
    (tools/part-script/for-e8d91e0/inject.py) has the same lines.
- **1.3 (b) mechanism:**
  - No thread starts before `_part`, and `_command` uses `communicate` without threads.
  - A signal to the process from a thread that blocks it goes to a thread that does not, or waits when there is
    none.
  - `early`, `stateafter` and `signalinfail` signal while the main thread does not block, so they are unchanged;
    trial (w) is unchanged.
  - The only other place that blocks the signals is lines 1133-1144.
- **2.8 (e):**
  - Lines 1354-1356 and plan 224's "a run without a state after, for which it names the `--state` form" are cited
    right.
  - Dealt items change no exit code (docstring "does not change the exit code by itself").
  - No conflict with 2.2 (failure lines, AA18 is not started), 2.4 or 4.6. 4.8 holds once finding 1 is applied.
- **2.8 (d):** mutation_check.py ends all three kinds with exit code 1 before the control: a refused `--part` at
  2504-2506, the other two at 2507-2515. Plan 225's parenthesis, plan 201 (the parts of a full check, 11-12 entries
  each) and docstring 93-95 are cited right.
- **3.3:** the index expects 0 for AL-emptydist and AL-buildpycache, and the script gives 2 for both.
- **Section 5:** trial (f) is plan line 241, "Each reason of the refusal", and holds cases that start. `.gitignore`
  ignores `build/` and `dist/`.
- **Section 0 and the README**, each new item against the reports:
  - two failures at once: report-P 1, "a persistent `_sample` failure hitting both threads";
  - the helper's own commands: report-P 4, 5;
  - the empty list: report-R 3;
  - the `:` only in a directory chosen for a trial: report-R 6;
  - the `,`: attributed to the first audit.

## What I did not check

- I ran neither the part script nor the helper. 1.3 (b)'s mechanism rests on the code and on audit 3's
  `blockthread.py`.
- L and G add only the lines of `_dealt`. They leave out 2.4's `stale` and `unknown` sets, so their exit codes are
  those of e8d91e0, and 2.4's exit codes are as audit 3 checked them.
- The 416 cases and the random combinations; the wave tank's reader against $SP/re8/R.
- Text that did not change after audit 3, but where a change leans on it.
