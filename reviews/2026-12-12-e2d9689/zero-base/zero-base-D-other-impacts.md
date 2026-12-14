# pytest-xdist 3.9.0 against pytest-waves at e2d9689: side-by-side review

## Short answer

- **Nothing in pytest-waves breaks with 3.9.0.** Its rules and its own messages held in every scenario I ran on both versions. No code change is needed for 0.3.0 because of 3.9.0.
- **3.9.0 changes what a pytest-waves user sees in three places:**
  1. An exception at a worker's session end now counts as a worker crash. With waves declared, the run fails and can be cut short.
  2. Usage errors raised in workers now end the run with their message and exit code 4.
  3. `--dist loadgroup` no longer appends `@<group>` to node ids (visible only with pytest before 9.2).
- **One finding is not caused by 3.9.0:** a worker that ends its session by itself before it starts the tests it was sent makes a waves run hang. 3.9.0 removes the most likely trigger; the reasoning in open item 10 missed the condition.
- **Documents:** no README sentence is wrong with 3.9.0. One architecture sentence is incomplete, one open-item argument is contradicted by runs, and about ten records still say "development version", "unreleased" or "latest release".
- **CI:** I recommend one more job (pytest-xdist 3.8.0 pinned, everything else latest).

## 1. What changed in pytest-xdist that touches pytest-waves

From the 3.9.0 changelog and `git diff v3.8.0 v3.9.0 -- src/`:

- `remote.py`: the worker's `pytest_sessionfinish` wrapper changed from `hookwrapper=True` to `wrapper=True`. When an inner implementation raises, the worker no longer sends `workerfinished`, so the controller handles it as a worker that went down with an error.
- `remote.py` and `dsession.py`: a worker's `UsageError` is carried to the controller, which shuts the workers down and raises it (exit code 4).
- `dsession.py`: `add_node_collection(node, ids, group_names)` gets a third positional argument. `WaveScheduling` already accepts it (`*_`).
- `remote.py`: `--dist loadgroup` no longer writes `item._nodeid`; group names travel separately.
- New `--ramp`, `--no-header` honoured, explicit `execmodel` in `--tx`, `PYTHON_CPU_COUNT` for `-n auto`. Python 3.9 dropped, `pluggy>=1.2` required.
- The `src/` tree of commit da9a305, which the design documents cite as "the development version", is identical to v3.9.0. So is master in the clone (746b799).

## 2. What I ran

Main runs: Python 3.15.2, pytest 9.2.0, the two given environments. "Rules hold" means my conftest's check of the event log passed (no test of a later wave starts before the earlier waves finish; each group runs consecutively on one worker), and a digest of every report's `waves` attribute matched.

### Differences (runs are per version)

| Scenario | Options | Runs | 3.8.0 | 3.9.0 |
| --- | --- | --- | --- | --- |
| `-x` stops the run while a worker that already ran a test waits with a test of the next wave; its left-over session fixture raises in teardown | `-n 2 -x` | 5 | exit 2, `1 failed, 1 passed, 1 error`; the waiting worker's teardown error is lost | exit 2, `1 failed, 1 passed, 2 errors`; adds `ERROR gw1 - worker gw1 went down with no test running on it: Traceback … RuntimeError: session fixture teardown failed` and `worker gw1 crashed and worker restarting disabled` |
| Same, module fixture shared by the last test run and the waiting test | `-n 2 -x` | 4 | exit 2, `1 failed, 1 passed` | exit 2, `1 failed, 1 passed, 1 error` (the worker error) |
| conftest `pytest_sessionfinish` raises in every worker; all tests pass | `-n 2` | 3 | exit 0, `6 passed` | exit 1, `6 passed, 2 errors` |
| Same, one worker has no group left early | `-n 3` | 3 | exit 0, `6 passed` | exit 1, `4 passed, 3 errors`; the second wave did not run |
| Same with `--no-waves` | `-n 2` | 2 | exit 0, `6 passed` | exit 0, `6 passed`, after 8 lines `replacing crashed worker` and `maximum crashed workers reached: 8` |
| Usage error raised by a conftest hook in every worker (modifyitems, collection_finish, runtestloop) | `-n 2` | 3 per hook | exit 3, `RuntimeError: Unexpectedly no active workers available`; message lost | exit 4, `ERROR: <message>` |
| Same with `--no-waves` | `-n 2` | 3 per hook | exit 3, `AssertionError: ('test_a.py::test_a1', <WorkerController gw1>)` | exit 4 |
| `-k "a1 and ("`; `--strict-markers -m unknown_marker` | `-n 2` | 2 each | exit 3, internal error | exit 4, pytest's message |
| Path that does not exist | `-n 2` | 2 (and 2 on pytest 9.0.0) | exit 5, `2 workers [0 items]`, no message | exit 4, `ERROR: file or directory not found` |
| Usage error in one of two workers before it starts a test, modifyitems or collection_finish | `-n 2` | 3 per hook | 2 of 3 did not end within 30 s (tests take 3 s); 1 of 3 exit 0, `6 passed` | exit 4, 3 of 3 |
| Same in runtestloop | `-n 2` | 3 | exit 0, `6 passed`, error unnoticed | exit 4 |
| Same three with `--no-waves` | `-n 2` | 3 per hook | internal error or pass, never a hang | exit 4 |
| Usage error raised by a worker inside a test's protocol | `-n 2` | 3 | exit 3, AssertionError (also `--no-waves`) | exit 4 with the message |
| `xdist_group` markers, waves declared, **pytest 9.0.0 on Python 3.11** | `-n 2 --dist loadgroup` | 3 | node ids carry `@<group>`: in results, in the stop reason (`… test_c1@g1 failed`) and in `report.waves["skip"]["cause"]["test"]`; a sequential run has none | no suffix |
| Same, partial selection with `-k test_w1` | | 2 | error names `test_c.py::test_w2@g9` | names `test_c.py::test_w2` |
| Same markers, pytest 9.2.0, `--no-waves` | `-n 2 --dist loadgroup` | 3 | pytest-xdist's own grouping broken: one group on both workers, 3 of 3 | grouped, 3 of 3 |
| `--ramp 2` | `-n 4` | 3 (2 with `--no-waves`) | exit 4, unrecognized argument | works, rules hold, same digest |
| `--no-header` | `-n 3` | 2 | prints the worker lines | omits `created: 3/3 workers` and `3 workers [23 items]` |
| `--tx "2*popen//execmodel=thread"` | | 2 | exit 3, pytest-xdist's `ValueError: duplicate key: 'execmodel'` | 23 passed, rules hold |
| `-n auto` with `PYTHON_CPU_COUNT=3` | | 2 | 8 workers | 3 workers |

One measurement on 3.9.0 only: with `--ramp 9 -n 3 -x`, a waiting worker that had not yet run a test sleeps its ramp delay after the shutdown command releases it. The stopped run took 6.1 s against 3.75 s without `--ramp`.

### No difference

- Three waves with named, class and function groups (23 tests): sequential (1 run), `-n 1`, `2`, `4`, `8` (3 each). Exit 0, rules hold, same digest sequentially and in parallel.
- `--dist load`, `loadscope`, `loadfile`, `loadgroup`, `worksteal`, `each`, `no` with `-n 3` (3 each): no effect on either version.
- `--waves-plan -n 4 --dist loadgroup` and `--waves-plan -n 4 --no-waves` (2 each).
- Blocking, continue on failure and group stop: sequential (1), `-n 3` (3), `-x` (5), `--maxfail=2` (5), `--no-waves` (3).
- Eleven collection and configuration cases (3 each): collection error with and without `--continue-on-collection-errors`, `--no-waves` (runs the collected tests, exit 1), configuration error beside a collection error, differing test lists, `-x` with both kinds of error (exit 2, no configuration error), partial selection under `--maxfail=1`, `--collect-only` and `--waves-plan` with the option, `importorskip`, partial selection in parallel.
- Worker crashes with `os._exit` (3 each): in the test, in setup, in teardown, after the last report, between two tests, while waiting, in the session-finish hook, during collection. Also with pytest-rerunfailures 16.7 `--reruns 2`, a pytest-timeout 2.4.0 `thread` timeout, and `--no-waves`.
- Session fixture teardown error in a normal run (3) and in the worker that `-x` itself stops (4): reported as test teardown errors.
- pytest-dependency 0.6.1 across groups (dependent test skipped, run passes; 3) and pytest-reportlog (40 of 40 test reports carry `waves`; 1).
- `--tx` with `execmodel=main_thread_only` and with chosen ids, one containing `/` (2 each).
- `xdist_group` markers with waves on pytest 9.2.0 (3).
- `pytest.exit(returncode=0)` in one worker's `pytest_collection_finish`: hang on both versions (3 of 3, 20 s limit); with `--no-waves` an internal error on both (2).
- `--looponfail`, alone and with `-n 2`: one run each under a 15 s timeout. Nothing different in the loops that completed; not compared exactly.

## 3. The three differences in detail

**Exception at a worker's session end.** With 3.8.0 the worker still reported that it had finished, and the exception was lost. With 3.9.0 the worker goes down with the error, and pytest-waves applies its crash rule: an error for the worker, and no later wave. Two ways to get there:
- A conftest or plugin `pytest_sessionfinish` that raises in workers. A passing run now fails, and it is cut short when a worker is done before the others.
- Fixtures left over when the shutdown command releases a waiting test without a verdict. This path exists only with waves declared, because pytest-waves leaves the waiting test out; the run has already failed or stopped, so the exit code does not change.

A worker that `-x` stops on its own does not take this path: pytest tears everything down in that test's teardown. pytest-waves's message is accurate, and the traceback in it names the cause.

**Usage errors.** pytest-waves's own configuration errors are unaffected: exit 4, reported once, on both versions. The change is for pytest's and other plugins' usage errors.

**`--dist loadgroup`.** On pytest 9.2.0 neither version changes node ids. On pytest 9.0.0, 3.8.0 does and 3.9.0 does not.

## 4. Statements that are wrong or incomplete

All paths below are under `docs/design/` unless they start with `README.md` or `src/`.

1. **`pytest-waves-architecture.md:97`**, "teardown errors of the fixtures left over are not handled separately". Incomplete on both versions: 3.8.0 drops them, 3.9.0 reports them as an error for the worker (9 of 9 runs each way).
2. **`pytest-waves-architecture-open-items.md:53`**, "teardown errors when a worker finishes count like any other teardown error". Not for the left-over fixtures of a waiting worker in a stopped run; same evidence.
3. **`pytest-waves-architecture-open-items.md:150`**, "So a test can be left to send after a worker's shutdown command only in a run that is being stopped or has crashed", and **`:151`**, "With the current code nothing is left where pytest-xdist makes the check". Contradicted: a worker that ends its session by itself leaves the tests it was sent unrun, and the run hangs, where pytest-xdist's own schedulers end with an internal error. Evidence: one worker's usage error on 3.8.0 (4 of 6 runs hang) and `pytest.exit(returncode=0)` on both (3 of 3).
4. **`pytest-waves-architecture-open-items.md:163`**, "once all workers have finished, the run ends with an internal error (exit code 3)". True when every worker raises. When one does, 3.8.0 hangs or passes unnoticed.
5. **Stale now that 3.9.0 is released:**
   - `pytest-waves-architecture.md:3` ("checked only against the source of pytest-xdist 3.8.0 and of its development version") and `:142` ("The pytest-xdist development version passes a third argument").
   - `pytest-waves-architecture-open-items.md:135` ("unreleased … When the next version is released, check the scheduler interface first"). I checked: the third argument is the only change in the calls the scheduler receives.
   - `pytest-waves-architecture-open-items.md:136` ("The development version sends the group names separately … from source"); now run.
   - `pytest-waves-architecture-open-items.md:138` ("an exception in a worker's session-finish hook arrives as a worker crash"); now run.
   - `pytest-waves-architecture-open-items.md:193` ("3.8.0 … is the latest release") and `:196` ("their support for 3.14 and 3.15 is in unreleased versions").
   - `pytest-waves-architecture-plan.md:163` ("pytest-xdist 3.8.0 … These are the versions of CI's latest job").
   - `src/pytest_waves/scheduler.py:136`, docstring "The development version of pytest-xdist passes another argument".
   - No document mentions 3.9.0; da9a305 appears 32 times and "development version" 72 times.
6. **`README.md:73`** ("`--dist` and the `xdist_group` marker have no effect"), **`README.md:88`** ("The values are the same with and without pytest-xdist") and `pytest-waves-concept.md:223`. They hold with 3.9.0 on pytest 9.0.0 and 9.2.0. With 3.8.0 and pytest before 9.2 the exception recorded in open item 9 remains: a stop's cause names `test_c1@g1` in parallel and `test_c1` sequentially.
7. **`README.md:76`**, "A worker crash ends the run … an error is reported for the worker if no test was running". Holds on both for real crashes. With 3.9.0 it also covers a worker whose session-finish hook or left-over teardown raises; the README does not say so.
8. `pytest-waves-architecture.md:146` cites `xdist/dsession.py:298`-`:306` and `xdist/remote.py:257`-`:262` without a version. Those are 3.8.0 positions; in 3.9.0 they are `:315`-`:327` and `:265`-`:278`.
9. `pytest-waves-architecture-plan.md:164`, "When a new pytest or pytest-xdist is released, move the test environment to it and run the tests … Record the versions that were run in architecture §7". This procedure now applies and is not yet done.

## 5. Recommendations for 0.3.0

1. **Session-end exception as a crash.**
   - Options: (a) record only; (b) also change the clause in `README.md:76`; (c) add a test, which would assert pytest-xdist's behaviour by version; (d) a code change, which I see no clean way to make.
   - Recommendation: (a). The rule was decided on 2026-12-01 with this case in view (`pytest-waves-architecture-review.md:72`-`:76`). Correct `pytest-waves-architecture.md:97` and open item 3, and mark `pytest-waves-architecture-open-items.md:138` as run with 3.9.0. Option (b) is the user's decision.
2. **Usage errors.** Record only, and keep the channel path for configuration errors. With the worker changed to raise the error itself, 38 of 96 tests in `tests/test_configuration.py` and `tests/test_channel.py` fail on 3.8.0 and 1 fails on 3.9.0. `pytest-waves-architecture-review.md:90` applies once 3.9 is the minimum.
3. **The hang.** This is a missed condition, so the user decides.
   - Options: (a) accept it as a limit and correct `pytest-waves-architecture-open-items.md:150`-`:151` and `:163`; (b) change the code so such a run ends with an error, for example by taking up the alternative rejected at `:151`.
   - Recommendation: (a) for 0.3.0, with (b) as a separate question. 0.2.x behaves the same, and with 3.9.0 only the `pytest.exit(returncode=0)` case is left.
4. **`--dist loadgroup` suffix.** Update open item 9 (released, run on pytest 9.0.0 and 9.2.0). README unchanged, as decided on 2026-12-02.
5. **Stale records.** Update the places in point 5 of section 4, following "When changing the documents" in CLAUDE.md. Before editing the docstring in `scheduler.py`, check that no mutation entry matches its text.
6. **`--ramp`, `--no-header`, `execmodel`, `PYTHON_CPU_COUNT`.** Nothing, or one line in open item 9 that they were tried.
7. **Test environment for the full mutation check.** Each version detects a change the other cannot:
   - Worker raises its configuration error itself: 38 tests fail on 3.8.0, 1 on 3.9.0.
   - Scheduler without the extra argument (`tests/test_channel.py`): 22 pass on 3.8.0, 5 fail on 3.9.0. The mutation list has no entry for it.
   - Options: full check on 3.8.0; full check on 3.9.0, as `pytest-waves-architecture-plan.md:164` says; or full on one and the plugin and scheduler entries on the other.
   - Recommendation: the third, with 3.8.0 for the full run because all 325 entries were recorded there, and add an entry for the extra argument once an environment has 3.9.0.

## 6. CI

The matrix still runs all tests with 3.8.0, but only on Python 3.11 with pytest 9.0.0. Two combinations no longer run anywhere: 3.8.0 with pytest 9.2, which is what every recorded "verified by running" statement and the mutation check used, and 3.9.0 with pytest 9.0.0. The latest and development jobs currently run the same pytest-xdist source.

- Option A: leave it.
- Option B: add one Linux job, pytest-xdist 3.8.0 pinned with the latest pytest on Python 3.15.
- Option C: B plus pytest 9.0.0 with the latest pytest-xdist on Python 3.11.

I recommend B, recorded in open item 13 and plan §6: one job of about two minutes restores the combination that the records rest on. C adds a combination in which I found one visible difference (the node id suffix), which no test asserts.

## 7. Not checked

- Windows, Python 3.12 to 3.14, pytest 9.1.x.
- Interrupts (Ctrl-C), including left-over teardowns under an interrupt.
- Workers on other machines, `--px`, rsync, `-X cpu_count`, `-n logical`.
- pytest-xdist's crash fixes for its own `loadgroup` and `loadscope` schedulers; they apply only without waves.
- `--no-header` and the `--tx` variants with `--no-waves`; the new options combined with crashes.
- The whole test suite and the mutation check with 3.9.0, so whether all 325 entries are detected there.
- README sentences not specific to parallel runs (`--lf`, `--ff`, `--nf`, `--sw`, two files with one node id, other plugins' collectors) with `-n`; a JUnit XML comparison.
- Design documents beyond architecture §1 to §4 and open items 1 to 4, 9 to 11 and 13. The interface table rows 107 to 126 I read only at their start.

## 8. Evidence and housekeeping

Everything is under `$SP/x39/zb/D/`:
- `tools/drive.py` (driver) and `tools/summ.sh` (summaries)
- `p/` (ten projects)
- `logs/` (528 logs, named `<scenario>-<version>-<run>.log`)
- `repo/` and `repo-mut/` (my copies, both restored to e2d9689)
- `env/` (six environments of my own)

Things to know:
- Nothing was installed into the two given environments, and the read-only repository is unchanged. I verified that both given environments run identical pytest-waves source and that the installed pytest-xdist matches the tags.
- Beyond the recipe for plugin environments, I built two environments with pytest 9.0.0 on Python 3.11 (CI's lowest combination) for the node id suffix, and two clean ones to run two repository test files on a mutated copy.
- Runs that I killed (hangs, `--looponfail`) left channel directories in `/tmp`. I removed the 12 that were mine, identified by date and by the tests they name. Twenty from 2026-12-11 are not mine and remain.
- One wait loop of mine matched its own command line and ran to the 30-minute background limit; nothing was lost.
- One batch (`usage1-midrun`) aimed the error at a worker that usually did not run the test; I discarded it and reran it as `usage-midrun`.
- No process of mine is running. The pytest processes now on the machine use the shared environments from other directories.
