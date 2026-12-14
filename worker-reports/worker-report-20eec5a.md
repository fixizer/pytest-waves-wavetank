Worker's report of the round 09e8457, c5803b1, 20eec5a (relayed by the user, 2026-12-11), final part:

The round is done: three commits on stage-8-whole-group-selection on top of 1ddb044, each pushed as fixizer without a trailer. main is untouched at 903aef4 and the full mutation check is not started.
- 09e8457 "Take in the review of the third follow-up of stage 8", CI 48735034605 9/9
- c5803b1 "Record open item 25: files with one node id", CI 48737981783 9/9
- 20eec5a "Implement open item 25", CI 48765332037 9/9 (582 passed in each job, Windows included)
At 20eec5a: the three document scripts pass and python -m pytest gives 582 passed; tests/test_node_ids.py and tests/test_whole.py pass on Python 3.11.15 with pytest 9.0.0 and on pytest 26a3e48; the 224 scenario runs give 0 differences.

Places changed
09e8457 (no behavior change): tests/test_whole.py (the test of the failed collector (1.1), the docstring with each limit's source and the third limit, "ends a collection more than once" in the comments); tests/mutation_check.py (the entry m8, right after its neighbour); scheduler.py, plugin.py (five docstrings and comments get the condition of open item 26); architecture (introduction, §2: decision 25's exception, the warning sentence with -f's later loops, the third limit, what --looponfail collects, the plugin's catch, the Scheduler paragraph; §3 step 3, §4, §6, the record in §7); open items (introduction, items 10, 18, 21 (decisions 24 and 25, the changed ending, the limits, the record of the review) and 26 (a dated bullet with the endings as run)); plan: one history entry; dated records stay as written.
c5803b1 (documents only): concept §7.1 one paragraph, the basis; README: the list of configuration errors, the exception to "only the selected tests count", and one bullet with the rule and the remedy; architecture: introduction, §1, §2, a row in §4, the tests in §6, the record in §7, the cross-check in §8; open items: new item 25, with notes in item 21 (decisions 22 and 23) and item 26; plan: one history entry.
20eec5a: tests/test_node_ids.py new, 33 cases; src/ 34 lines net, docstrings included (classify.py has the check, the error text and one helper for the path of an error; plugin.py has _Collection.files() and the call); CHANGELOG.md the "Fixed:" entry; tests/mutation_check.py 9 new entries, 6 brought up to date; architecture §2, §4 and §7; open items 9, 25 and 26; plan history and §6; CLAUDE.md (the time of a full run).

Tests and what they failed against
- Commit 1: before the change, both cases of test_collector_that_failed_to_collect_for_the_check_stays_failed passed against m8. With COLLECTSTART and the count of TestBad, both fail against m8 and pass against the code.
- Commit 3: against the code of commit 1 (09e8457), 26 of the 33 cases failed; the 7 that expect no error passed. All 33 pass with the code. The cases run in both modes, except three that are sequential only: the two with a conftest that collects more than once (open item 26), and the one with -x. Beyond the block's list, cases for: a file that fails to collect, one that importorskip skips, one that --lf skips, one of an earlier collection, --collect-only and --waves-plan, -x, a plugin that collects one file twice, and --no-waves.

Entries and what killed them
Commit 1: m8 and the entry beside it ran by name (18 minutes with the control run); each killed by both cases of the test.
Commit 3: 15 entries ran by name in two parts (51 and 57 minutes); all killed: the check taken out (26); node ids of the selected tests compared, not those of the files (14); only the files with a selected test counted (10); the check made after the markers are classified (2, the test of the order); the path not compared (45: 3 new, 42 older); only module collectors compared (2, the two files of another plugin); the check made in a run that is left alone (2); the check made only on a whole collection (extra) (1, the -x case); a file whose report has no children not counted (extra) (7); note reset after the classification (updated) (1); path relative to the root directory (updated, renamed) (12); path from the key of the group (updated) (2); path relative to the current directory (updated, renamed) (2); node id of a class from the root directory (updated) (2); how to run the module for a group by class (updated) (12).

Count, time and parts: 323 entries; one run about 6.35 minutes under the check (17 runs measured); entry 176 "run taken for one that ends as soon as one worker is shutting down" about 10.6 minutes more when run by name; the full check in 28 parts of 11 or 12 entries: part 16/28 holds entry 176 and takes about 87 minutes, the others at most about 83, and part 15/28 about 84 (it holds entry 162, which the review measured about 2 minutes longer; not measured again); the 28 parts take 351 runs, about 2240 minutes; one run of the script about 2070 minutes, which CLAUDE.md, plan §6 and architecture §7 now say.

Behaviors the documents did not give (implemented the simplest way; the first three recorded as undecided in open item 25; each run against the final code in both modes; the worker would keep all three):
1. The root directory in the error is relative to the directory of the run, like the files, so "(.)" in a run from the root directory. Alternative: its absolute path, as pytest's header prints it.
2. More than two files with one node id: the error names the first that reported and the first with another path. Alternatives: every file, or one error for each node id.
3. The errors of the settings come before this error. Alternative: this error first.
4. The wording of the error, which the decisions give only by content:
ERROR: ../o1/test_x.py and ../o2/test_y.py have the same node id, '': pytest makes a node id relative to the root directory (.), and for a file outside it relative to an argument of the run, and pytest-waves tells tests and groups apart by their node ids. Choose a root directory above both files: a configuration file in a directory above both, or --rootdir together with -c and the configuration file
The concept paragraph and the README sentences of commit 2 are also the worker's wording of the decisions.
Two consequences of "different paths" that the decisions do not name: two collectors of one file are no error (a module and its DoctestModule, or a module and another plugin's collector for the same file; the 42 older tests show it; now in architecture §2 and open item 25); one file given a second time through a symbolic link has two paths, so it ends with the error, while pytest itself runs it as two files, "2 passed" (found after the push, not in the documents; can go into the follow-up).

What running showed to differ from the block
- 3.3: 28 parts, not 27 (with 27 parts, the part of entry 176 would have 12 entries and take about 93 minutes).
- 2.2, -x: sequentially both orders end as the block says; with -n 2 the run ends as pytest-xdist ends it, exit code 2, in both orders, with and without the check; so that test is sequential only.
- 2.1, the default import mode without packages: with the check, the monorepo ends with this error, exit code 4, and pytest's "import file mismatch" is still printed (a file that fails to collect counts).
- 1.2: the project of the internal error gave "4 passed" in 47 of 50 runs and the internal error in 3 at 1ddb044 (the block: 17 and 3 of 20); with item 26's first option "2 passed" in 50 of 50.
- 3.2: the first version of the entry that moves the check raised it in a finally, where it replaced the error of the markers, so the test of the order passed against it; with the check made after the classification returns, the test kills it.
- Wording: where the block says "merge", the documents and the changelog say "taken for one".
- A slip in commit 1, corrected in commit 3: open item 26 said "the third ending below", but that ending is recorded above it.
Next: the review of the three commits and the decisions on points 1 to 4; the full check in 28 parts follows on the user's go.
