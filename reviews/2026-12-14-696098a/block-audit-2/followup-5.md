# Last check of this round: `696098a-followup.txt` (sha256 `06fa01a2...`) against `...-strict-1.txt`

## (1) The points of last time

(a), B1, B2, B3, C1, C2, C3, D2, D3 and D4: resolved.

D1: resolved. One thing is left: the run of 3.4 uses the clone and the environment of the check between two parts, and line 205's exception (3.10, last bullet) names the two scripts only. Proposed: "... line 205 gets this exception, and it holds for the run of 3.4 as well."

## (2) The third point of 3.4

4.2's sentence on the control and 3.10's bullet "to run again by name" do not contradict it. Four things do, or are missed:

- **Line 209 and the docstring of `tests/mutation_part.py`.** The script will still print "DOES NOT COUNT: a load of 16 or more" after a line SURVIVED, and line 209 and the docstring say that such a line does not count. 3.5 passes only the mark of 1.5 on to them. Proposed, in 3.5: "Line 209 and the docstring also get the third point of 3.4: after a line SURVIVED the words 'DOES NOT COUNT' hold only for a file of the eight names."
- **3.7.** It says that "the points of 4.5 ... were decided on the same day", while 3.4 and 4.5 call the third point the review's reading. Proposed: "..., and that the third point of 3.4 is the review's reading, of which the user was told."
- **"It counts all the same".** The parenthesis in 3.4's first sentence scopes this to the mark, so a run whose control failed, whose state after differs or that has another `pip list` is excluded. One clause removes the doubt: "The mark alone does not keep it from counting; every other condition holds for it as for any line."
- **A mark for a gap or for the stall of 1.5.** The reason given ("cannot make one pass") does not fit this mark: for that time nothing was sampled, so a file of the eight names cannot be ruled out. Counting such a line SURVIVED is still the safe side, since the entry is then reported and not passed. Say that, or leave the gap out with the file. A run marked for a file and for something else should also be named: "unless the mark names a file of the eight names, alone or with another reason".

## (3) Exit code 0 with an entry of the two kinds, or an entry between the rules

One sibling of C3. A line SURVIVED without its "this run" line (the last line before a cut-off) does not count, so SURVIVED then "killed" gives "killed" and exit code 0. The samples of that run are in the record, so the script could look for a file of the eight names itself. This is for the same reading as the third point, or to leave.

One trial reads two ways now. "An entry with two lines of which the later does not count" has no expected code, and with a later line that is marked it is the new trial (exit code 1). Proposed: "... of which the later is in a run whose control failed ('killed', exit code 0)".

Otherwise: nothing.
