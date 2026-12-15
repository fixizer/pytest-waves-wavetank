REVIEW OF tests/mutation_records.py AT ea6c291: differential test against my own reader, then a full read of the script

R = $SP/rea6/R. All three phases are done. Phase 1 was finished before I opened the script.

**Overall result.**
- The script never ended with a traceback on any input.
- On every real record of the implementer and on all 88 of the implementer's cases, it gives the exit code my reader gives, with one exception: c-deadlock, which is a question of how a trial is read.
- On my 310 synthetic cases it gives the exit code the rules give, except three cases (Z01, Z02, Z03), all corners.
- Every finding from the review of 2884f2d is fixed (list under "Covered").

What I found:
- one wrong exit code 0 (the rules give 2);
- one place where the name of a record file decides the exit code;
- several underspecified readings, a plan/block wording gap, and nits.

How to rerun one case: `cd $R; bash tools/script.sh CASE` prints the script's output and `rc=N`. `$SP/x39/venv/bin/python -B diff.py [--profile script] [--show] --cases cases CASE` runs both readers.

## Findings, most serious first

**1. WRONG EXIT CODE (0 where block 2.3 and plan line 227 give 2): a copy whose last line is partial is not "the same run".**
- Z01: `tools/script.sh Z01-copy-made-while-the-part-wrote-its-last-line` gives rc=0.
  - `part-07-of-29.txt` is part 7, killed after entry 72, followed by the `--state` form.
  - `copy-while-running.txt` is the same run without its last 40 characters, as a copy made while the part was writing the "this run" line of entry 72.
  - The case also holds `by-name-1.txt` (entries 73 to 78) and the other 28 parts.
- Z02: `tools/script.sh Z02-copy-before-the-state-form-of-a-record-that-filled` gives rc=0.
  - The record filled inside the "this run" line of entry 71. The copy was taken before the `--state` form appended the cut mark.
- The rule: exit 2 when "the lines of one being those of the other or their beginning (a copy made while the part ran)", and for "a copy made before the `--state` form" [N07].
- What the script does: `_twice` (lines 795–807) compares the raw lines exactly.
  - A cut last line is stored as `" " + partial text`, because a cut item has no time.
  - In the original, the same line is whole, or carries ` <<the line was cut here>>`.
  - So the prefix test fails and both runs are read.
- Impact in my variants: the verdicts stay right. The copy's run has no state after, so its lines never count; a duplicate line that meets the rule of the five tests would only report the entry (exit 1). I found no content-wrong 0. The trigger needs a copy made during a write, or a disk that filled, so it is unlikely.
- Suggested fix: allow the last line of the shorter run to be a prefix of the other run's line, with the cut mark taken off.

**2. UNDERSPECIFIED, exit code decided by a file name: two lines of one entry in the same second are ordered by the resolved path of their records.**
- `tools/script.sh Z07a-same-second-run-again-named-by-name-1` gives rc=1.
- `tools/script.sh Z07b-same-second-the-same-run-again-named-z-run-again` gives rc=0.
- The contents are identical. Only `by-name-1.txt` is renamed to `z-run-again.txt`. Also `cases-extra/I03-renamed`.
- Code: lines 425, 429 and 911 sort by `str(path.resolve())`.
- Plan line 225 only says that "the order in which the records are given decides nothing", which holds. But neither the plan nor the docstring says what does decide. With the procedure's names, by-name-N sorts before part-NN-of-29, which sorts before xdist-….
- It needs two runs at once, which the procedure forbids. Either say it in the docstring and plan, or order by something in the record itself, such as the start of the run.

**3. RULE NOT APPLIED (low): a run that did not start its check stays named for ever once it is run again in a record of its own.**
- `bash tools/script.sh Z04-did-not-start-then-run-again-in-a-record-of-its-own | grep "did not start"` still prints "…part-07-of-29-again.txt #1 …: it did not start its check (its command line was cut): run it again".
- This is so although `part-07-of-29-again-2.txt` later started its check with the same arguments.
- Code: line 1203, `other.command_text == run.command_text`, compares the whole command line of the script, record path included.
- Plan line 223 and block 2.4 say "until a run of the same command has started its check". Plan lines 209 and 211 give every run again a record of its own, so the item never clears. The exit code is unchanged.

**4. PLAN DIFFERS FROM BLOCK: an entry whose only lines are STALE.**
- Block 2.1 and plan line 200 say: "alone it gives the entry the verdict STALE".
- Plan line 225 says an entry with a line STALE "gets no verdict" and is reported. The script follows line 225: tally "reported without a verdict: 1", with "(the verdict of its lines that count: STALE)" (D16, D26; the implementer's 2.1b, 2.1c and L16).
- The exit code is 1 either way. Lines 200 and 225 of the plan contradict each other.

**5. UNDERSPECIFIED: a line STALE of a run of another commit.**
- `tools/script.sh D31-stale-of-another-commit` gives rc=0, with no report.
- By the letter of plan line 200 ("only those of a run started with --start-anyway and of a trial are only listed") and line 223 ("With a report to the user: a line STALE"), it would be reported, with exit 1.
- The script (lines 916–920 and 1245–1249) and its docstring limit this to runs of the commit of the check. That is the sensible reading, since such a line says nothing of the check's commit. The plan should say it.

**6. BLOCK NOT CARRIED OUT (documents):**
- Block 2.12 asked that old plan line 225 get "with the versions of the check and not started with the option". It is now line 227 ("0 when the runs without words hold every entry …"), which lacks it. Line 231 has it.
- The script's usage line (lines 6–9) lacks it too.
- The usage says "no line has a name that the list lacks", which is wider than the rule: runs with the option and trials are excluded from that check.

**7. UNDERSPECIFIED: runs made through `part_trials.py deadlock` are not trials.**
- `Run.trial` (lines 381–385) tells a trial only by its state's "(given by …tempdir)" note or by `part_trials.py tempdir` in the command line.
- So `cd $R/clones/n1; $SP/x39/venv/bin/python -B tests/mutation_records.py --tests 28 /root/pytest-waves-check/trials/r3/ea6c291/records/c-deadlock.txt` reads the deadlock run as part 1/1 in the rules, names entries 1–4 "holds it and has no line of it", and exits 1. Same for my case W11.
- Plan line 222 says a trial is told "by the command line of the run as well". Trial records are never given in a real check (plan line 228), so this is harmless. The plan should say that only `tempdir` runs are trials, or the script should tell any run of the helper.

**8. PARSING (nit, safe side): a "this run" line ends the list of failing tests.**
- `tools/script.sh Z03-this-run-line-before-the-failing-tests` gives rc=1. Entry 265 gets "no failing test is listed", although its tests follow right after the "this run" line.
- Code: line 655. Plan line 221 says "the failing tests that follow the line of an entry killed".
- The part script writes this order only when the tests come more than a second after the line (its 1 s timeout). The check flushes them together with the line, so in practice this does not happen.

**9. PARSING (nit): the first marked line of a run is taken as its first line, whatever it is (lines 672–677).**
- `cd $R/repo; $SP/x39/venv/bin/python -B tests/mutation_records.py --tests 592 $(ls ../cases/_base/*.txt | grep -v part-03-) ../cases-extra/Z08/part-03-of-29.txt` gives rc=0.
- It prints "first line of the check: <frozen importlib._bootstrap>…DeprecationWarning…", and the first line of another split (3/28) is not reported. My reader reports it.
- The part script merges the check's stderr, so a warning printed at start-up would hide the first line. The exit code is unaffected.

**10. Nits.**
- The "this run" form accepts reasons in any order, repeated, and a file reason that does not match the line's files. The implementer's L11 relies on this: "configuration files: none; DOES NOT COUNT: a file … (/tmp/pytest.ini)", which the part script cannot write.
- Lines of an entry before the control line are dropped as output (C14). Only a changed record holds them.
- A header whose command line cannot be split is accepted (`cases-extra/probe/unsplittable-header.txt`, rc=0).
- An output line of pytest that ends with the cut mark is counted among "lines cut" (T05). The implementer already reported this.

## The implementer's decisions
- **Leaves out its own outputs, including those of a failed reading: confirmed.** OUTPUT (lines 158–161) matches the first line of a reading, of one that could not do its work, and of the usage. A record always begins with a time or a cut line, so no record can be taken for an output (2.12i). One limit: an output saved with `2>&1` whose first line is a Python warning would not be recognised, and the next reading would end with exit 2. That failure is loud, not silent.
- **A sample and a "this run" line are read only in their whole form: confirmed.** The words and numbers are strict, so a line that a later write continued makes the file no record (exit 2). The details are lenient, as in nit 10.
- **Runs through `docs/design/part_trials.py` are documented as not told: confirmed for tests/mutation_part.py.**
  - This concerns the part script's list of processes. It follows block 1.3 (a process is told by what it runs, and part_trials.py runs neither script). The check and the runs that the helper starts are still told by their own processes.
  - The block did ask, in 1.7 and 2.7, that the state say when the helper gave its directory, so that the records script can tell such a run. That is done: "temporary directory: DIR (given by docs/design/part_trials.py tempdir)". The records script tells a trial by that note and by a `part_trials.py tempdir` command line, also when the state before is none.
  - The gap is finding 7: `deadlock` gives no directory, so its runs are not trials.
- **Entries without a line are named only when the run's control is ok: confirmed.** This is plan line 224; a part whose control failed or is missing is named as a whole until it has run again.
  - Consequence to know: the implementer's 2.12a (part run again, cut off before its control) gives exit 0, with only "find the cause and run the part again" named. M04 (cut off after its control) gives 1.
  - This is not a wrong 0: the first run's lines stand in both.

## Covered and found right
- **Real records:** 74 readings of the implementer's records (singly, base-whole-check, base-all in both orders, n1-all), each in a clone of its narrowed commit. 73 are identical in exit code, line counts, entries named and tally. The 74th is c-deadlock (finding 7).
- **Implementer's 88 cases:** 88 of 88 identical with the script's profile.
- **My cases:** 310 cases in `cases.py`: 227 of the last 230 kept, 3 rewritten for form 3, and 83 added for:
  - the mark on every line of the check (T01–T07);
  - cut lines: inside a "this run" line, inside a time, inside a `command:` line inside and outside a quote, inside a state's indentation, a mark that is itself cut, a UTF-8 character cut, a header that was cut (U01–U09);
  - "not read" lines and pairing across them, exit codes 3 and 4, an early cut-off, a run started between the last line and the state (V01–V10);
  - empty files, older forms (the 2884f2d header, form 2, form 4, a record starting with its state, unmarked lines, the old wording), tempdir trials, a helper state alone, a state alone outside /tmp (W01–W12);
  - a dirty, a hidden and an assume-unchanged checkout, no git (Y01–Y06).
  - Against my expected exit codes, only Z01, Z02 and Z03 differ.
- **Random combinations:** 2300 with the script's profile; one seed differed, on a generated record that the part script cannot write, explained by a reading. 300 more with my own readings: 20 differed, all in the tally and none in the exit code, all explained by the two STALE readings.
- **Fixes of the review of 2884f2d, all right:** D17, S01/S01b, M03b, H01b/H01d, R07, the crash paths (no git, R01/R01b, R02/R02b, a cut inside the xdist line), R03/R04, N09/E15, R05/F28/F15/N06, Q13, C08, D11, Q08, Q12, M04, F16b, B08/B11, R06, L03, E10/E21/E22/E25, G03b, I03 (the same code in both orders), Q04/F14, F21, the u1 pairing, outputs left out, the tally, impossible times, R12.
- **Format coupling:** the regular expressions match what mutation_part.py at ea6c291 writes. The reasons, the marks, the state keys, GIVEN and `_hidden()` are shared constants. The literal words of the script's lines match. Any drift makes a record "no line of tests/mutation_part.py" (exit 2), not a silent misreading.

## Where my reader and the script still differ
- With `--profile script`, my reader takes the 7 readings the script takes:
  - STALE alone reported;
  - STALE of another commit only listed;
  - trials are tempdir runs only;
  - same-second ties broken by path;
  - lenient "this run" reasons;
  - entry lines before the control dropped;
  - for a line SURVIVED, the "this run" line decides.
- With those, only Z01, Z02 and Z03 remain (findings 1 and 8).

## Not checked
- No real full check exists. The synthetic records use mutation_part.py's format strings and a real pip list.
- I did not run any suite or part, and did not check tests/mutation_part.py, part_trials.py or mutation_list.py beyond reading.
- I checked only Python 3.15.2.
- I did not check the plan's statement (line 207) that the user confirmed the points of 4.7, and did not measure how likely a partial copy is.

## Files in $R
- `reader.py`: 20 CHOICES and SCRIPT_PROFILE.
- `gen.py`: form 3.
- `cases.py`: run `python -B cases.py` to write `cases/`.
- `diff.py`: `--profile`, `--lists`, and a case's own arguments or environment.
- `fuzz.py`.
- `tools/`: `real.py` (real records), `impl.py` (the 88 cases), `selfcheck.py`, `script.sh`.
- `clones/`: n1, n2, n3, nc, nr, n3-dirty, dirty, hidden, assume.
- `cases-extra/`: I03-renamed, Z08, probe.
- `out/`: every output; the final ones are `final-*.txt`, `fuzz-1/2/3*.txt`.
- `old/`: the reader of 2884f2d.

$SP/review, /root/workspace and /root/pytest-waves-check were only read, and no stray configuration file is in / or /tmp.
