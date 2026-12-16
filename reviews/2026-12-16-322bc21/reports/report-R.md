# Review of 322bc21, lens R: `tests/mutation_records.py` and the new empty-list refusal of `tests/mutation_list.py`

**Result:** I found no defect that affects real records or the full check. Over 483 cases, 162 readings of real records, the implementer's 129 cases and 2,400 random combinations, the script never gave a wrong exit code and never ended with a traceback. On every case that has an expected exit code, the script gave it. Two small defects remain; both need a record changed by hand, and the first contradicts the wording of decision 4.8.

One thing you need to do: the harness refused to let me save this report as `$SP/r32/R/report-R.md` (subagents may not write report files). Please save this text there yourself. Everything else is in `$SP/r32/R`: `out/` has the outputs, `notes/phase1.txt` and `notes/findings.txt` my notes.

## Findings, most serious first

**F1 (low; changed records only): when the state-before line is missing, the state after is lost.** This contradicts plan line 225 and the docstring (lines 126–129) for decision 4.8.
- **What happens:** `_run` (lines 763–773) takes the first `state` item of a part as its state before, by position (`"before" if index == 0`). When the record has no `state before` line at all, the state after is parsed as a state before. That parse fails (it lacks `niceness:` and `started with --start-anyway:`), so the run ends up with neither state.
- **Effects:**
  - What the state after shows is not named, though plan and docstring say it is "named as for any run".
  - The description says "state before: none / state after: none … no state after" although the record holds a complete state after.
  - A later state alone in the same record is wrongly taken as that run's state after.
- **Inconsistency:** a state before that is present but none (cut, or an answer not read) is handled correctly — the state after is read and named. Only the missing line misbehaves.
- **Reproductions** (`$SP/r32/R/cases/`; run with `CASES=cases bash tools/script.sh NAME`, and with my reader via `tools/mine.sh NAME`):
  - BH06: part 29 with its state before removed; its state after shows `/tmp/pytest.ini`. The script gives exit 1 and only "no state before: no line of it counts"; it never names the file. My reader names it.
  - BH07: the same with a directory of a check — not named.
  - BH01: a process of a check in the state after (part 7) — not reported.
  - BH08: the state alone that follows part 29 is reported as "its state after (the --state form …)" of part 29.
- **Impact:** a started run can lose its state-before line only by hand editing. The next part's state before would catch a file, directory or process anyway — except after the last part.
- **Proposed fix:** take as the state before only a state that stands right after the run's first line (before its `command:` or refusal line), and as the state after the first state after that. Alternatively keep the code and narrow the plan's sentence to "a state after that it reads".

**F2 (cosmetic; changed records only): a failure line after a cut-off is read two ways at once.**
- **What happens:** in a run with no control, a failure line that follows "cut off by signal N" is placed "after the check ended" by `where_failed` (around line 476). But `cut_before_control` (lines 466–473) requires `failed is None`, and `_control_text` (lines 1350–1351) then calls it "failed before the line of its control".
- **Reproduction (BA09):** the record has the first line, the cut-off, a failure line, then the state after.
  - The report says "tests/mutation_part.py failed after the check ended … its lines before the failure are read as those of any run".
  - The list without a report says "tests/mutation_part.py failed before the line of its control: … find the cause and run the part again", and entries 68–78 are not named for runs by name.
  - The exit code is 1 either way (BA09b, with the entries by name: 0 either way).
- **Why only changed records:** the part script ends a run once (`_take`), so it cannot write both lines in one run.
- **Proposed fix:** count only failure lines that stand before the cut-off or exit-code line in `cut_before_control` and `_control_text`. Or keep reading it as a control that failed, but say "failed after the part was cut off".

**F3 (a documented limit, trials only):** a path containing ", " in a sample or "this run" line makes the file no record. BE04 is a tempdir trial in `/root/a, b/sub` with `/root/a, b/pytest.ini` in a sample: "line 63: no line of tests/mutation_part.py …", exit 2. Plan line 223 states this limit. A part cannot produce it (its files are `/tmp/NAME` and `/NAME`), and trial records are not given to the script in a full check. No change needed.

**F4 (minor, changed records only): the widened rule 2.8 (b) counts words only.** BJ01's first line is `a part: /x/python /x/other.py /x/r.txt -- --part 1/29`. The script reads it as a run that did not start and names it "run it again" for ever, since no run with that key will start; my reader makes it no record. The plan's parenthetical says the three words are "the Python, the script and RECORD". Checking that the second word is the script or the helper would close this; optional.

## The implementer's decisions judged
- **2.5, last order key = all the lines of the run as they stand: accept.**
  - It is content-only and deterministic.
  - AE02a and AE02b both give 0. My BF01–03 (the twin first by its lines; renamed a/z; given first) all give 1.
  - The only remaining ties are runs whose joined lines are equal. If they are unstarted, they are identical and the order changes nothing. If they started, `_twice` reports them (exit 2).
  - So no file name or path decides anything.
- **2.8 (b) widened to fewer than three words: accept.**
  - The part script always writes `shlex.join([sys.executable, script, RECORD, …])`, which has three words or more. Even an empty `sys.executable` gives `''`, and BD03 reads fine. So the widening cannot make a real record unreadable.
  - It closes the same hole as an unsplittable line: such a line has no key, so a run that did not start would be named for ever.
  - BD01–BD07 behave as the rule says. F4 is the remaining gap.
- **Other choices, checked in passing:**
  - 2.3: only the checkout's list is checked. Against a commit whose list is empty, the list script gives 0 with 326 new entries, as the block asks.
  - 2.6: one note is taken off the directory; BC01–BC08 read, including notes inside directory names, `/tmp` given, and `:` inside and at the end of a name.
  - 2.8 (c): lines are checked one by one; cut lines keep U+FFFD.
  - 2.8 (f): "," reads; ", " is the documented limit (F3).
  - The bound after a kill (1.2), as the records script uses it: a git that leaves `setsid sleep 612 &` and runs `exec sleep 613` gives exit 2 after 65.2 s with one line. The escaped process stays in its own session; I ended it by its id.

## Covered and found right
- **Phase 1 (before reading the script).** I brought my reader to 4.1–4.8 and 2.5–2.8. Defaults: control cleared by any later run (4.1); every failure line reported, wherever it stands, with its place (4.2/4.5); empty list gives 2 (4.3); `--directory` (4.4); STALE lines and unknown names of runs without a state before (4.6); runs that select nothing need no control (4.7); nothing else named for runs without a state before (4.8).
  - Cases: the 416 kept (AB07, AE02a/b → 0, AH01 → 1, AP04 → 2, AQ03 → 2, AQ04 → 1, AL-emptydist → 2, AL-buildpycache → 2) plus 67 new, 483 in all.
  - New: 7 AL clones (`tests/gone/` with only `__pycache__/`, an empty directory, `__pycache__/` beside an empty directory, `src/pytest_waves.egg-info/`, `.venv/` with only `__pycache__/`, `MUTATIONS = []` before and after the main).
  - New: BA01–18 + BA09b (failure lines before the `command:` line, between header and state before, after a partly written state before with and without its mark, after a refusal, in the `--state` form before and after its state, with the option, of a trial, after a cut-off, of a 3.8.0 run, of another commit, of a run that selects nothing, two in one run, in a run without a state before).
  - New: BB01–06 (empty list with each kind of record), BC01–08 (df keys), BD01–07 (short first lines), BE01–05 (commas), BF01–03, BH01–08, BJ01–04.
  - Self-check: 483 cases, 0 that disagree with my own expectations.
- **Cases against the script.**
  - With my own readings (476 cases): 12 differences, all explained. They are F1, F2 (twice), F3, C14 (entries before the control are dropped, as at e8d91e0), and 7 differences only in how many list items are counted.
  - With the script's readings (483 cases): 9 differences — F3, F4 and the same 7 count-only ones. The script prints one item per run that started before the `--state` form, and one per file or directory.
  - The script's readings (my reader's profile): `before_control=drop`, `this_run_files=form`, `survived_samples=this_run`, `control_own=own` (all as at e8d91e0); `control_cleared_commit=own` (block 2.1's wording); `failed_after_cut=control` (F2); `states=positional` (F1).
- **The implementer's claims hold.**
  - Exit codes on the 416 cases, against the last round's run of e8d91e0: AH01 and AQ04 0→1; AJ03 and AP04 0→2; AQ03 1→2; AE02a 1→0; every other case unchanged, AL-emptydist and AL-buildpycache staying 2.
  - AB07 lists nothing for part 7; AB06 names entries 68–78 and the directory but not the failed control.
  - The AA cases are reported as described; AA14 and AA15 (trial, option) are not.
  - AQ01 names `/root/tri:al/sub/pytest.ini`; AQ02 reads its state before.
  - The `--state` failure in `z-state-failed.txt` is reported "in a state alone".
  - The 88 + 41 cases: 0 exit codes changed in the implementer's result files, and the 88 outputs are identical apart from paths and hashes. In my rerun the script and my reader agree on 128 of the 129; the exception is L11, a "this run" line the part script cannot write, known from the last round.
- **Real records: 162 readings, never exit 2, never a crash.** They cover `records/`, `base/`, `byhand/`, groups of them, and `old-records/`. The old records were read with the scripts of 322bc21 in clones of e8d91e0's narrowed commits, kept under their own names through `git replace` so the trees are clean. Differences: 3 with my readings (two from `control_own`, one count-only), 1 with the script's readings (count-only).
- **Random combinations: 1,800 seeds with the script's readings and 600 with my own, 0 differences.** The new scenarios (failure before `command:`, after a refusal, in the `--state` form before or after its state, after a cut-off, runs that select nothing, comma and colon trials, runs without a state before) each appeared in roughly 3–9% of seeds.
- **Empty list:** the list script gives 2 with and without a commit. The records script gives 2 for every kind of record.
- **Plan §6 at 322bc21 and the docstring match the code**, except the 4.8 clause (F1), the place wording in the F2 corner, and the "the script" in the three-word rule (F4).

## Not checked
- `tests/mutation_part.py`, its trials and the 5 s bound (the part lens). Of the trials, I only read their records.
- Documents beyond plan §6 (lines 196–233, 262–263) and the two scripts' docstrings.
- The list script's other trials; I ran only the empty-list cases, the case against a commit with an empty list, and the checkout at 322bc21 (exit 0).
- CI.
- I did not run the project's suite or the mutation check. I created no stray configuration files in `/` or `/tmp`, and `$SP/review` is untouched (clean, at 322bc21).
