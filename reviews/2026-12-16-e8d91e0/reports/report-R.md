REVIEW OF tests/mutation_records.py AT e8d91e0: my reader against the script, then a full read of the script

SP = $SP and R = $SP/re8/R.
- To rerun one case: `cd $R; bash tools/script.sh CASE` shows the script's output and rc; `bash tools/mine.sh CASE` shows my reader's.
- I finished phase 1 before opening the script.

**Overall result**
- No wrong exit code 0 can arise from records that tests/mutation_part.py writes; every one I found needs a hand-changed or unreachable record.
- The script never crashed: no traceback and no "cannot read the records" on any input.
- The real records gave the same exit code as my reader in all 119 readings.
- On the implementer's 88 cases it agreed everywhere but its hand-made L11 (a "this run" line the part script cannot write; the file-reason reading, a nit from the last round).
- On my 416 cases every exit-code difference is listed below.
- 2,400 random combinations gave one difference, which is explained.
- Block section 2, 4.1 and 4.2 are carried out in the code. Two remaining wording points: Q1, and "later" (finding 5).

## Findings, most serious first

**1. WRONG EXIT CODE 0 by the letter, hand-changed records only: a run without a state before.**
- AH01: a by-name run with no state before has a line STALE. The script gives 0; plan line 201 gives 1. Line 201 lists only three kinds of run whose STALE line is "only listed": `--start-anyway`, a trial, another commit.
- AQ04: the same kind of run has a name that the list lacks. The script gives 0; plan line 228 gives 1.
- The script leaves such runs out of `stale` (line 1055) and `unknown` (line 1106), which need `run.before is not None`. It reports the run itself ("no state before: no line of it counts", line 1355).
- It cannot happen in real records: a run that started without the option always has a readable state before, because a "not read" answer refuses the start.
- Fix: read such a run as of the commit of the check for these two rules (the safe side), or say in the plan that it is read as another commit.

**2. UNDERSPECIFIED: the file name decides a full tie.**
- AE02a gives exit 1 and AE02b gives exit 0. The records are the same; only the twin file is renamed from `a-twin.txt` to `z-twin.txt`.
- The tie: the same start, place and first line, and different lines of X.
- `Item.order` (line 249) ends at the first line. After that, the stable sorts (lines 500 and 1050) keep the reading order, which is the order of the resolved paths (line 496).
- Plan line 226 and docstring line 66 say "never by the names of the files".
- It is unreachable with real records: two runs with the same record path cannot run at once (the lock, and the refusal beside a running script).
- Fix: end the key with the run's own content, or document it.

**3. UNDERSPECIFIED (the rules, the script and tests/mutation_list.py): an empty list passes.**
- `clones/emptylist` is a clone whose `MUTATIONS = []`.
- A lone state alone, a refused start or an empty part gives exit 0 from the script and from my reader. `tests/mutation_list.py` also says 0 entries and exit 0.
- Suggestion: exit 2 for an empty list in both scripts.

**4. PLAN DIFFERS FROM CODE (stricter, loud): `_hidden` uses `--directory` (mutation_part.py line 855).**
- An empty ignored `dist/` (AL-emptydist) gives "cannot read: ... not clean (ignored dist/)", exit 2.
- An ignored `build/` holding only `__pycache__/x.pyc` (AL-buildpycache) gives exit 2 as well.
- The part script would refuse to start in both cases.
- Plan line 209 says "no untracked file ... but below `__pycache__/`", so the rule allows both trees.
- Fix: list the files, or document that an ignored directory counts as a whole.

**5. PLAN DIFFERS FROM BLOCK: a run by name with 3.8.0 that was cut off.**
- Block 2.1 says it is named until "a later run" ended with its exit code. Plan line 224 and docstring line 98 say "a run".
- The code follows the block (line 1387, `header.order >`).
- In AC05 (an earlier run that ended, then a later cut-off run) the plan's letter would clear the name; the code does not. The exit code is the same.

**6. PARSING: a `:` in the temporary directory.**
- `_state` splits the `df -h DIR:` key at the first ':' (line 866). Every state of such a run then reads as none.
- AQ01: a tempdir trial in `/root/tri:al/sub` whose state after shows a pytest.ini; the script does not name the file.
- AQ02: the part reads "no state before".
- Only a directory chosen for a trial is affected (tempdir or conditions); a real part uses /tmp.

**7. NITs (hand-changed records only, or the lists only)**
- The late-signal line accepts any number (line 192). "exits with 142" after signal 15 is read (AJ03: 0, the rule gives 2).
- A first line that cannot be split is accepted (AP04). The run reads as one that did not start, and "run it again" stays named for ever because its key is None.
- Invalid UTF-8 in a line that was not cut is read (AQ03); my reader gives 2.
- A missing control is not named for a run that selects no entry: a refused `--part`, an empty part, or words that select nothing.
  - Cases: B09, B10, Q13, the real h-quoted.txt and part-0-and-2.txt.
  - The letter of 2.1 would name it. Not naming it is sensible; the docs could say so.
- After "no state before", nothing more is named for that run, so no `--state` form is asked for (W04d).
- A failure line before the `command:` line reads as "did not start: run it again", not as a control that failed.
- List granularity:
  - The script names every run that started before the `--state` form wrote the state after.
  - It names a file shown by both states of one run once.

## Q1: when a failed control stops being named

The code (lines 1394–1401) clears it only when a later run with the same arguments has a good control (ok, and the number of tests of the suite). The plan (line 224) and the docstring (line 95) say "until its part has run again".

The case is AB07:
1. Part 7's control failed.
2. Part 7 ran again and was cut off before its control.
3. Entries 68–78 were then killed by name, in a run whose control was good.

The script then gives exit 0 but still lists "part-07-of-29.txt: its control failed: no line of it counts; find the cause and run the part again". My reader by the letter (AB06/AB07) clears it.

**I recommend (b), clearing it whenever the part has run again, against the implementer's (a).**
- It is the approved sentence.
- With (a) the item stays after the check has passed and asks for a run of part 7 (about 78 minutes). That is the "run it again as a part" which 4.1 rejects: a run again cut off before its control sends its entries by name.
- (b) loses nothing the exit code relies on:
  - No line counts unless its own run's control was good.
  - The entries of the cut run again are named and run by name with their own controls.
  - A cause that persists fails those controls, which names them again.

## Q2: a failure of the script after the check ended, with no line of a control

In AA10 the check ended with exit code 2 before any control, then the script failed in the state after.
- The script lists it only without a report: "...ended with exit code 2 before the line of its control, and tests/mutation_part.py failed after it: ... find the cause and run the part again".
- The same failure after a control line (AA06) is reported: "the work stops until the cause is found".

**I recommend (a): report it.**
- The reason the user gave in 4.2, "the same script runs every part", holds here as well.
- With (b) the work does not stop.
- The same argument covers a failure before the control while the check runs. 4.2 reads that as a control that failed, without a report. The user may want (a) to cover every line "tests/mutation_part.py failed" of a run that started its check.

## The implementer's decisions and "what differed from the block"
- **Two runs at two places of one record are the same run only when both started: confirmed.** AD05, AD05b, AD08, N08, R03 and R04 agree with my reader.
- **A run with the option or a trial that did not start is listed and not named: confirmed** (AF01, AF02, AK02).
- **A git failure in one line: confirmed.** No git gives one line and exit 2.
- **The held "this run" line written twice reads as one: confirmed** (AR01 and AR02 agree).
- **2.2 widened to copies cut before the check started and inside a character: accepted.**
  - It follows the plan's "the lines of one being those of the other or their beginning", and it is loud.
  - AD01–AD04, AD06 and AD09 give 2; AD05 and AD08 do not.
  - Neither of two copies that did not start is taken as twice (AD07), as the docstring says.
  - The widening adds no exit 2 in the procedure.
- **`git status` with error output read as "not read" in the checkout: accepted.** It is "read as the command of a part reads it". AL-statuserr (a grafts file makes git print hints) gives 2 in both readers, and so does a state holding it (AN01–AN04).

## Covered and found right
- **My cases: 416 in all.** 313 are the 310 of the last round in form 4 plus 3; 103 are new, groups AA–AR in cases.py.
  - The self-check of my reader against my own expectations: 0 bad.
  - The named cases give what the block asks: Z01, Z02, A04, A05, N07, N08 give 2; Z03, Z04, Z07a/b, I03a/b, W11, N05, D31 give 0; 2.12a (as AB08) gives 1; C14 and M04 stay 1; Z08 reports another split.
- **2.1, checked in both readers:**
  - A cut-off before the control names the entries: AB01–AB05, AB12 and AB16.
  - A failure line before the control reads as a control that failed: AA01–AA03, AA12, AA16 and AA17.
  - A failure after the control is reported, and the lines before it count: AA04–AA08 and AA13.
  - Trials and runs with the option are not reported: AA14, AA15.
  - A 3.8.0 run by name that was cut off is named until a later 3.8.0 run of the commit ends (AC01–AC07).
  - A by-name run with 3.9.0 cut off has nothing named (AB15).
- **2.4, 2.5 and 2.6:** the key without RECORD (AF03–AF05); every helper command is a trial (AG01–AG04, and the real c-deadlock: exit 1, nothing to run again, the directory named); STALE (D16, D26, AH02, AH03).
- **The checkout:** skip-worktree, an untracked `.gitignore`, `x.egg-info`, `.pytest_cache`, `.claude/settings.local.json`, `.venv` all give 2; only `__pycache__` and `src/pytest_waves.egg-info` gives 0; `GIT_DIR`/`GIT_WORK_TREE` pointing at another clone are ignored.
- **The late-signal line and the early handler:** AJ01, AK01–AK03 agree.
- **Real records:** 119 readings (each record alone, base-whole, base-all both orders, n1-all both orders, byhand, records beside the script's own outputs), each in a clone of its narrowed commit. Same exit codes; the list differences are only the ones above.
- **Random combinations:** 1,800 with the script's readings (one difference, seed 609: a generated SURVIVED "this run" line that disagrees with its samples, explained), and 600 with my own readings (none).
- **Coupling with tests/mutation_part.py:**
  - Shared constants: the keys, the form, the mark, the cut mark, UNREAD, GIVEN, the reasons, HELPER, LIMIT, and `_hidden` itself.
  - Duplicated as regular expressions: the script's own line forms. A drift there makes the file no record (exit 2), loud, apart from finding 7's late-line number.

## Where my reader and the script still differ, and why
SCRIPT_PROFILE in reader.py holds the readings the script takes. With it, every remaining difference is list granularity, AQ01, AQ03, AP04's naming, or the rule differences of findings 4 and 7.
- `before_control=drop`
- `this_run_files=form`
- `control_cleared=good` (Q1)
- `stale_unknown_commit=listed` and `unknown_no_state=skip` (finding 1)
- `hidden_way=directory` (finding 4)
- `header_unsplittable=accept`
- `tie=content-path` (finding 2)
- `late_number=any`
- `control_noentry=skip`
- `control_own=own`
- `no_before_stop=yes`
- `survived_samples=this_run`

## Not checked
- No suite was run and no part was started; there is no real full check.
- tests/mutation_part.py, part_trials.py and mutation_list.py were read only for the format, apart from the empty-list run.
- Only Python 3.15.2.
- I did not measure how often a real record could hit findings 1, 2 or 6.

Everything is in $R: reader.py (CHOICES, SCRIPT_PROFILE), gen.py, cases.py with its index in notes/cases-e8d91e0.txt, diff.py, fuzz.py, tools/, clones/ and out/ (final-*.txt, fuzz-*.txt). No stray configuration file is in / or /tmp. The review repository and /root/pytest-waves-check were only read.
