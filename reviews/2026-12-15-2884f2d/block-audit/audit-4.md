CHECK OF THE REVISION (sha256 b0e36ed67fd6a2cb…, 116 lines), diffed against before-audit-c (c1517aa6…)

## (1) Findings 1 to 11

- **1 and 2:** resolved. 1.10 marks the check's lines, and 2.4 reads the script's own lines wherever they stand, so no position rule is left for them. i3 and i4 are cited.
- **3:** resolved in the main; one point is left, see (2a).
- **4 to 8 and 10:** resolved.
- **9:** resolved, but one condition is missing. "until it has run again as a part with the versions of the check" should add "and not started with the option": a run again with the option holds nothing either (2.11, F16b).
- **11:** resolved, every nit.

## (2) What 1.10 and the new 2.4 leave open

**a. The line that says "the line before it was cut" (1.8) has no run. AMBIGUOUS.**
- The next run writes it first, before its own command line. So it stands among the lines of the run that was cut; the script of 2884f2d groups lines by command lines (tests/mutation_records.py line 392).
- Read that way, its time becomes the cut run's last line. Two things then go wrong:
  - A run that began between the cut and the `--state` form is no longer "after the last line of that run" (2.12, third change), so it is not named.
  - The end that architecture §7 records for that run becomes the time of the `--state` form.
- Proposed, 1.8: "…before anything else, writes at the end of the line that was cut a mark that says so, and ends that line". Then 2.4: "a line that ends with that mark, and a last line without its end, is no line of its run".
  - The mark then belongs to no run.
  - A mark that is cut itself leaves the line still without its end, so the next run marks it again.
- Alternative: the run's own line comes after its command line and says that the last line before that command line was cut; the run of the cut line then ends with its last whole line.

**b. 2.4, "Nothing else in a record makes it fail". CONTRADICTION.**
- 2.3 keeps exit code 2 for a run that stands twice in one file [N08].
- Proposed: add "a run that stands twice among what was given (2.3)" to 2.4's list of what gives exit code 2.

**c. "A file that is no record (2.13)" is not defined. AMBIGUOUS.**
- Two kinds of line are not placed: an unmarked line with a time that is in no form the script writes, and a line without a time that is neither a line of a state nor a cut line. Is either one "no record" (exit code 2), or read as nothing ("Nothing else…")?
- 1.8's "one line that says what failed": say whether it goes into the record, and if so, how 2.4 reads it.
- Proposed: "A file is no record when its first line is no command line of the script, or when a line is none of these: a line of the script in a form that it writes, a line of the check with its mark, a line of a state, a line that was cut."

**d. 2.7 tells an older record only by the wording of a state after a part (1.6). NIT.**
- An older record without such a state (a part that was killed, or a start that was refused) would then be read with unmarked lines of the check.
- Proposed: add "or whose lines of the check have no mark (1.10)".

**e. Still decided by position: "The first "this run" line after the line of the control or of an entry is that line's".**
- On the script's own records this holds: it writes one "this run" line for every line of those forms, before the next such line (tests/mutation_part.py lines 483–492).
- On a changed record where a line lacks its own [X7], that line also takes the next line's "this run" line.
- Proposed: "…and before the next line of the control or of an entry".
- "The failing tests that follow it" also reads 12-space output lines after a line BROKEN or a failed control as their failing tests. This is harmless, since only a line "killed" uses them.

**f. "Cannot be told" is wider than one kind of line.** Among lines with the same mark, an output line can also read like the line of the control, the check's first line, its tally, or a failing test, not only like the line of an entry. The docstring should say so.

**g. The old rule for a `command:` line that cannot be split is gone.** For such a line that no run says was cut, say which it is: no record, or a run that did not start.

**h. 2.4's bracket "[a record in which a full disk cut it so gives exit code 0, where the whole line gives 1]" is not quite true.**
- My Y1 and Y2 were cut by hand at the place where a full disk cuts, and they are not in the wave tank.
- Say how they are made: Q04's records, with the last "this run" line of part 7 ending at "configuration fi" and the state alone on the next line.
- The other "today" in that sentence I have now run, and it holds: a `command:` line cut at "--part 1/2" reads as "part 1/2 of the whole list", entries 1 to 163 ($SP/r288/A2/Y4).

**The conflicts you asked about**
- **1.6:** none; states are lines of the script.
- **2.7's "every line … for its kind":** none for states; only (d).
- **Plan line 242:** nothing in the rules. The copies changed by hand have to carry the mark, and the worker's handmade.py edits lines by their text after the time.
- **The reviewer's reader:** it needs the mark, 1.6's wording, the lines of 1.4 and 1.7, and the line of a cut.
  - Its 230 cases (and gen.py) are in the format of 2884f2d. The new script refuses as older records (2.7) every case in which a part has a state after.
  - So they have to be rewritten in the new format before the re-run that section 5 announces.

## (3) Exit codes

**Exit code 0 although the check has not passed:** none found, apart from two:
- the accepted limit: an output line that reads like the line of an entry;
- (e), on a changed record.

**Exit code 2 for ever:**
- **An empty record.**
  - A part that cannot write its first line (the disk full at the start; making the file needs no block) leaves an empty file.
  - Today an empty file is no record [H06, rc=2, ran], and the reviewer's case marks this as open ("no record (2) or holds no run (0)").
  - Plan line 230 keeps the records "as the script wrote them", so the file stays among them, and the result is exit code 2 until someone removes it.
  - Settle it: either an empty file holds no run, or the script removes a record that it made and could not write.
- **The line of (a) cut itself.** This is possible only where less than a block can be free (unconfirmed). On a file system that allocates whole blocks, a record ends on a full block after a cut, so a later short write is written whole or not at all. The mark proposed in (a) does not depend on this.

Ran this time: H06 with tools/script.sh, and Y4 with run2.py. I wrote nothing outside $SP/r288/A2 (SP = $SP).
