REVIEW OF tests/mutation_records.py AT 2884f2d — differential test against a reader of my own

All three phases are done. No defect shows on the implementer's real records. On synthetic records I found two wrong exit codes 0 by the letter of the rules, three tracebacks with exit code 1, a wrong exit code 2 in the duplicate check, and a set of readings that the rules leave open.

Paths: R = $SP/r288/R.
- `cd $R; tools/script.sh CASE` runs the script alone in `$R/repo` (2884f2d) on the records listed in `$R/cases/CASE/case.json` and prints `rc=N`.
- `$SP/x39/venv/bin/python -B diff.py [--profile script] [--show] --cases cases CASE` runs both readers.
- A case is the 29 generated parts of `cases/_base` (326 entries, each killed by 7 tests) with the files of `cases/CASE/` replacing or added.
- X is entry 265, whose name has `: `, `"` and `'`.

## Findings, most serious first

**1. WRONG EXIT CODE 0 / RULE NOT APPLIED: a line STALE never counts, so STALE followed by "killed" passes.**
- Record: `cases/D17-stale-then-killed/part-24-of-29.txt` (X is STALE) and `by-name-1.txt` (X killed later). Command: `tools/script.sh D17-stale-then-killed`.
- Script: "verdicts: 326 killed", `exit code 0`, while its own list says "with a report to the user: ... STALE ...: stop". The other ten lines of that part count as well.
- Rule: 3.4 lists when a line counts, and a line STALE meets every condition, so the lines differ: reported, no verdict, exit 1 (3.10, 4.5). That is how the implementer treats BROKEN then killed. Plan line 199: a line STALE "cannot come from the commit of the check: stop and report".
- Code: line 596 makes it never count. If the reading is "it does not hold on the commit", the same holds for its whole run; either way exit 1.
- Not among the implementer's reported decisions.

**2. WRONG EXIT CODE 0: the mark of a line is forgotten when the rule of the five tests sends the same line back and the entry has any later line.**
- Record: `cases/S01-killed-then-sent-back-in-a-marked-run-then-a-line-under-a-short-control/` (X killed and counting in its part; then killed by two of the five in a run marked for load; then killed under a control "591 tests passed"). `S01b` is the same without the "this run" line.
- Script: `rc=0`, "TO RUN AGAIN: none". `S01c` (the same without the five tests) gives `rc=1`.
- Rule (3.10): an entry whose line does not count for a mark or a missing "this run" line runs again until it has a later line that counts. Only the sending back ends "when the entry has run again, whatever that line shows".
- Code: lines 699-703, `continue` after `if line.sent_back`.
- Found by `fuzz.py` (seed 819). It needs three runs of one entry, so it is unlikely in the real check.

**3. UNDERSPECIFIED RULE, exit 0 in the script's reading: a run started with `--start-anyway` is left out of everything, like a run listed apart.**
- `M03b-killed-then-survived-under-start-anyway`: X killed in its part, later SURVIVED under `--start-anyway`: `rc=0`, nothing named.
- A later SURVIVED in a run void for its control or state is named, `rc=1` (`M02`, `M03a`, `M03d`).
- `E22-...`: a `--start-anyway` line that meets the five-tests rule is not "the first line"; a line under a short control is (`E12b`, `E25-*`).
- `F16b`: such a part holds nothing for the end check (`rc=1`).
- Rules: 1.3 says only that such a part "does not count for a full check". 3.10 names "an entry with a line SURVIVED" and "the first line ..., whatever else that line shows" without exception.
- The script's reading is defensible; the plan should say it. Code: `_of_the_check`, line 847.

**4. RULE NOT APPLIED: a name that the list lacks is looked for only in runs whose lines can count.**
- `H01b-name-that-the-list-lacks-with-3.8.0`, `H01d-...-package-more`, `H01d-...-start-anyway`: `rc=0`, and the output says nothing of the name. `H01` (in a part) gives `rc=1`.
- Rule (3.10, plan lines 225 and 229): "no line of a run of the commit of the check has a name that the list lacks".
- Code: line 735 takes `eligible` runs only.
- Related: the name is taken as the longest list name that begins the line, so a line "NAME-OF-264: and more: tests failed: 7" is credited to entry 264 (`R12`).

**5. PARSING: the words of the script's own lines are matched at the start of every line of a run, also in pytest's output after BROKEN or a control that failed.**
- `R07-output-line-that-begins-like-a-refusal`: an output line "start refused by the server" after BROKEN turns the run into "a start that was refused"; its BROKEN and SURVIVED lines vanish; `rc=0` where the rules give 1.
- Code: lines 422-447.
- I found no line of pytest that would do this, though the 3000-character tail can begin mid-line.

**6. CRASH: three tracebacks with exit code 1, one with exit code 2.**
- No `git` on the PATH: `cd $R/repo; PATH=/nonexistent $SP/x39/venv/bin/python -B tests/mutation_records.py --tests 592 ../cases/_base/part-01-of-29.txt` gives FileNotFoundError (line 345), rc=1.
- A `command:` line with an open quote (record cut inside it): `R01`, `R01b`, ValueError "No closing quotation" (line 425), rc=1.
- A line beginning "exit code: " or "cut off by signal " that does not end in a number: `R02`, `R02b`, ValueError from `int()` (lines 432, 434), rc=1.
- A record ending inside the `pytest-xdist` line of a state: `cases-extra/T01/part-29-of-29.txt` with the other 28 parts gives IndexError in `_xdist` (line 525), traceback, then "cannot read the records", rc=2.
- Cause of the first three: only `_report` is inside `except Exception`; `_head` and `_run` are not.

**7. WRONG EXIT CODE 2 (decision 3): "the same run" is told by the second of the start and the command line.**
- `R03-start-refused-twice-in-one-second` and `R04-state-form-twice-in-one-second`: one record, given once, in which the same command started twice within a second. Script: "are the same run: a record is given twice", rc=2.
- The records can then never be read without editing one, which 3.11 forbids. The real refusals took under a second (`f1-dirty.txt`).
- Code: line 309. Two runs at different places of one file are not the same run.

**8. WRONG VERDICT (corner): a "killed" line with at most five failing tests and none listed counts.**
- `N09-...` (part cut off between the line and its tests; rest by name) and `E15`: `rc=0`.
- "Those listed are all among the five" holds for none listed, and the five tests cannot be ruled out. Code: line 601, `bool(line.listed)`.
- The real window is microseconds per part.

**9. PARSING / RULE NOT APPLIED: states are read leniently.**
- A state after that ends after its pip list is read as "files 0; directories 0; processes 0" and accepted (`R05`, rc=0). Only commit, Python and the pip-list key are required (line 383); missing keys default to none (line 175).
- A state before without the `started with --start-anyway` line reads as "no" (`F28`, rc=0).
- "Started from a state as required" (3.4) is never read from the state: with a file or a dirty tree in the state before and "no", every line counts (`F15`, `N06`, rc=0). `tests/mutation_part.py` cannot write such a record, so this matters only for edited ones.

**10. PARSING: a `--part` after one that the check refuses.**
- `Q13-...`: `--part 0/5 --part 7/29`. The check stops at `0/5`; the script reads part 7/29, lets it hold entries 68 to 78, and gives `rc=0` with the entries run by name. This contradicts decision 2 in this corner (`_check_arguments`, line 483).

**11. RULE NOT APPLIED (small): the mark of a control is never shown.**
- `C08-control-marked-for-a-file`: the output has no word of the mark or of `/tmp/pytest.ini`. Not voiding the part is right (4.2).
- Plan line 218 says the script reads "the lines marked DOES NOT COUNT"; line 211 says a file that a sample shows is removed. The control's "this run" line is dropped (line 461).

**12. UNDERSPECIFIED RULE: readings the script takes that the rules do not settle.**
- A part holds what its command says, not its first line. A part killed before its first line holds its entries (`N05`, rc=0). A first line of another split goes unnoticed (`B08`). A first line "of the 325 selected" is named with a report, exit code 0 (`B11`).
- A run of the whole list is no "part" for the measure: with an earlier 3.8.0 run by name it becomes "other versions", rc=1, and the output says "no part" (`R06`). A part started with `--start-anyway`, or one of another commit, can be the measure (`Q08`).
- Entries without a line are named until a line later than that run counts, also for runs by name, whose selection the script computes from the words (`M04`, `Q12`: rc=1 although the entry is killed).
- Lines of 3.8.0 runs, other-version runs and other commits are never "the first line that meets the rule" (`E10`, `E21`, `E25-...-package-more`: rc=0).
- Two lines of one entry in the same second are ordered by the order of the records given: `I03a` rc=0, `I03b` rc=1, same records.
- The `--state` form is accepted whenever it was run and whatever its label (`Q04`, `F14`).
- An empty file is exit 2.

**13. PLAN DIFFERS FROM BLOCK: nothing of substance.**
- Plan line 221 adds "a tree that is not clean" to what is dealt with without a report, where the block has it only among what a state must not show and, for a state after, under the report.
- The script also names a process in a state before without a report, which neither has.

**14. NIT.**
- Times are not checked: `2026-13-45T25:61:61Z` is accepted (`H18`).
- The script reads the list of the working tree and the commit of HEAD, and says nothing when its own checkout is not clean. `clones/dirty` has an entry's text changed and uncommitted: "the commit of the check", rc=0. It is not under "NOT CHECKED HERE".
- The tally counts a reported entry twice ("325 killed; reported: 1; without a line that counts: 1").
- The state of a state alone is printed as "state before".
- Output kept beside the records as `*.txt` and a glob over the directory gives rc=2 at the next reading (`cases-extra/T02`).
- By the letter "its whole pip list": a pip notice in one state voids the run (`G09`, `G09b`, rc=1), while a notice in every state is fine (`H11`). `pip list` can print it (pip's `ListCommand` is an `IndexGroupCommand`). On this machine pip was installed by uv, so no notice appears. Whether it would in the environments of the check is unconfirmed.

## The three decisions
- **"BROKEN then killed counts as lines that differ": confirmed.** It follows from 3.4 and 4.5. Consequence to know: a part whose lines are all BROKEN for a cause of the environment, and which runs again, leaves all its entries reported. It is inconsistent with finding 1.
- **"A `--part` that the check refuses holds no entries": confirmed** (`B09`, `B10`), except the corner of finding 10.
- **"The same run given twice is exit 2": right in intent** (`A04`, `A05`, `N07`, `N08`), since counting a line twice would make "a second line that meets the rule". The key is wrong (finding 7).

## Covered and found right
- **Format:** every line that `tests/mutation_part.py` and `main()` of the check write is parsed as written, including states, refusal, `--start-anyway`, `--state`, samples between a line and its tests, and names with `: ` or quotes (all 326 in the base, exit 0).
- **Real records:** 26 read singly and 12 groups in clones of n1, n2, n3, n3b and full give the same exit codes and line verdicts as my reader. The 22 handmade scenarios reproduce the implementer's outputs (12 identical, 10 differing only in the order of the `records:` line).
- **Synthetic:** 230 cases covering the "Tried" list of 3.10 and every idea of the brief.
  - Right: order of records; a record with part, state and run again; other splits; a part twice; controls (failed, short, more, `?`, marked); every mark on killed, BROKEN and SURVIVED; SURVIVED without "this run" with a file in a sample; the five-tests rule at 5 and 6 tests; states after; `--state` in the wrong record or after another run; 3.8.0, other versions and other commits; entries 114 and 115; CRLF; form feed in output; binary, missing and empty files; `--tests` missing or wrong (exit 2).
  - A missing part with all entries by name gives exit 1, as the rule says.
- **Fuzz:** 1500 random combinations with my reader set to the script's readings. Exit code equal in 1499; the one difference and 15 list differences are all finding 2.

## Where my reader and the script still differ
- **Default readings:** the exit code differs in 33 of 230 cases. All are traced to the readings of findings 1, 3, 4, 8, 9 and 12 (each a choice in `reader.CHOICES`), to my stricter parsing (last line without newline, CRLF, times), to a tie, or to findings 2, 5, 6 and 10.
- **Script's readings (`--profile script`):** 17 remain: parsing and crashes (13), the tie, `Q13`, and `S01` and `S01b`.
- **Lists of what is to be dealt with:** these differ in wording and detail; I checked them by eye on about ten cases, not mechanically.
- **My own choices** where the script is stricter or equal: the reader lists the entries of a part whose control failed only as "the part runs again", and judged the control only in runs of the checkout's commit.

## Not checked, and unconfirmed
- No record of a real full check exists; the synthetic ones are built with the format strings of `tests/mutation_part.py` and the pip list of a real record.
- Not checked: `tests/mutation_part.py` and `tests/mutation_list.py` themselves, `docs/design/part_trials.py`, the architecture's record of the trials, other Pythons than 3.15.2, other systems. I ran no suite, check or part.
- Unconfirmed: the pip notice in the check's environments; the likelihood of the realistic triggers named above.
- Read-only rule: I ran `git status` once in `$SP/review` and once in `/root/workspace/pytest-waves` (both index files unchanged; the workspace's `.git` directory time moved from the lock). 112 object files under `/root/pytest-waves-check/trials/8dcacd4/*/.git/objects` show a time of 2026-12-15 06:28:59. They are hard links of the workspace's objects; none of my commands ran git there then, and I could not find what refreshed them.

## Files in $SP/r288/R
- `reader.py`: my reader, with `CHOICES` (every place the rules left a choice) and `SCRIPT_PROFILE`.
- `gen.py`: the generator.
- `cases.py`: the 230 cases, each with the rule and the expected exit code; `python -B cases.py` writes `cases/`.
- `diff.py`: the comparison.
- `fuzz.py`: the random combinations, with the 16 differing seeds kept in `fuzz/`.
- `tools/script.sh`, `tools/seed.py`, `tools/show.sh`: helpers.
- `clones/`: n1, n2, n3, n3b, full and dirty.
- `cases-extra/`: T01 and T02.
- `out/`: the outputs of the runs.
