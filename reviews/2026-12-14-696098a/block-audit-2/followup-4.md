# Check of `696098a-followup.txt` (sha256 `fd9023ca...`) against the published text (`e88a515a...`)

Seven things need a change before relaying: B1 to B3, C1, C2, D1 and D2. C3 is a question for the user.

## (a) Against the repository at 696098a

Nothing is wrong. The step of 4.6 can run in that job as it is set up: the form without a commit needs no history, and `tests/mutation_check.py` imports only the standard library.

One gap: two places state the neighbouring thing and are not named.
- Plan line 174: "CI does not run the mutation check (below)". Proposed: add "; it runs the check of its list (above)".
- CLAUDE.md line 25: "When you change the code, update the script's list to match." Proposed: add "CI checks it at every push, with the script of 3.6."

## (b) Contradictions

**B1. 3.4, "For each entry, the last line that counts, by the time of the line, is its verdict"; 3.10, "its verdict, the last line that counts (3.4)".** This is the rule that 4.5 now rejects ("letting its last line decide"). When the lines that count agree, "last" decides nothing; when they differ, there is no verdict. The worker would state the rejected rule in plan §6.
- Proposed, 3.4: "For each entry, the verdict is that of its lines that count when they agree; when they differ it has none and is reported (4.5)." 3.10 likewise.

**B2. 4.5 leaves out one point of the old 3.7 list:** "what is named as to be dealt with before the next part starts". By 3.7, whatever is not in 4.5 belongs to 4.2, which is older than that point.
- Proposed, a bullet: "What the script names as to be dealt with before the next part starts, with a report to the user or without one, and that the versions of the check are read from the part that started first (3.4, 3.10)."
- 4.5 names nothing that the old list lacked.

**B3. "The rule of line 208" has two halves in the plan:** "every entry that survived, and every entry with at most five failing tests ...". Read on the whole rule, 3.4's "the first line that meets the rule is sent back" makes a first line SURVIVED not count. SURVIVED then "killed" would then give "killed" and exit code 0, against 4.5 and against the trial.
- Proposed, 3.4: "... when the rule of line 208 for an entry with at most five failing tests does not send it back (a line SURVIVED counts; line 195 has what follows)".

## (c) Cases under the stricter rules

The four cases you name have no gap, apart from B3 and C2:
- BROKEN then "killed", and "killed" then SURVIVED: the lines differ, so the entry is reported.
- Sent back by line 208, then SURVIVED: the verdict is SURVIVED, and the entry is named for line 195.
- Marked, then killed by the five only: the second line is sent back, and the third decides.

**C1. Exit code 0 while an entry is still named to run again.** An entry with an older line "killed" that counts and a later line that does not count (marked, no "this run" line, or sent back by line 208) keeps the verdict "killed". The run again that the plan asks for could make it one of the two kinds.
- Proposed, the exit code: "... and no entry is named as to run again by name". Add a trial: "a line 'killed' and a later marked line of the same entry (exit code 1)".

**C2. 3.4, "the line of that run again".** If that line is marked and does not meet the rule, the entry runs once more. A third line that meets the rule is then neither the first nor "the line of that run again", and can be read as counting.
- Proposed: "Any later line of the entry that meets the rule as well is not sent back once more and does not count by itself: ...".

**C3. Not decided; for the user.** A line SURVIVED of a marked run does not count, so SURVIVED (marked) then "killed" passes with exit code 0. By 4.2's own reasoning a mark cannot make a test pass; only a file of the eight names can, through the skip. Such an entry is the second kind in substance.

## (d) Not doable as written, or two readings

**D1. 3.4, "a run of those tests alone against a copy of src/ with the entry applied ...; plan §6 gives the commands".** No command of the repository makes such a copy: `main()` makes and removes its own, and it is not to change. Where and when the run is made is also not said.
- Proposed: "plan §6 gives the commands, written out or as a helper beside the check: copy src/ outside the clone, replace the entry's text, run the five tests with the options of the check but `--tb=short`, with the Python of the check's environment, between two parts, in a temporary directory with no file of the eight names above it".

**D2. 3.10, "with the failing tests of each line".** A record lists at most four (plan line 193 says so).
- Proposed: "with the failing tests that each line lists (at most four of N); all of them come from a run as in 3.4".

**D3. 3.4, "its line counts when the failure is found to be the entry's doing", beside 3.10, "no verdict from the script".**
- Proposed: "... and its line is taken as counting when the check is closed by hand (3.10)".

**D4. 4.5 says "line 195 gets the sentence, with the date", but says nothing of the kind for line 208.**
- Proposed, second bullet: "line 208 gets these sentences, with the date".
