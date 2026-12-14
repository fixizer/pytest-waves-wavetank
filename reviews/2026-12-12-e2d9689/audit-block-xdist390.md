AUDIT of prompts/e2d9689-followup-xdist390.txt (SP = $SP; repo = SP/x39/repo at e2d9689; my scratch files: SP/x39/audit/)

Overall: almost every line number, quotation, entry number and pytest-xdist fact in the block is right, and its expectations in 1(a), 1(b), 4.1 and 4.2 reproduce. The findings are two instructions that cannot be carried out as written, one that contradicts plan §6, one procedure change filed as a wording fix, and a set of unnamed places and ambiguities.

Check 4 (asked explicitly): true as meant, false as worded. No test asserts, for a parallel run with -x or --maxfail in which a worker has found a configuration error, that the error is not reported. No test uses --maxfail at all (grep of tests/: none). But see F6.

## FINDINGS

F1 [error: cannot be followed as written] 6.1 "§7: ... the CI versions of the run of this commit beside the table of 2026-12-03" with 8 "One commit, pushed; CI 9/9 ... record what each job ran with".
- Evidence: a commit cannot contain the record of its own CI run; the block uses "this commit" for the new commit throughout (2.3, 8).
- Correction: architecture §7 records run 48901301112 of e2d9689 (its five latest jobs already ran 3.9.0); the versions of the new commit's run go into the report and into the documents with the next commit.

F2 [error: cannot be followed with the named tool] 4.2 "expect it killed by the new parallel cases and by the test of the channel ... expect it killed by the cases of test_configuration_error_is_told_once and others, with the new parallel cases passing ... Report the failing tests of both runs."
- Evidence: tests/mutation_check.py:2530-2533 prints only the first four failing tests, in file order. On 3.9.0 the cases 4.1 asks for (2 tests x `-x`/`--maxfail=1`) plus the channel test make 5, so one is hidden. On 3.8.0 the change fails every parallel test of a configuration error, so the four listed come from tests/test_channel.py and neither test_configuration_error_is_told_once nor "the new cases pass" can be read.
- Correction: besides the run by name, apply entry 117's change to a copy of src/ (PYTHONPATH first, as the script does) and run `python -m pytest -rf` on the files concerned in both environments.
- My trial in the repository's harness (SP/x39/audit/rc/tests/test_audit_new.py, 8 cases): with the code, 8 passed on 3.9.0 and on 3.8.0; with entry 117's change, the 4 parallel cases fail on 3.9.0 and 8 pass on 3.8.0. So 4.1/4.2 hold as expected.

F3 [error: contradicts a recorded rule, not among the decisions of 2] 7, third bullet: "Its missing entries can run by name without --part instead".
- Evidence: plan §6 line 187 and tests/mutation_check.py:21-23: "A full check passes only when every part of one split has passed on the same commit." A cut-off part completed by name is not a part that passed.
- Correction: keep only "runs again whole", or put the alternative to the user with 2.2 and reword line 187 and the docstring. Decision 2.2 ("the other verdicts stay") also qualifies that sentence; 7 does not name line 187.

F4 [imprecise: a procedure change filed under "they keep the approved meaning"] 6.2 K3, last sentence: "The check before and after a part becomes: no file of the eight names ... whatever it holds."
- Evidence: plan line 191 checks for "those files", which by line 189 means tox.ini only with `[pytest]` and setup.cfg only with `[tool:pytest]`/`[pytest]`; line 189 records the procedure as the user's decision of 2026-12-11. K3 makes it stricter.
- Correction: move it to section 2/7 as a decision. K3's two factual corrections are right (see "found right").

F5 [ambiguous, and the review's own data exceeds the threshold] 3.6 "The time of one run under the check with 3.9.0, from the control runs of 4.2 ... at most about 6.6 minutes".
- Evidence: (i) 4.2 has one control run with 3.9.0; the other is with 3.8.0. (ii) SP/x39/run1.log: control 03:14:21 to 03:21:18 = 6 min 57 s; the six entries after it 5 min 47 s to 6 min 21 s; mean of the seven 6.19 min. Read literally, the review's control run already demands a recount (12 x 6.95 + 10.6 = 94 min). (iii) The documents' 6.4 is a mean of 4 runs, control included (architecture lines 399-400). (iv) "the 10.6 minutes of entry 176" is "10.6 minutes more" (plan line 188), measured with 3.8.0; 3.6 does not re-measure it.
- Correction: define the measure (total time of the 3.9.0 run divided by its runs, or a run of several entries by name), exclude the 3.8.0 run, and say whether entry 176 is timed again.

F6 [imprecise] 4 "The parallel side has no test"; 1(a) "No test runs these cases in parallel".
- Evidence: tests/test_whole.py:1773-1796 and :1799-1808 (both BOTH) assert, for a parallel run with `-x`, exit code 2 and that no partial selection, a configuration error (architecture line 91), is reported. No worker has an error there (the check is not made on a collection that is not whole), so they pass under entry 117 (run1.log: one failing test).
- Correction: "no test of a parallel run in which a worker has found a configuration error; none with --maxfail".

F7 [imprecise] 1 heading "Two things that 3.9.0 changes in what a user can see".
- Evidence: (a) changes nothing a user sees with the code (same ending on both versions, by the block's own runs and mine); only (b) does.
- Correction: "(a) what keeps README line 64's parenthesis; (b) what a user sees after a stop", so the worker does not record (a) as a visible change.

F8 [imprecise quotation] 6.2 K5, architecture line 41.
- Evidence: the quoted sentence with semicolons is not in the file. Line 41 reads "... ends with a configuration error as well, only a group with the keyword, new in 0.3.0, is affected, and pytest-xdist 3.8.0 deprecates `--looponfail`."
- Correction: give old and new with "becomes", as for lines 146 and 71.

F9 [missing: consequence of the new test] 4 / 7.
- Evidence: plan line 191, the standing procedure, says "588 tests with the code of this commit, and a skip lowers the number". The count changes with 4.1; K3 edits that very bullet and 7's reading rule depends on it.
- Correction: name it in 4.3 or 7. Dated mentions stay: plan 74, architecture 396 and 400, and "39 passed, 4 skipped" of 43 (plan 192, architecture 401).

F10 [missing places, and an open choice against the tests' convention] 4.1.
- Evidence: 4.1 names only the comment and docstring of tests/test_node_ids.py. tests/test_whole.py:11-15 says the same of its sequential-only tests. tests/conftest.py:8-15 gives the convention: both ways through `run`; "The tests that run only in parallel are in test_parallel.py and test_channel.py".
- Correction: say "run both tests both ways (BOTH) with the expectation by mode, as tests/test_failure.py:205-221 and tests/test_whole.py:1800-1808 do", drop "or tests beside them", and name the test_whole.py docstring.
- Side fact: the Ctrl-C half of the test_whole test ends with exit code 4 and the error with -n 2 as well (6 of 6 subprocess runs on each version).

F11 [missing places] 6.2 K6 "`CI` is set" becomes "set to a non-empty value".
- Evidence: the same wording stands at plan line 190, plan line 192, architecture line 169 and architecture line 401 (also plan line 74, "or fail under CI").

F12 [missing places] 6.1 / 6.3, the move.
- Evidence: the command that 1 names as the cause also stands at CLAUDE.md line 19 and in plan line 163 ("At the repository root, install with `pip install -e . pytest-xdist`"); the block changes only line 164. Plan line 164's first sentence ("Runs against other versions (... older versions ...) are no longer required in the test environment") sits against decision 2.4, 3.4 and 8.
- For the user when confirming 2.5: the same `python -m pytest` that can pass with four skips is also named at CLAUDE.md lines 30 and 61; 6.3 covers the release runs only.

F13 [missing place] 6.1, open item 11 line 164: "record it as undecided with its alternatives".
- Evidence: docs/design/pytest-waves-architecture-review.md:90 (§3.4) already says "Revisit when the lowest supported version is raised to the next pytest-xdist release: ... the path that sends configuration errors through the channel (architecture §2) can be removed"; :278 repeats that the path stays; :72 gives (b)'s cause with "[source, run]".
- Correction: the new note cites review §3.4 and says what line 90 does not know: removing the path also ends the kept difference. Section 8's report list should name this undecided item (CLAUDE.md, "When implementing": "list it under the decisions in the stage report").

F14 [missing: the omission K4 corrects, twice more] 6.2 K4.
- Evidence: the same parenthesis of open items line 164 goes on "and for an undeclared wave beside a module that fails to import: exit code 4 ... sequentially", and architecture line 92 says "A sequential run ends with the configuration error even then". Both hold only when the failing collector comes after the test with the error (architecture line 87 has the condition). My runs: failing module first, sequential, `-x` and `--maxfail=1`: exit code 1, no configuration error; the other order: exit code 4.

F15 [imprecise reason] 4.1 "so keep that order".
- Evidence: the block gives only the sequential reason. The order is also what lets the parallel cases fail: with the failing collector first, no worker finds an error, and the run ends with exit code 2 under entry 117's change on 3.9.0 too (my runs, both projects reversed, `-x` and `--maxfail=1`, 3 of 3 each).

F16 [ambiguous] 8.
- The pytest-xdist version is not named for "Python 3.11 with pytest 9.0.0" or "pytest 26a3e48", though the new cases exist because of a version difference.
- "the file of the new test" suggests a third file; 4.1 puts the cases with the two tests.
- It is unclear whether "none skipped" applies to the 3.8.0 run.

F17 [ambiguous] 7: "no edit, checkout or commit until the last part" beside "in architecture §7, for each part, the commit, the minutes ...".
- Correction: say that each part's output and record are kept outside the checkout and that architecture §7 is written after the last part.

F18 [missing] Where decision 2.3 and the rejected alternatives of 2.1-2.3 are recorded.
- Evidence: 7 takes 2.1, 2.2 and 2.4 into plan §6; 6.3 takes 2.4 and 2.5 into CLAUDE.md. CLAUDE.md, "When changing the documents" step 4, keeps rejected alternatives in the plan (precedent: plan line 195).

F19 [ambiguous] 1(a) "15 of 15 runs each for the first two projects, 10 of 10 for the third".
- The second project has two commands, so 15 fits only as "both projects together, per version". Say runs per command. No log of these runs exists in SP/x39.

F20 [ambiguous] Preface of 6 "Dated records stay as written and get dated notes" against K2 (plan line 74, the entry of 2026-12-12), K4 (inside "Tried on 2026-12-12") and 6.1 for open items lines 135, 624 and 625. Say which are edited in place.

F21 [missing, low] 3.5 does not say in which environment.
- Evidence: plan line 194 puts pytest-dependency into the test environment; every inner run then loads it (my runs in SP/x39/venv show "plugins: dependency-0.6.1, waves-0.2.1, xdist-3.9.0"), which CI's latest job, the reference of 3.1, lacks. run1.log's 588 passed predate that install (run2.sh installs it).

F22 [imprecise, low] 4.1 "that no test ran".
- Evidence: tests/test_collection_errors.py:12-14: after pytest-xdist's stop, a worker's reports no longer reach the controller, so that file uses a trace file; `result.outcomes == {}` shows only what reached the controller. Say which is meant.

Nits
- K4: the literal replacement drops "for two files with one node id".
- K6: the guard's docstring has CI without backticks, across lines 89-90; the quoted form is plan line 190's.
- 6.1: "the same at da9a305" (open items line 624) can mean the behavior, which holds; only the lines differ.
- 6.1, line 136: 3.9.0's own LoadGroupScheduling still builds "nodeid@group" internally; node ids are left alone.
- 4.3 offers "Collection errors" though 4.1 puts no case there.
- 4.4: "one more entry would need 29 parts" is true (part 16 would take 93.8 min) but is a cost, not a reason the documents give; the first reason suffices.
- 2.4: "as line 164 says" covers moving and running the tests, not "after the last part".
- 1 does not list the review's scen-390.log ("224 runs, 0 differ from what the rules give").

## FOUND RIGHT (short)

- Line numbers and quotations: plan 74, 163, 164, 172, 186 (last sentence), 188, 189, 191; open items 3, 5, 135, 136, 138, 163, 164, 193, 196, 199, 408, 576, 591, 624, 625; architecture 3, 31, 71, 92, 97, 142, 146, 310, 401; README 64; CLAUDE.md 25, 31, 42, 47; scheduler.py:133 and :136-137; plugin.py:216-218; test_node_ids.py:12-17, 21-25, 93, 96-101, 239 and the comment at 362-364. All exact except F8 and the K6 nit.
- Entries: 325; 117, 118, 140, 141, 142, 188, 162, 176, 318, 324, 325 as named; 114/115 is the only name-in-name pair; every entry applies once and none overlaps scheduler.py:133-138.
- Arithmetic: 28 parts; part 16/28 = entries 175-185, 87.4 min; 353 runs; 2272 min = 37.9 h; 6.6 gives 89.8; 326 entries need 29 parts.
- Tests: both named tests exist and are sequential-only; the order test has 3 markers (4 new cases); 582 + 6 = 588; test_configuration_error_is_told_once has three cases.
- pytest-xdist: `git diff da9a305 v3.9.0 -- src/` is empty; 5467a24 differs only in the --maxprocesses help; master has nothing under src/ after the tag; the sdist (sha256 matches PyPI) and the installed package equal the tag. dsession.py:209-215 and :310, protocol.py:24-29, group_names None unless loadgroup, worker_workerfinished without the shutdown check, #1388 against #1402, and the cited 3.8.0 line numbers are all as stated.
- PyPI and CI: upload 2026-12-11T10:54:02Z; changelog date 2026-12-08; classifiers to 3.15; #1252, #1416. Run 48765332037 = 20eec5a, 10:36:58Z, 3.8.0 in its latest jobs. Run 48901301112 = e2d9689: 5 x 3.9.0, 2 x 3.8.0, 2 x 3.9.1.dev1+g746b79934, 588 passed and 39 node-id cases in all 9; the latest job's versions as in 3.1. main is 903aef4.
- Logs: run1.log (588 passed in 357.82 s; six entries killed; entry 117 by the one channel test); run2.log ("cases not as recorded: none", 87 s, pytest-dependency 0.6.1).
- Reproduced, 3 runs per command and version: 1(a) with the code and with entry 117's change on both versions; 1(b) with and without -x; the `*_` TypeError text on 3.9.0, nothing on 3.8.0; K1's mechanism (two services, --doctest-modules: import file mismatch; with --doctest-ignore-import-errors "2 passed, 1 skipped" under --no-waves, exit code 4 with e2d9689, also -n 2); every file kind K3 names.
- CLAUDE.md: no conflict found with "When implementing" or "When changing the documents" beyond F3, F13 and F18; no changelog entry is needed.

## NOT CHECKED

- The review's runs on Python 3.11/pytest 9.0.0 and on pytest 26a3e48, and the guard with 31 kinds of stray file.
- The counts 15/15 and 10/10, and K1's "1 failed, 2 skipped" with 09e8457 and 0.2.1.
- "Today that is entry 117" (2.4): no other entry was compared across the two versions.
- Timings with the new tests (my 8 trial cases took about 4.5 s), Windows, the whole suite and the mutation check.
- The 2026-12-09 full /tmp (only a file name, SP/logs/mutation-extra-zb-ENOSPC-invalid.log, supports it).

What I touched: scratch files only under SP/x39/audit. In the repo copy I ran read-only git commands; `git status` changed the modification time of the .git directory, the index and all files are unchanged and status is clean. Network: PyPI's JSON for pytest-xdist 3.9.0 and read-only `gh` calls for the two runs and the branch heads.