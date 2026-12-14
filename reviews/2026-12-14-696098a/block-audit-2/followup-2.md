# Last check of `696098a-followup.txt` (sha256 `eaff6a45...`, 15:08:11 KST) against `...-before-audit2b.txt`

The new 3.10 has one real defect left (b1) and one hole (b2); the rest of (b) is small. Outside 3.10 I found nothing wrong.

## (a) B1 to B12, C1 to C10

- **Resolved:** B2, B4, B5, B6, B7, B9, B10, B11, B12, C1, C4, C5, C6, C8, C9, C10.
- **B1, partly.** A control that failed no longer keeps the exit code from 0. A control that is `ok` with fewer tests still does: see b1.
- **C3, resolved as worded**, but that wording is the cause of b1.
- **B3, partly.** The second bullet is right now; what it names has no place in the third: see b3.
- **B8, partly.** The pointer is right; the new clause is wider than meant: see b6.
- **C2, partly.** Undefined when no part is among the records: see b5.
- **C7, partly.** The side is right; whether the lines count is not said: see b2.

## (b) The new 3.10

**b1. Exit code 1 for ever although line 192 is met.** "Every control line `ok` of a run of the checkout's commit gives the number of tests" is one of the checks that must "hold" for 0. A control that is `ok` with 588 tests stays in the records, so after its part has run again the code is still 1. This is the likeliest incident (a stray file: "A skip lowers the number", line 197), and it contradicts "What it names as to be dealt with does not change the exit code by itself". The trial "a control with one test less" has no expected code, and no trial has that part run again.
- Proposed: "a control line `ok` that does not give the number is named; no line of its run counts (3.4), and by itself it does not change the exit code, as with a control that failed." Add the trial: "a part that ran twice, the first time with a control `ok` with one test less (exit code 0)".

**b2. Exit code 0 although line 192 is not met.** A run whose `pip list` has one package more is named with a report, but nothing says that its lines do not count. 3.4 asks only for "the versions of the check", which such a run has. With another plugin of pytest in the environment (line 205), its "killed" lines would give verdicts.
- Proposed, third bullet: "... (line 199); no line of such a run counts". In the trial: "once with one package more (its lines do not count)".

**b3. A fact without a side.** "What a state shows that must not be" (a file of the eight names, a directory or a process of a check) is in neither group of the third bullet.
- Proposed: "Without one: ... and a file of the eight names or a directory that a state shows, which is removed before the next part (3.3, 1.7). With a report: a process of a check in a state after, since something ran beside the part (line 211)."

**b4. The two lists have no end in time.** The last output is committed as the record of the check (3.11). As written it would still name an entry "to run again by name" that ran again long ago, and a control whose part ran again.
- Proposed: "An entry is named as to run again until it has a later line that counts; a control or a missing state after until the part has run again or the `--state` form has been run."

**b5. Not decidable from a record.**
- "The part that started first" does not exist when the records given hold no part (trial (a) alone, the two runs with 3.8.0 alone). Proposed: "where the records hold no part, it says so and compares the runs with the one that started first".
- "A directory ..., which is the part's own": no record names the check's directory. Proposed: "one directory that the state before did not show". The exception should also cover a kill of the whole group, which leaves the directory too: "after a cut-off or a kill".

**b6. Exit code 1 for ever, corner case.** "No line has a name that the list lacks" also catches a line of a run of another commit, where a renamed entry is legitimate.
- Proposed: "no line of a run of the checkout's commit".

**b7. "What it does not check" misses one thing.** Line 195 asks for a line with 3.8.0 for every entry that survived; the list names only entries 117 and 119.
- Proposed: add "and that an entry that survived has its line with 3.8.0 (line 195)".

No item is on the wrong side. No trial's expected result contradicts the rules. The check of two commits ends with 1 by design, as the text says.

## (c) Anything else

Nothing else found.
