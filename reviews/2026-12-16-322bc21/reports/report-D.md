# Review of the documents and docstrings of 322bc21 against `prompts/e8d91e0-followup.txt`

I could not save this as `$SP/r32/D/report-D.md`: the environment refuses report files from a subagent. The full report is below; please save it if you need the file.

## Verdict

Every item of the block's sections 1 to 4 that needs a document change has been made, in the places the block names. I found no rejected alternative or reversed decision deleted. Every rejected clause of e8d91e0 is still there:
- plan: "rejected" 28 → 36, "Rejected" 8 → 8;
- architecture: 3 → 6;
- open items: unchanged.

The implementer's own choices are marked as the implementer's:
- the 5 s bound;
- "all the lines" as the last order key;
- the widening of 2.8 (b) to fewer than three words;
- the reading of `,` in 2.8 (f);
- the refusal of bytes that are not UTF-8, as the block words it.

On the behaviour, plan §6 and the docstrings match the code of 322bc21, with one exception: the "195 seconds at most" figure (finding 5). I checked these points in the code:
- the 5 s wait in `_end_group`, the same in `_answer`;
- the signal windows (`pthread_sigmask` around the first line, the state alone's one write, the refusal, and giving the handlers back);
- the failure line before the `command:` line, with `KeyboardInterrupt` and `SystemExit` re-raised;
- the empty-list refusal in both scripts;
- `run.before is None` in `_of_the_check` and in `_dealt`;
- the order key `(time, start, position, first, whole)`;
- the whole `df` key, with its notes taken off;
- the `_hidden` rule;
- the new `inject` points, and the watchdogs of `inject` and `deadlock` holding the signals;
- `blockmark` refusing before it writes.

The errors are mostly in the new record in architecture §7, plus one attribution gap:
1. The record of the trials of the round of e8d91e0 repeats the wrong fact about `failinside` that the block's 1.3 (a) pointed out, and overstates several other trials.
2. The reasons of 4.1, 4.4 and 4.8 are not marked as the review's.
3. The plan and the architecture misstate what the review found for the last line of a state alone or of a refusal (1.3 (b)).
4. The record says every item of the last round was carried out, dropping the block's exceptions.
5. The figure "195 seconds at most" is contradicted by this round's own trial, which took 196.00 s.

Other checks:
- No figure that must not change has changed: 326, 29 parts, 592, 1970, 2130, 83 minutes, 6.0 minutes, 355, 369 and 2 MB appear as often as before in the plan, the architecture, the open items, CLAUDE.md and the README.
- `git diff --stat e8d91e0 322bc21` touches only part_trials.py, the three design documents, mutation_list.py, mutation_part.py and mutation_records.py. README, CHANGELOG, pyproject.toml and .github are unchanged.
- The three document scripts pass in a throwaway clone at 322bc21 (`$SP/r32/D/docclone`, exit code 0 each; check_docs: 1355 references and 3 quotations).

Line numbers below are those of 322bc21 unless marked "(e8d91e0)". The plan's lines are shifted by +1 from e8d91e0's (the new history entry), and by +2 from (y) on.

## Findings, most serious first

### 1. WRONG FACT, the same error the block's 1.3 (a) named. Architecture 456, trial (v) of the round of e8d91e0

**What it says:** "(v) Each failure ended with exit code 3, the failure line, the state after unless the failure came in it, and the processes ended: between the `command:` line and the loop, in the thread that reads, in the state after, inside the ending of a failure, with the output blocked (in 31 seconds) and with a signal during it".

**Evidence:**
- On 3409401, `failinside` wrote neither the failure line nor the state after. `trials/r4/3409401/records/v4-failinside.txt` ends at the "this run" line, and `trials-new.log` from line 981 shows "exit 3 after 30.840 s".
- The block, line 24, says the same: "[v4-failinside] … no failure line, no state after; the summary of your report says that every case of 1.5 wrote both, your report-e8d91e0.md, line 40, has it right".
- `stateafterfail` ended no process, by design. The r4 report, line 40: "stateafterfail: exit 3, "exit code: 0" then the failure line and nothing ended".

The record was written from the summary of that report, not from its line 40.

**Proposed:** "(v) Each failure ended with exit code 3. Between the `command:` line and the loop, in the thread that reads, with the output blocked (in 31 seconds) and with a signal during a failure, it wrote the failure line and the state after and ended the processes. In the state after a normal end it wrote the failure line, no state after (the failure came in it), and ended nothing, as after the end of the check. Inside the ending of a failure (`failinside`) it ended the processes but wrote neither the failure line nor the state after, which the review of e8d91e0 found and this commit corrects. ea6c291 left …"

### 2. MISSING ATTRIBUTION. The review's reasons of 4.1, 4.4 and 4.8 read as the user's (plan 210 and 225)

The block gives each of these decisions "for the review's reason(s), on which the user decided". The plan puts the reasons inside the user's decision parentheses without saying whose they are. The phrase "review's reason" appears in the plan only at line 91, an older decision.

**Plan 225, 4.1.**
- Quoted: "(the user's decision of 2026-12-16; rejected: clearing it only after a run again whose control reports every test of the suite, which asks for the part again as a whole where the entries of a run again that was cut off run by name, with controls of their own)".
- Proposed: "…; rejected, for the review's reasons, on which the user decided: clearing it only after …".

**Plan 210, 4.4.**
- Quoted: "(the user's decision of 2026-12-16; rejected: looking into such a directory, …, which would change a checked part of the check of a clean tree before the full check, for directories that the clone of the check, made as here, does not have)".
- Proposed: "…; rejected, for the review's reason, on which the user decided: looking into …".

**Plan 225, 4.8.**
- Quoted: "(the user's decision of 2026-12-16, which narrows this list for such a run: it arises only in records changed by hand, it is reported anyway, and the next state before shows what its state after would show; rejected: naming for it what this list names for any run, which in some records would name a state after that nothing could clear)".
- The rejected alternative also drops the block's "unless a rule of the review's were added".
- Proposed: "(the user's decision of 2026-12-16, which narrows this list for such a run, for the review's reasons, on which the user decided: it arises only …; rejected: naming for it …, which in some records would name a state after that nothing could clear unless a rule of the review's were added)".

**Lesser, plan 225, 4.7.** Block 2.8 (d) calls "no line of such a run can count" "the review's reason". The plan has "since no line of it can count and no run with the same arguments can show a control: the user's decision of 2026-12-16". Proposed: "since no line of it can count (the review's reason) and no run with the same arguments can show a control: …".

### 3. WRONG FACT. What the review found at the last line of a state alone or of a refusal (plan 213, architecture 458)

**What they say:**
- Plan 213: "(the implementer's; around the first line and the last line of a state alone or of a refusal since the review of e8d91e0, which found that a signal in those moments ended the script without a line, or after its first line)".
- Architecture 458: "so that a signal in those moments no longer ends the script without a line, or after its first line".

**Evidence:**
- At e8d91e0, `_main` (`git show e8d91e0:tests/mutation_part.py`, lines 516 to 538) sets `ending.early` before the state alone's write and before the refusal's write, and gives the handlers back only afterwards. A signal in between ran `early` and wrote "cut off by signal N" **after** the last line. The block's 1.3 (b) says so ("found from the code, not tried").
- With the new code, a signal there ends the script **without** a line, by design. The docstring at lines 154 to 156 says: "after its last line, a signal ends the script as it ends any Python … without a line in RECORD".
- So "no longer ends the script without a line" is the opposite of what changed at that moment. Only the first-line half is right.

**Proposed:**
- Plan 213: "…which found that a signal right after the first line ended the script with that line alone, and, from the code, that one right after the last line of a state alone or of a refusal wrote "cut off by signal N" after it".
- Architecture 458: "…so that a signal right after the first line of a run no longer ends the script with that line alone, and one right after the last line of a state alone or of a refused start no longer writes "cut off by signal N" after it, but ends the script as it ends any Python".

### 4. WRONG FACT. The architecture record of the review of e8d91e0 overstates the review (architecture 454; also plan history 79)

**(a) What was carried out.**
- Architecture 454 says: "The review found no error in `src/` or in what the tests do, and every item of the round of e8d91e0 carried out."
- The block, section 0, says: "Every item of the last block is carried out, but in part its 2.7, third point (3.4 below), and the "later run" of its 2.1 in the documents (2.7 below)".
- Compare architecture 445, the record of ea6c291, which lists its "but in part" items.

**(b) Where the defects were.**
- Architecture 454 and plan 79 say: "defects of the command of a part outside its planned path".
- The block, section 0, says: "No defect was found on the path that a full check takes, but a signal in the moment between the first line of a run and its handler, or between the last line of a refusal or of a state alone and the giving back of the handlers (1.3 (b))".

**Proposed:**
- Architecture 454: "…, and every item of the round of e8d91e0 carried out, but in part its 2.7 (third point: the docstring of the script of the records) and the "later run" of its 2.1 in the documents. It found defects of the command of a part outside its planned path, but for a signal right after the first line of a run or right after the last line of a state alone or of a refusal, most with a record or a case that shows it; …".
- Plan 79: the same qualification after "outside its planned path".

### 5. WRONG FACT, a bound that this round's own trial exceeded. The docstring of tests/mutation_part.py (lines 177 to 180), plan 213 and plan 257 (u)

**What they say:**
- Docstring and plan 213: "a state in which git hangs takes three limits and their waits, 195 seconds at most".
- Plan 257 (u): "each such `git` is named "not read" after its limit and the wait after it, and the start is refused within 195 seconds".

**Evidence:**
- Three commands of git at 60 + 5 s take 195 s. The state also runs `pip list`, `df` and the scans of `/proc`.
- This round's trial: `trials/r5/322bc21/trials-new.log` line 818, "a start with the escaping git: exit 2 after 196.00 s". In `records/u-escape.txt`, the first line is at 03:54:37Z and the state before at 03:57:52Z.
- The round before: three plain 60 s limits gave a start of 182.7 s (`trials/r4/3409401/trials-new.log`, u.sh "before"), so the rest of the state takes about 1 to 3 s.
- The implementer's report has "refused after 196 s".

**Proposed:**
- Docstring and plan 213: "a state in which git hangs takes three limits and their waits, 195 seconds, and the rest of the state about a second more, since …".
- Plan (u): "and the start is refused after about 196 seconds, three limits and their waits and the rest of the state".

### 6. OMITTED FACT, the same as report-D 8 (f) of the last round. Architecture 456 (b)

**What it says:** "(b) exit codes 124 under `timeout`, 143 with SIGTERM to the script alone and 137 after SIGKILL to the group …"

**Evidence:**
- The round of e8d91e0 did not make plan (b)'s first form either, the cut-off by this environment's time limit. `trials/r4/3409401/trials-new.log` line 1 lists the steps "b2 b3 b4 b5 c d …", and there is no `b1-limit` record in `records/`.
- This commit added exactly this note to the record of ea6c291 (architecture 447), as block 3.5/8 (f) asked.

**Proposed:** "(b) exit code 124 under `timeout -k 1.5 -s TERM` (the cut-off by the time limit of this environment, which the trial names first, was not made in that round either), …".

### 7. WRONG FACTS, smaller. Architecture 456, the record of the trials of the round of e8d91e0, checked against trials/r4

**(a) "Each point of the round was tried with the scripts of ea6c291 and of 3409401".**
- Trial (x), the helper's refusal of `conditions`, ran on 3409401 alone: `792bed2/trials-old.log` has no x.sh, and `old-records/` has no x1.
- The terminal case of (s), `s3-blocked-pty`, ran on 3409401 alone; `old-records/` holds only s2.
- The `select`-alone case was compared with 792bed2, which the record does say.

**(b) "(s) … the line of entry 1 and its failing tests stood before "cut off", with a pipe and with a terminal, where ea6c291 lost them".** ea6c291 was tried with a pipe only.

**(c) "which the trial (s) showed to be needed and which ran again on e8d91e0".** Only (s1) ran again (r4 report, line 19).

**(d) "(x) The helper refused `conditions` with F `/tmp`, `/` and the directories below and above a temporary directory".** Only F `/tmp` went through the command, in a namespace. `/` and the others went "by the function" (r4 report, line 50; `trials-new.log` lines 538 to 546).

**(e) "every refusal whose output was a closed pipe ended with exit code 2, where ea6c291 ended with 120".** ea6c291 already gave 2 for a refused start (`792bed2/trials-old.log` lines 583 to 586).

**(f) The superseded first passes are not mentioned.** The trials first ran on 792bed2 and on 814f760 (`792bed2/trials-new.log`, `814f760/trials-new.log`), and those runs were superseded. Architecture 447 says so for f530849; 456 does not.

**Proposed:**
- For (a): "Each point of the round was tried with the scripts of ea6c291 and of 3409401, but the refusals of `conditions` (x) and the terminal case of (s), which ran on 3409401 alone, and the output with `select` alone, which ran on 792bed2; the failures of ea6c291 were brought about by a tool of the trial's own. First passes of the trials on 792bed2 and on 814f760 were superseded by those on 3409401."
- For (c): "(s1), the first case of trial (s), ran again on e8d91e0".
- For (d): "(x) … `conditions` with F `/tmp` through the command, in a mount namespace with a private `tmpfs` over `/tmp`, and `/` and the directories below and above a temporary directory through the function of the refusal alone".
- For (e): "…, where ea6c291 ended with 120 but for a refused start".

### 8. The plan describes a weaker trial than the one made. Plan 260 (x), `blockmark`

**What it says:** "`blockmark` refuses a RECORD in a temporary directory of the system, below one or above one, `/` among them, before it writes anything (`/x-record.txt` and `/tmp/x/record.txt`, through the function of the refusal alone; since the review of e8d91e0)".

**Evidence:**
- The trial made ran the real command with four RECORDs, `/x-record.txt`, `/tmp/x/record.txt`, `/var/x-record.txt` and `/usr/x-record.txt`, as root in a mount namespace whose `/` and `/tmp` are read-only, with TMPDIR a `tmpfs` over `/mnt` (`trials/r5/bm.sh`; `trials-new.log` lines 1871 to 1879).
- The implementer's "Decisions": "1.3 (e) runs the real `blockmark` in a namespace whose / and /tmp are read-only".
- The block's 1.3 (e) asked for "a case of your own, made so that it cannot write into `/tmp` or `/`".
- A trial "through the function alone" cannot show "before it writes anything".

**Proposed:** "…before it writes anything (`/x-record.txt`, `/tmp/x/record.txt`, `/var/x-record.txt` and `/usr/x-record.txt`, through the command, as root in a mount namespace whose `/` and `/tmp` are read-only and whose TMPDIR is a `tmpfs` of its own, so that a refusal that failed could not write there; since the review of e8d91e0)".

### 9. CARRIED OUT IN PART: block 5 and 1.3 (b). The last-line moment is no trial of the plan's list

**What was asked:** block 5: "The conditions of 1.1, 1.2, 1.3 (b), … become trials of the plan's list".

**What the plan has:**
- (w) has `header`, the first line.
- (w) has `afterlast`, the 1.4 SIGINT after the handlers are given back at the end of a part.
- It has no case of a signal right after the last line of a state alone or of a refused start, before the handlers are given back.

**Evidence:**
- Neither the helper nor the implementer's tools have such a point (`trials/r5/y5.sh`; `tools/inject5.py` points).
- So plan 213, architecture 458 and docstring 157 to 165 describe that window without any trial, as the review's own finding was "from the code, not tried".

**Proposed:** an `inject` point for it, with the expected result "the script is ended by the signal, with no line after the refusal or the state". Or, if the user accepts leaving it untried, say in plan (w) that this moment is not tried.

### 10. ATTRIBUTION NESTING. Plan 226

**What it says:** "(the user's decision of 2026-12-15; a part whose control failed, or is missing because the check ended or the script failed before it, is named above, until it has run again, whatever its control then shows; a run that selects no entry needs none, above)".

**The problem:** the two 2026-12-16 additions, from 4.1 and 4.7, sit inside the parenthesis of the decision of 2026-12-15, the kind of nesting that report-D 6 of the last round found.

**Proposed:** "(the user's decision of 2026-12-15; a part whose control failed, or is missing because the check ended or the script failed before it, is named above, until it has run again, whatever its control then shows, and a run that selects no entry needs none: the user's decisions of 2026-12-16, above)".

### 11. WRONG ATTRIBUTION of who wrote what, and an omission. Architecture 466 ("Corrected in place of what e8d91e0 wrote")

**(l) was not written by e8d91e0.**
- The record lists "the descriptions of trials (f), (l) and (v)" among what e8d91e0 wrote.
- The sentence of (l), "a command of the state that cannot be run (`git` not on the PATH)", is identical at ea6c291 (its line 246). ea6c291 wrote it. It is a procedure, rightly brought up to date in place, but it is not e8d91e0's.

**The plan's `setpriv` sentence is missing.**
- The plan's "without it no part starts", now "without it a part refuses to start", was written by e8d91e0: ea6c291's plan has no `setpriv`.
- It was corrected (plan 210), but the record lists only the architecture's version of it.

**Proposed:** "in the plan document (§6), the attribution of the files that the command of a part looks for and of two additions to the exit code of the script of the records, "the first way", that a part refuses to start without `setpriv`, and the descriptions of trials (f) and (v); brought up to date as a procedure: the description of trial (l), which ea6c291 wrote".

### 12. MISSING TAG. Plan 233 ("At the end of the check")

**What it says:** "no line of a run of the commit of the check or without a state before, but those started with the option and the trials, has a name that the list lacks".

**The problem:** this approved sentence was changed for 4.6 without "(the user's decision of 2026-12-16)". Plan 229 carries the tag for the same addition.

**Proposed:** add "(the user's decision of 2026-12-16)" after "without a state before".

### 13. OMISSION. A case of block 3.3 is missing from plan 210 and trial (f) (plan 242)

**What block 3.3 says:** "nor is a directory whose `__pycache__/` stands beside an empty directory (git 2.47.3)".

**Where it is and is not:**
- The docstring of tests/mutation_part.py (lines 112 to 114) has it.
- Plan 210 and (f) do not, though the trial `d5-pycache-beside-empty` ran and started (`trials/r5/322bc21/trials-new.log` lines 868 and 869). Block 5 says "the directories of 3.3 join trial (f)".
- No document names the git version on which `--directory` showed this behaviour.

**Proposed:**
- Plan 210: "…, while an empty directory that nothing ignores is not named, and a directory whose `__pycache__/` stands beside an empty directory is named by its `__pycache__/` alone, which passes (git 2.47.3) (the user's decision …".
- Plan (f): "…, and an empty directory that nothing ignores and a directory whose `__pycache__/` stands beside an empty directory, beside which a part starts".

### 14. NITs

- **(a) Plan 79 and plan 209.** "that every line "tests/mutation_part.py failed" of a run is reported" leaves out "neither started with `--start-anyway` nor a trial", which plan 202, plan 225 and architecture 454 have.
- **(b) Plan 202.** "A run without a state before, which only a record changed by hand holds" is too general.
  - A run started with `--start-anyway` whose state before holds a "not read" answer reads as one without a state before, and the script writes it. The docstring of the records script says "also where the state before is none".
  - The docstring's own reason is precise: "a run without the option does not start without one". Proposed: "A run without a state before, neither started with the option nor a trial, which only a record changed by hand holds (a run without the option does not start without one), …".
- **(c) Plan 222.** "within the limit of a command of the state" does not have the docstring's "and the wait after it" (records docstring, lines 146 to 148).
- **(d) Plan 258 (v).** "(the comparison with the script of ea6c291, which `inject` cannot patch, by a tool of the trial's own)". This round's comparison with e8d91e0 was also made by a tool of the trial's own (inject5.py), since e8d91e0's helper lacks the new points. Say "with the script of the commit before".
- **(e) Architecture 460.** It lists the new no-record lines without "or has fewer than three words", the implementer's widening that plan 223 states.
- **(f) Plan 210.** "until then both passed such a list". The records script passed only records without a line of an entry (block 4.3).
- **(g) Architecture 456 (w).** "where ea6c291 wrote "cut off" without a command line" means without the first line of the run, as the r4 report says: "without a header". The plan's vocabulary also has the `command:` line, so the wording can be misread.

## Attribution and decisions, checked

**The heading.** Plan 209 names "the user's decisions of 2026-12-12, 2026-12-14, 2026-12-15 and 2026-12-16". It closes with a summary of the 2026-12-16 decisions and "these say "the user's decision of 2026-12-16" below, each with its rejected alternative where one is named".

**Where each decision is, with its date:**

| Decision | Where in the plan | Rejected alternative |
|---|---|---|
| 4.1 | 225; 226 | present; reasons unmarked (finding 2) |
| 4.2 | 202; 225 | present, "as the decision of 2026-12-15 did" |
| 4.3 | 210; 229 | "no alternative was named" |
| 4.4 | 210; 213 | present; reason unmarked (finding 2) |
| 4.5 | 211 | present |
| 4.6 | 202; 225, 227, 229, 233 | present; no tag at 233 (finding 12) |
| 4.7 | 225 | present; "which changes this sentence for such a run" |
| 4.8 | 225 | shortened; reasons unmarked (finding 2); "which narrows this list for such a run" |

**Approved sentences that changed:**
- 4.7 and 4.8 changes carry the decision tag.
- 4.2 replaces "and a run whose script failed after the line of its control (the user's decision of 2026-12-15, What a full check is)" with a dated "until then only a failure after the line of the control was reported". The 2026-12-15 decision and its rejected alternative stay in plan 202.
- "without it no part starts" → "refuses to start" is block 3.5 (a).
- 2.7's "a later run" is a correction under 4.9.
- I found no other approved sentence changed without a decision.

**The implementer's choices** are marked: plan 213, 223 (twice), 227, 211 and 229 (both "since the review of ea6c291" additions, block 3.4). Nothing the review chose is called the user's, except the reasons in finding 2. Nothing the user chose is called the implementer's.

**Architecture 426 and 433** now read exactly as report-D (re8) proposed: 2884f2d's words "has it now" and "the names that they get" come back, with dated notes of 2026-12-15. Line 452 lists what was changed, by who wrote it. I checked the "measure where the records hold no run without words" and the plan's naming of the records against ea6c291 and 2884f2d:
- ea6c291 wrote the first two;
- 2884f2d wrote "part that started first".

**Architecture 447:** the 2.12a exception (`trials/r3/ea6c291/cases-table.txt` lines 29 to 32), "the 110 cases of its own review of f530849, read with the script of f530849 and with the fixed one" (330 files in `review-cases/{old,new}`), and the (b) note are all correct.

**Architecture 456**, other facts, all correct: (a) 373 s and 368 s, 31 tests; (c) 143 after 14.1 s; (u) 183 s, from 182.7; (v) 31 s; "75 readings, none unreadable" (2 with exit 0, 73 with exit 1); the exit-code changes Z01/Z02/Z03/W11/Z07a/I03a/I03b/2.12a/W04; "400 cases" = 310 + 2 + 88.

## Table

| Block item | Where carried out (322bc21) | Verdict |
|---|---|---|
| 1.1 | code `fail`/`wait_if_taken`; part docstring 222-225; plan 211, 258 (v) `bothfail`; arch 458 | done |
| 1.2 | `_end_group` (AFTER_KILL 5), `_answer`; part 170-180; rec 146-148; plan 213, 257 (u); arch 458 | done; 195 s wrong (5) |
| 1.3 (a) | code; usage 10-14; part 209-214; plan 211 | done |
| 1.3 (b) | code; part 157-165; plan 213; helper watchdogs; plan 259 (w) `header`; arch 458 | done; finding 3; trial gap (9) |
| 1.3 (c) | UNWRITABLE; part 47-52, usage; plan 211, 256 (t); arch 458 | done |
| 1.3 (d) | helper code; helper docstring 17-22, 40-42; plan 255 (s) | done |
| 1.3 (e) | helper code; helper docstring 129-139; plan 260 (x); arch 462 | done; (x) wording (8) |
| 1.4 / 4.5 | code; part 214-221; plan 211, 258 (v), 259 (w) | done |
| 2.1 / 4.1 | code; rec 103-110; plan 225, 226 | done; findings 2, 10 |
| 2.2 / 4.2 | code; rec 115-122; plan 202, 223, 225, 263 | done; nit 14a |
| 2.3 / 4.3 | both scripts; usages; plan 210, 229, 262, 263 | done; nit 14f |
| 2.4 / 4.6 | code; rec usage, 95-98; plan 202, 225, 227, 229, 233 | done; findings 12, 14b |
| 2.5 | `Item.order`; rec 72-76; plan 227 (implementer's) | done |
| 2.6 | `_state`; plan 223 | done |
| 2.7 | plan 225; rec 122-125 | done |
| 2.8 (a)-(c) | code; rec 52-57; plan 223 | done; nit 14e |
| 2.8 (d) / 4.7 | plan 225, 226; rec 111-114 | done; 2 (lesser), 10 |
| 2.8 (e) / 4.8 | plan 225; rec 128-131 | done; finding 2 |
| 2.8 (f) | code; rec 57-60; plan 223, 261 (y) | done |
| 3.1 | arch 447 | done |
| 3.2 | arch 426, 433, 452 | done |
| 3.3 / 4.4 | plan 210, 211, 213, 242 (f); part 99-115, `_hidden`; arch 448 | done; findings 2, 13 |
| 3.4 | plan 210, 229; rec 133-142 | done |
| 3.5 (a)-(g) | plan 210, 248, 258, 211; arch 445, 447, 448; plan 242 | done |
| 3.6 | arch 454-466; plan 79, 209; arch 3; items 3 | done; findings 1, 4, 6, 7, 11 |
| 4.1-4.8 | as in the decisions table above | dated; findings 2, 10, 12 |
| 5 (trials in the plan) | plan 242, 255-263 | done; findings 5, 8, 9, 13 |
| README, CHANGELOG, pyproject.toml, .github | `git diff --stat` | unchanged |

## What I did not check

- I ran no tests, parts, trials, or list or records scripts. I ran only the three document scripts, in `$SP/r32/D/docclone`.
- I did not re-run or re-read every record of r5. I used the trial logs and the records I cite (u-escape, bm, dirs d1-d5, comma, w6, w7, v7-v9, z-state-failed). The trials of this round are for the next commit's record.
- I checked code paths only where the documents claim behaviour. In particular, I did not look for further races in `_part` or `_Ending` beyond 1.1 and 1.3 (b).
- I did not check git's `--directory` behaviour myself, beyond the d1-d5 records (git 2.47.3).
- I did not check the CI run 49720336419, the wave tank's cases, the commit message, or the CLAUDE.md wording beyond the figure counts.

My helper scripts and outputs are under `$SP/r32/D/` (`tools/`, `out/`, `docclone/`). `$SP/review` and `$SP/x39/repo` were not modified.
