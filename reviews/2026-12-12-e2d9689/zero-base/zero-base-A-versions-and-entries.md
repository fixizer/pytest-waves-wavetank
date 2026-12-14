# Zero-base review: the full mutation check and pytest-xdist 3.8.0 / 3.9.0

## Short answers

1. **Version of the full check:** run it once with pytest-xdist 3.9.0. The repository's documents already require that, and it is the version that reveals the more likely direction. With 3.8.0, run by name entry 117 and every entry the full check does not kill, before handling it.
2. **Entries in (a) or (b):** none of the 325. Entry 117 is the only version-sensitive one: 136 failing tests with 3.8.0, one with 3.9.0. I ran 22 entries with both versions; the rest is analysis only.
3. **Entry for `*_: object`:** no. Its verdict would report the installed pytest-xdist, not the strength of the tests, and it would force 29 parts.
4. **Documents:** nine statements are now wrong, incomplete or ambiguous; no document mentions 3.9.0 at all. A proposed rule is below.

All recommendations are for the user to decide.

## What I ran

`A` = `$SP/x39/zb/A`

- **Setup:** copy of e2d9689 in `A/repo`. `A/work/run_entry.py` applies one entry's change to a copy of `src/`, checks that Python imports from it, and runs the script's pytest command (with `--tb=short`) on selected files with both Pythons. Logs are in `A/logs/`; `A/work/compare.py` compares failing tests.
- **Environments:** both have Python 3.15.2, pytest 9.2.0, pluggy 1.7.0, execnet 2.1.2; only pytest-xdist differs (3.8.0, 3.9.0).
- **Control:** unchanged code, file by file, 588 passed with each version; the summed file times were 378 s and 380 s.
- **xdist source:** `git diff da9a305 v3.9.0 -- src/` is empty, and so is `git diff v3.9.0 master -- src/` (master 746b799).

## Question 1: which version for the full check

**What the documents require**

- `CLAUDE.md:19` sets up the test environment with `pip install -e . pytest-xdist`, unpinned, so 3.9.0 today.
- Plan §6:163 says the test environment has "the latest pytest and pytest-xdist … These are the versions of CI's latest job (below), so local runs and the mutation check use them."
- Plan §6:164 says "When a new pytest or pytest-xdist is released, move the test environment to it and run the tests (open item 9). Record the versions that were run in architecture §7."
- Open item 13 (line 198) gives the same reason, and line 209 rejects keeping the environment on an older version.
- Open item 9 (line 135) says "When the next version is released, check the scheduler interface first."
- Nothing requires a mutation run with the lowest version. The only precedent is plan:186's last sentence: version-dependent changes "were also run against the development version", by name.

**What the check is for**

`CLAUDE.md:25` says it determines "whether the tests detect changes in the implementation". CI runs the tests on every push in seven blocking jobs: two lowest (3.8.0) and five latest (3.9.0). A change to `src/` is caught if either end fails. So an entry needs a kill with at least one end, and a survivor on one end must be tried on the other before it is handled.

**The two directions**

| Direction | Full check with 3.9.0 only | Full check with 3.8.0 only |
|---|---|---|
| (a) detected only with 3.8.0 | Revealed: shows SURVIVED | Hidden: shows killed |
| (b) detected only with 3.9.0 | Hidden: shows killed | Revealed: shows SURVIVED |

A hidden entry is not a hole for that change itself, because CI runs both ends. It is a sign that the tests are weaker for that rule on the hidden version.

Direction (a) is what a new pytest-xdist release produces when it takes over something the plugin did; entry 117 is one test away from it. Direction (b) is empty by analysis and by the sample.

**Options**

- **O1 (recommended):** one full check with 3.9.0, plus by-name runs with 3.8.0 for entry 117 and for every entry that is not killed. Each by-name run costs about (n+1) × 6.4 minutes.
- **O2:** full check with 3.8.0 plus by-name runs with 3.9.0. This contradicts plan:163-164 and open item 13. It also hides direction (a), and its environment (Python 3.15.2, pytest 9.2.0, xdist 3.8.0) is no CI job since the release.
- **O3:** two full checks, about 76 hours. It is the only option that needs no analysis; nothing I found justifies it.

**Conditions for O1**

- Record the move of the test environment in architecture §7 first; nothing records 3.9.0 yet.
- Run every part of the split with the same versions, and note them with each part, because the script does not print them.
- Run a survivor again alone with both versions; single runs can differ by chance (see the side findings).

## Question 2: entries in (a) or (b)

**Analysis.** I read all 325 entries (`A/work/entries.txt`) against the xdist diff. The differences that the plugin or its tests can reach are:

- **A worker that ends with a usage error.** 3.9.0's controller raises it itself (`dsession.py:209-215`, `remote.py:149-153`). Every `pytest.UsageError` a worker raises comes from `classify()`, inside the try at `plugin.py:209-220`, and only entry 117 changes that handler. Entry 113's error is raised in the controller or a sequential run.
- **The worker's session-finish wrapper.** No entry adds a worker session-finish hook; 126 and 127 add one in the controller.
- **The third argument of `add_node_collection`** (`dsession.py:310`; 3.8.0 passes two at `:293`). No entry touches the signature.
- **`--no-header`, loadgroup, loadscope, `--ramp`.** No test uses them.

**Runs.** "Same" means the same failing tests in the files named; only entry 117 was run over all 15 files.

| # | Entry | Files run | Failing with 3.8.0 | Failing with 3.9.0 |
|---|---|---|---|---|
| 117 | worker ends with the configuration error itself | all 15 files | 136 (test_whole 76, test_configuration 34, test_node_ids 13, test_parallel 5, test_channel 4, test_collection_errors 2, test_files 2) | 1: `test_channel.py::test_configuration_error_of_a_worker_is_in_the_channel_when_its_collection_is_finished` |
| 118 | worker keeps the configuration error to itself | channel, configuration, parallel | 43 | 43, same |
| 188 | configuration error of a worker read as nothing | channel, configuration, parallel | 45 | 45, same |
| 121 | controller does not look at what the workers found | channel, parallel | 47 | 47, same |
| 119 | worker does not put its classification into the channel | channel | 5 | 5, same |
| 120 | worker of a run that is left alone writes into the channel | channel | 1 | 1, same |
| 122 | controller reads what the first worker found, for every worker | channel; parallel `-k told_once` | `…one_worker_alone_finds_it[gw1]`; the watcher test in 2 of 9 runs | the same test; the watcher test in 1 of 9 runs |
| 123 | file of a worker named by the id of the worker | channel | 1 | 1, same |
| 190 | all workers write the same file | channel | 2 | 2, same |
| 125 | channel left behind after the run | channel | 4 | 4, same |
| 126 | channel removed before pytest-xdist has ended the workers | channel | 2 | 2, same |
| 127 | channel removed at session end, which a failed start never reaches | channel | 1 | 1, same |
| 113 | collection errors end the run as a usage error | collection_errors; parallel `-k collect` | 17 | 17, same |
| 102 | collection errors: the workers stop themselves as well | parallel cases of collection_errors plus one test of parallel, 10 repetitions | `test_collection_errors_are_counted_as_pytest_xdist_counts_them[with it]` 10 of 10; four other tests 4 to 5 of 10 each | the same test 10 of 10; the four others 4 to 6 of 10 each |
| 140 | no error for a worker that went down without a crash item | parallel | 9 | 9, same |
| 141 | error reported for a worker that exits normally | parallel | 22 | 22, same |
| 142 | error reported for a worker that has a crash item | parallel | 8 | 8, same |
| 143 | worker down in a run that pytest-waves does not distribute | parallel | 1 | 1, same |
| 145 | test lists of the workers not compared | parallel | 3 | 3, same |
| 147 | tests handed out before every worker has sent its test list | parallel, collection_errors, 2 runs | 22 and 21 | 25 and 20; 17 tests fail in all four runs |
| 149 | has_pending true before the tests are handed out | parallel, collection_errors | 2 | 2, same |
| 42 | name of a wave in the attribute not as a plain str | reports | 4 | 4, same |
| not listed | `add_node_collection` without `*_` | channel + parallel; order + failure | 0 (68 and 34 passed) | 44 of 68; 16 of 34 |
| not listed | third parameter required | channel + parallel | 44 of 68 | 0 (68 passed) |

**Predictions against results.** I predicted "same" for everything but 117, and a race for 102. Entries 102, 147 and 122 each showed a difference between the versions in a single run; repetition showed the same variation within each version.

**The limit hits.** Two of entry 117's five test_parallel failures with 3.8.0 are runs that wait for the 20-second limit (the two `one_worker_alone` cases). Rerun alone they hang again with 3.8.0 and pass with 3.9.0. Entry 147's Hung tests fail alone without Hung, on both versions.

## Question 3: an entry for `*_: object`

**Evidence**

- Without `*_`: with 3.9.0, `TypeError: WaveScheduling.add_node_collection() takes 3 positional arguments but 4 were given` in 44 of 68 tests of test_channel and test_parallel, and 16 of 34 of test_order and test_failure. With 3.8.0 everything passes.
- The mirror change (third parameter required) fails 44 of 68 with 3.8.0 and passes with 3.9.0.
- The behavior is documented in architecture:142 and open item 9:135.

**Options**

- **No entry (recommended).**
  - With 3.9.0 the kill is the kind `mutation_check.py:54` warns about: the plugin broken as a whole.
  - With 3.8.0 it survives by construction, and none of `CLAUDE.md:25`'s three ways applies.
  - CI's lowest and latest jobs make both calls for real on every push.
  - With 326 entries the part of entry 176 gets 12 entries, about 94 minutes, so 29 parts and 355 runs are needed (counted with `_bounds`). Plan:188 and architecture:400 would need recounting.
- **Add the entry.** It is killed only while the check runs with 3.9.0 or later.
- **Add the entry plus a test that stands in for the other version's call.** Both versions would kill it, but it only repeats what CI already does.

If the user agrees, the list's rules should say why there is no entry (see the rule below).

## Question 4: statements in the documents

**Wrong, incomplete or ambiguous now**

- **Plan:186, last sentence.** It is a record, not a rule. Its "development version" is now the release 3.9.0. It names neither the entries, nor the expected result on each version, nor where the result is kept.
- **Plan:163-164.** The rule is right but nothing triggers it, because CI's latest job moves silently. Architecture:395 records the round of 2026-12-12 with 3.8.0, while CI's latest jobs for the same push ran 3.9.0 (CI run 48901301112: 588 passed in every job). The rule also says nothing about a split under way or entries already run with the old version.
- **Plan:187 and the script's docstring.** "On the same commit" should also say "with the same versions".
- **`CLAUDE.md:31`.** "The release and … the development version" is ambiguous with two supported releases.
- **`CLAUDE.md:25`.** The three ways to handle a survivor assume one environment.
- **Open item 13:193 and :196.** "3.8.0 … is the latest release" and "support for 3.14 and 3.15 is in unreleased versions" are no longer true.
- **Open item 9:135-138, open item 11:163, architecture:142, `scheduler.py:136`.** Each says "the development version" for what is now 3.9.0. The check that 9:135 asks for is due and unrecorded.
- **Architecture:146.** It cites `xdist/dsession.py:298-306` and `remote.py:257-262` without a version. Those are 3.8.0's lines; in 3.9.0 they are `:315-327` and `:266-278`.

**Proposed rule for plan §6**

> The mutation check runs in the test environment, with the versions of CI's latest job on the day its first part starts. Every part of one split runs with these versions, and the record of each part names them. A full check passes only when every part of one split has passed on the same commit and with the same versions.
>
> CI also runs the tests with the lowest supported versions, so a change counts as detected when the tests fail with either end. An entry that is not killed in the test environment is run again, alone, with the lowest supported pytest-xdist before it is handled. Killed there, it stays, and architecture §7 records the versions and the failing tests of each. Survived there as well, it is handled in one of the three ways.
>
> When a pytest-xdist is released: move the test environment, read the difference of its `src/` from the release before, list the entries whose change passes through what differs, run them by name with both ends, and record the failing tests of each. For 3.8.0 to 3.9.0 that is entry 117. An entry killed with one end only is looked at again when the lowest supported version is raised.
>
> Code that only takes up a difference between supported versions, and that no test can break in one environment, has no entry: CI's lowest and latest jobs cover it.

For `CLAUDE.md:31`: "… against the source of the lowest supported release, of the latest release and of the development version (master) of pytest-xdist, each named by tag or commit."

## Side findings

- **Entry 117 stands on one test with 3.9.0.** Its change is visible to users there only in a parallel run that `-x` stops at a collection error and that also has a configuration error. A scratch run (`A/scratch/s1`) gave exit code 4 with the configuration error, where the unchanged code gives exit code 2 with both versions. That is the documented known difference, and no parallel test asserts it.
- **A worker whose session-finish hook raises behaves differently on the two supported versions.** With the unchanged code (`A/scratch/s2`): 3.8.0 gives "2 passed", exit 0; 3.9.0 reports both workers crashed, with pytest-waves' "went down with no test running on it" errors, exit 1. Open item 9:138 states this from source for "the development version"; no test covers it.
- **Some kills are racy on both versions.** Four tests detect entry 102 in about half the runs each, the watcher test detects entry 122 in 1 or 2 of 9 runs, and nine of entry 147's failing tests vary. Entries 102 and 122 each also had a test that failed in every run I made.

## What I could not check

- The other 303 entries with both versions; they rest on analysis only. That includes 154, 157, 158 and 175-187 (shutdown and crash paths), 17-23, 37-41, 103-107, 176 (the slow one) and the classification entries 199-325.
- The whole suite for any verified entry except 117.
- `mutation_check.py` itself, so there are no verdict lines from the script.
- CI's lowest environment (Python 3.11, pytest 9.0.0) and Windows.
- The time of a full run with 3.9.0 beyond the control, and entry 176's time.
- The release date: 3.9.0's changelog and tag say 2026-12-08, the task says 2026-12-11, and I had no network.
- Unmerged pytest-xdist branches.

Some commands ran longer than four minutes under the shared load, up to 5 min 26 s for `test_whole.py`. Nothing was committed, the shared repository was not touched, and no pytest configuration file was created in `/tmp` or `/`.
