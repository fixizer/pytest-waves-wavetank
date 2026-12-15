AUDIT OF THE REVISED BLOCK 2884f2d-followup.txt (sha256 c1517aa6b64705f7…, 115 lines)

SP = $SP. Everything I wrote is in $SP/r288/A2/: run2.py, my records Y1 to Y3, the case outputs (*.out) and worddiff.txt.

The block is not ready. The last round answers every point of audit-2, but it introduced new problems:
- The new wording of 2.4 misreads two kinds of record the script really writes (findings 1 and 2).
- A record that fills mid-line can still give exit code 0, or exit code 2 for ever (finding 3).
- 2.11 and 3.4 contradict each other on runs started with the option (finding 4).
- 2.2 now reads as changing a sentence of the user's decision of 2026-12-14 (finding 5).
The rest is smaller.

## Findings, most serious first

**1. 2.4: "'cut off by signal' is the script's only where nothing but the state after follows it in the run". WRONG FACT.**
- The sampling thread keeps running while the handler ends the processes and writes the state. Nothing stops it before `os._exit` (tests/mutation_part.py lines 435–446 and 459–468; `done` is set only on a normal end, line 497). Neither 1.4 nor 1.5 stops it.
- Two records of 2884f2d have a sample in exactly that place. In the wave tank, reviews/2026-12-15-2884f2d/records/i3-second-term.txt and i4-second-int.txt, lines 35–37 read: "cut off by signal 15", "sample: …", "state after the part was cut off". The window is the 1 to 2.5 s the handler takes, and a sample comes every 15 s.
- By the letter these runs were not cut off. The block does not say what the line is then (it is not output, since no line BROKEN comes before it).
- The text before the last round ("taken from the last such line of a run") did not have this problem.
- Proposed: "'cut off by signal' is the script's only where nothing but samples and the state after follow it in the run".

**2. 2.4: "After a line BROKEN or a control that failed, what follows its "this run" line, up to the next line of an entry or the tally of the check, is output and read as nothing else, but for the samples". CONTRADICTION.**
- After a control that failed, the check prints pytest's output and returns (tests/mutation_check.py lines 2526–2529). No line of an entry and no tally ever follow.
- So by the letter, "exit code: 1" and the state after are output and "read as nothing else". The sentence just before says the opposite: "'exit code:' only as the last line before the state after". The run then has neither an exit code nor a state after, and the `--state` form gets named.
- The same happens after a line BROKEN in a part that is cut off or killed before its next line of an entry.
- The last round dropped "or the exit code" from the end of that stretch.
- H03 ("stays as now") does not show the problem: its record has a tally after the failed control (part-07-of-29.txt line 72), which the check never prints. The reviewer's reader gets this right (reader.py line 460).
- Proposed: "After a control that failed, all that follows its "this run" line, and after a line BROKEN, what follows its "this run" line up to the next line of an entry or the tally of the check, is output and read as nothing else, but for the samples, which the script writes among it, and the lines with which the script ends the run ("cut off by signal", "exit code:" and the state after), read as above; none of it makes the script fail".

**3. 1.8: "a run that finds the last line of the record without its end begins a new line before it writes", with 2.4: "A `command:` line that cannot be split is that of a run that did not start its check". MISSING. This gives exit code 0 where the check has not passed, and exit code 2 for ever.**
Only two kinds of cut line get a reading: a cut `command:` line that cannot be split (2.4), and a cut state (2.7). Every other line that a full record cut is read as a whole line.
- **A cut "this run" line hides a mark.** If the "this run" line of a marked run is cut before "; DOES NOT COUNT: …", it reads as unmarked, and the line counts once the `--state` form has written the state after. I ran this with the script of 2884f2d, which reads it the way the block's rules do. On Q04's records, the last "this run" line of part 7:
  - marked for load: "does not count", entry 72 named, exit code 1 ($SP/r288/A2/Y1);
  - the same line ending at "configuration fi", with the state alone on the next line: "counts", nothing named, exit code 0 ($SP/r288/A2/Y2).
- **A cut inside a time stamp.** If the cut falls inside the 20 characters of a time, the line has no time: "cannot read", exit code 2 ($SP/r288/A2/Y3). Since the records are kept as written (plan line 230), that is for ever.
- **A `command:` line cut outside a quote** can still be split, but into other arguments. For example `--part 1/2` from `--part 1/29` reads as a run that started and holds entries 1 to 163.
- **A cut sample** (v1-record-full-copy was cut inside one) reads as a sample that shows two files (line 436), which 2.9 would then name.
- Proposed:
  - 1.8: "…begins a new line and first writes that the line before it was cut."
  - 2.4: "A line that a later run says was cut, and a last line without its end, is no line of its run and makes the script fail in no way: a line of an entry whose "this run" line was cut has none, and a run whose `command:` line was cut did not start its check, whether or not that line can be split."
  - Section 5 gets two trials: a record that fills inside a marked "this run" line, and one that fills inside a time.

**4. 2.11, first bullet: "What its states show of the machine (…, a tree that is not clean) is still named. A change as well: what concerns its lines (…, a state after that differs or is missing) is not named any more". Against 3.4, third bullet: "without a report it holds for a state before only, which a part started with the option can show". CONTRADICTION.**
- A tree that is not clean in a state after is a state after that differs (plan line 216; `_differs`, line 515).
- So for the state after of a run started with the option, the block gives three answers:
  - named, by 2.11's first list;
  - not named, by 2.11's second list;
  - named only with a report, by 3.4 together with plan line 216.
- Q08's trial is such a run. Today the script reports it: "its state after differs from its state before (a tree that is not clean)" (ran).
- Proposed (recommended):
  - 2.11: "…is still named; a tree that is not clean, in either of its states, without a report."
  - 3.4: "without a report it holds for a state before, and for the state after of a run started with the option (2.11)."
- The alternative: keep plan line 216's report for every run, and take "a state after that differs" out of 2.11's second list.

**5. 2.2: "the naming ends when a second line of it meets the rule of the five tests: the entry is then reported, and no later line of it can count, which would have no end for an entry that only those tests kill (plan line 212)". AMBIGUOUS; read as a rule, it changes the user's sentence.**
- Read as a rule, "no later line of it can count" contradicts plan line 212, the user's decision of 2026-12-14: "A later line of the entry that does not meet it counts like any other line". 2.10 puts this sentence into plan line 222, next to 212.
- Read as a reason, the grammar does not carry it ("can count, which would have no end"). The text before the last round had it as the reason.
- No exit code depends on it: the entry is reported either way (plan line 223). But 4.7 lists 2.2 without saying that it touches plan line 212.
- Proposed: "Whatever names an entry (…), the naming ends when a second line of it meets the rule of the five tests, and the entry is then reported (plan line 212): for an entry that only those tests kill no later line counts, and the naming would have no end."

**6. 1.7 "(the user's decision, 4.5)"; 2.1 "Wanted (the user's decision, 4.2):"; 2.11 "The user's decisions of 2026-12-15 (4.3, 4.4, 4.6) in the script." WRONG ATTRIBUTION (in place).**
- Each label heads the whole item, and each item then carries points that 4.7 gives to the review:
  - in 1.7: the helper's directory, what the `--state` form says, and that the check's own directory is not compared;
  - in 2.1: "Neither a mark … nor a missing "this run" line keeps a line STALE from counting …";
  - in 2.11: "What its states show of the machine … is still named … not named any more".
- Only 4.7 separates them, and the plan will be written from the items.
- Proposed: put "(the review's, 4.7)" before each of those sentences.

**7. 2.7: "A run whose temporary directory was given by the helper (1.7) is a trial: … no line of it counts, and it holds nothing for the end of the check, as a run started with the option". AMBIGUOUS.**
- 2.11 says more about a run started with the option: it is not the measure, none of its lines is the first that meets the rule of the five tests, and none of its lines names an entry.
- A line that does not count can still be the first that meets that rule ("whatever else that line shows", plan line 212; E07, S01), and a mark names an entry.
- So by the letter, a trial can:
  - be the measure (2.12's second bullet leaves out only "started with the option");
  - send an entry back;
  - name entries for its marks;
  - give exit code 1 through a name that the list lacks (2.5 leaves out only what 4.3 leaves out).
- The records of a real check include no trials (plan line 226), but the trials of plan line 242 are given to the script.
- The helper also runs the `--state` form (docs/design/part_trials.py lines 54–56 pass any arguments to the script). A state alone written that way is placed nowhere.
- Proposed:
  - 2.7: "…is a trial, used in no rule, as a run started with the option (2.11): it is listed as one, each line with its marks, …; its directory is no reason of the refusal. A state alone written through the helper is the state after of a trial only."
  - 2.12, second bullet, and 2.5: "not started with the option and no trial (2.7)".

**8. 2.12, first bullet: "since the check then read another list [B08]". WRONG FACT.**
- B08's command is `--part 3/29`, and its first line is "part 3/28: entries 24 to 35 of the 326 selected". That is the same list of 326 with another split.
- The check takes its bounds from the count and K/N alone (tests/mutation_check.py lines 2511–2516). So it got other arguments than the record's command line, not another list.
- A list of another length is B11's case, and the script already reports it today (line 731).
- Proposed: "…with a report to the user, since its lines are then not those of the command that the record shows [B08]".

**9. 2.12, third bullet: "As now: … a part that ran with 3.8.0 or with another `pip list` holds nothing for the end of the check [G03, G04b]: it runs again as a part, as after a control that failed". AMBIGUOUS.**
- After a control that failed, the script names the part: "find the cause and run the part again" (line 684; plan line 221).
- Today, neither G03 nor G04b is named that way (both ran):
  - G03: nothing to deal with, with or without a report, nothing to run again; only "missing 68 to 78", exit code 1.
  - G04b: a report that "no line of it counts", with no word about running the part again.
- So "As now" and "as after a control that failed" disagree on whether the script names the part.
- A part like this that was also cut off runs again whole, which plan line 200 rejects for a cut part. It still ends, because a run again that is cut off holds its entries (plan line 198), but the bullet does not say so.
- Proposed: "As now: … holds nothing for the end of the check [G03, G04b]: only "missing" names it, until it has run again as a part with the versions of the check, also when it was cut off (a run again that is cut off holds its entries, plan line 198); until then the exit code is 1, …". If instead the script is to name it as after a failed control, mark that as "A change".

**10. 2.1: "No rule names an entry with a line STALE to run again: the work stops at it (plan line 199), and only a decision ends that." MISSING.**
- The exit code on those records is then 1 for ever, by design. A line STALE that counts gives the verdict STALE, and a later "killed" only makes the lines differ (4.2). That fits "stop and report".
- But no way out is named. Plan line 223 closes by hand only two kinds of entry: one whose lines differ, and one of which a second line meets the rule of the five tests. An entry whose only line that counts is STALE has a verdict, so it is neither kind. A new check (plan line 226) is not named either.
- Two corners:
  - 2.12's new rule for F21 names "its entries" to run again by name. That would name an entry whose line STALE is in that run.
  - A line STALE of a run started with the option is named for nothing (2.11; today line 687), although 2.1 says it "stays among what is reported".
- Proposed: "…and only a decision ends that: the check is closed by hand (plan line 223 gets such an entry as a third kind) or started again as a new check (plan line 226); a run again by name cannot end it. A line STALE of a run that is used in no rule (2.11) is only listed."

**11. NITs**
- **1.9, "the moments of the mark of 1.5":** this block's 1.5 is the blocked output. The mark meant is the one for a run that began while the script stood still (the last block's 1.5; plan line 214). Say that.
- **2.4, "'exit code:' only as the last line before the state after":** the handlers are given back before that line is written (tests/mutation_part.py lines 495–499). So a stop during the state after leaves it as the last line, with no state after. Say "the last line of the run but for its state after".
- **2.4's first sentence** lists R01, R01b, R02 and R02b under exit code 2, and later sentences take them out ("no exit code 2 for them"; "none of it makes the script fail"). Take them out of the first list.
- **2.4, "such a run is named as one that did not start, and is started again":** the naming has no "until". Say "until a run of the same command has started its check".
- **2.7, "(a state after whose directory is not `/tmp` is that of a part started with the option, 1.7)":** add "or of a trial through the helper".
- **2.12, the `--state` bullet:** the list of what does not prevent the pairing lacks a run that did not start its check (2.4). Add it.
- **2.12, second bullet:** when no run without words is given, the measure is not said. Today it is "no part: the run that started first" (L03, ran). The trials of plan line 242 give such sets.
- **2.12, third bullet:** it changes plan lines 225 and 229 but not plan line 194, which says when the check has passed. Take a part with 3.8.0 whose entries are then all killed by name with the versions of the check: line 194 says passed, line 229 says not.
- **4.7, "(but for the option in its second bullet, which 4.3 decides)":** the third bullet's "not started with the option" for plan lines 225 and 229 is 4.3's as well (F16b).

## Item 1: audit-2's points

**B1 to B11**
- **B1:** resolved as proposed, but the adopted wording has two defects of its own (findings 1 and 2).
- **B2:** resolved: no line counts and the run holds nothing. The rest of "used in no rule" is not said (finding 7).
- **B3:** resolved. NIT on the parenthetical (finding 11).
- **B4:** resolved as proposed; it creates the contradiction of finding 4.
- **B5:** resolved the second way: a run between prevents the pairing, and its entries are named to run again. NIT on the list (finding 11).
- **B6:** resolved; the new wording is finding 5.
- **B7:** resolved by 2.1's two sentences; how it ends is finding 10.
- **B8:** resolved: plan lines 225 and 229 get the words. NIT on line 194.
- **B9:** resolved (see item 2 below).
- **B10:** resolved: section 0 now says "the fifth, a line BROKEN and a later line "killed" as lines that differ".
- **B11:** resolved: 2.7 gives an older record exit code 2, and section 5 asks for the old format where needed.

**Findings 1 to 20**
- **1:** resolved ("the lines of one being those of the other or their beginning").
- **2, 12 to 15, 18:** resolved; unchanged by the last round.
- **3:** resolved: "an earlier line SURVIVED or BROKEN", and Q01 stays named.
- **4:** resolved as chosen: M04 stays 1.
- **5:** resolved ("with a report"), but the reason given is wrong (finding 8).
- **6:** see B2 and B3.
- **7:** see B1.
- **8:** see B6.
- **9:** see B5.
- **10:** resolved ("today").
- **11:** resolved: the E25 case is named fully, G04b is added, and the words go into lines 225 and 229. See finding 9.
- **16:** resolved (section 5 has the SIGKILL trial).
- **17:** resolved; B10 resolved.
- **19:** resolved: 2.13 now uses the endings that the check prints.
- **20:** resolved: one clock, `CLOCK_BOOTTIME`. NIT on "the mark of 1.5".

**(c)**
- **1:** resolved (2.7). The rest is finding 7.
- **2:** resolved (2.1).
- **3:** resolved as B1 proposed, but see findings 1 and 2.
- **4:** resolved (2.13).
- **5:** now a rule of the review's, listed in 4.7. Exit code 1 lasts until the part runs again as a part, not for ever. See finding 9 and the NIT on line 194.
- **6:** M04 and F21 each end with one more run by name.
- **The related R01 case:** resolved for a `command:` line that cannot be split. Other cut lines remain (finding 3).

## Item 2

- **2.1 against 4.2, 2.11 and 3.10's exit code.** It fits 4.2; the new sentences add what 4.7 gives to the review. The exit code is then 1 for ever on those records, by design, and that is consistent with "stop and report". What is missing is how it ends, plus the option corner (finding 10).
- **2.4 against 1.8 and F21.** They fit. 1.8 keeps the cut line as a line of its own, 2.4 reads it as a run that did not start, and only a run that started its check prevents the pairing. The gaps:
  - "cannot be split" misses a cut outside a quote (finding 3);
  - the enumeration of what does not prevent the pairing, and the missing "until" (finding 11).
- **2.12's third bullet against the cut-part rule.** The prompt's "plan line 196" is plan line 198 at 2884f2d; line 196 is "When `src/` changes … every part runs again", and the rejected alternative is line 200. There is no contradiction in effect (finding 9).
- **2.7 against 1.7 and 2.11.** It is consistent with 1.7. Against 2.11 it is incomplete (finding 7).
- **4.7.** It is complete for sections 1 and 2 as far as I can see, and it contains nothing that 4.1 to 4.6 decide. But:
  - its 2.2 hides a change to plan line 212 (finding 5);
  - its reading of 2.11 contradicts 3.4 (finding 4);
  - the labels in place contradict it (finding 6);
  - its exception for the option is too narrow (finding 11).
  - Not listed, and I would leave them out as corrections: 1.8's refusal of a RECORD that is not a regular file, and the new line after a cut.
  - Outside sections 1 and 2: the worker's decisions in section 0 are confirmed by the review, not by the user. The block does not say whether the user is asked about them, or about what it says follows from the fifth (a part whose lines are all BROKEN and that runs again leaves each entry reported).

## Item 3: exit codes

- **Exit code 0 although the check has not passed:** Y2 (ran: rc=0, against rc=1 for Y1). Nothing else found under the rules as they now stand. Trials through the helper (finding 7) only matter when trial records are given to the script.
- **Exit code 1 for ever although the check has passed:** none found.
  - A line STALE gives 1 for ever, but such a check has not passed (4.2).
  - M04, F21, and parts with 3.8.0 or another `pip list` (G03, G04b, both ran: "missing 68 to 78", rc=1) give 1 only until one more run.
- **Exit code 2 for ever:** Y3 (ran: rc=2, "cannot read").

## What I ran, and what I could not confirm

- With tools/script.sh (the script of 2884f2d, read-only): G09, G09b, H11, Q08, B08, F21, D11, G04b, G03, F16, F16b, F25, M03b, E10, E21, E25-first-meets-in-a-run-package-more-then-part-then-by-name, L03.
  - G09, G09b and H11 are cases with pip's update notice. That needs no change, because pip 26.3 makes no version check in a plain `pip list` (notes.md line 51).
- With $SP/r288/A2/run2.py, the same script on the 29 base parts with Q04's records changed: Y1, Y2, Y3.
- Records read in the wave tank: i3-second-term, i4-second-int, i6-verdict, i7-pending, u4-cut-off, v1-record-full-copy.
- Unconfirmed:
  - I did not run tests/mutation_part.py. That the sampling thread writes during the handler comes from its code and from the i3 and i4 records. That a full record can be cut where Y2 and Y3 put the cut comes from v1 (cut inside a sample) and from partial writes in general; I did not trigger it.
  - I read only the local clone of the wave tank, not the remote.
