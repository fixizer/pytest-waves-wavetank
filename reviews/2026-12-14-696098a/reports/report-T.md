Review of 32206b2 and 696098a: the new test, the new entry, the docstrings and the statements about what runs do. Nothing in the repository was changed, no process of mine is running, and `$SP/x39/repo` is still clean at 696098a.

The test, the entry and the syntax trees are sound. Six statements about what runs do are imprecise or incomplete; none can give a wrong verdict in the full check. Everything is under `$SP/r696/T/` (scripts in `scripts/`, projects in `proj/`, outputs in `logs/`).

## Findings

**1. imprecise (false as written) — `src/pytest_waves/scheduler.py:204-206`**
- Text: "a worker that ends its session by itself, as pytest.exit() in one of its hooks does, exits normally as well".
- `pytest.exit()` without a return code, or with 2, is the interrupt's exit status and is handled as a worker that went down (your established runs).
- With pytest-xdist 3.9.0, return code 4 does not do it either. `MODE=exit_cf:4` on `proj/e1`, `-n 2`: "2 passed", then `ERROR: <WorkerController gw1> exited with a usage error`, exit code 4 (`dsession.py:209-215`). With 3.8.0 the same run has no end within 40 s.
- The same gap is in "with an exit status other than that of an interrupt" (architecture:74, open items:151 and :640) and in "`pytest.exit()` with a return code in a hook of one worker does this, with pytest-xdist 3.8.0 and 3.9.0" (architecture:74).
- Correction: "as pytest.exit() with a return code does" in the docstring; in the documents "other than that of an interrupt or, with pytest-xdist 3.9.0, of a usage error, which ends the run with exit code 4". A docstring change keeps the syntax trees.

**2. imprecise — which wave the other worker waits for** (`scheduler.py:207-209` "of their wave"; architecture:74 and open items:640 "of the wave of those tests")
- The waiting worker is parked on a later wave than that of the tests left. That wave gets no verdict because the wave of the tests left never finishes.
- `proj/e4` (test_a and test_b in wave first, test_c in wave second), `MODE=exit_cf:0`, `-n 2`, timeout 40, both versions: no end (`logs/q4/cf0-e4-380-1.log`, `cf0-e4-390-1.log`). With 3.8.0, gw0 completes items 0 and 1, and gw1 ends holding items 2 and 3, both of wave first. gw0 then stays parked on item 4, of wave second.
- Where the tests left are only of the awaited wave (your second layout), nobody waits and the run ends with the internal error.
- Correction: "does not end while another worker is parked on a later wave, which gets no verdict because the wave of a test that is left never finishes".

**3. missing — a worker that ends by itself after it has started a test** (`scheduler.py:196-197`, open items:151, item 27)
- The round was to correct "A worker that exits normally has finished the items it was sent before the shutdown command, so there is none". The new paragraph covers only tests that had not started.
- `MODE=exit_fx:0` and `exit_fx:3` (pytest.exit with a return code in an autouse fixture, gw1 only) on `proj/e1`, `-n 2`: `INTERNALERROR> AssertionError: ('test_b.py::test_b1', <WorkerController gw1>)`, "2 passed", exit code 3. That is 3 of 3 runs with each version (`logs/q4/fx*.log`).
- crash_item names the started test at a normal exit, and pytest-xdist's `assert not crashitem` fails (`dsession.py:231` in 3.9.0, `:217` in 3.8.0).
- With `--no-waves` the same error comes from pytest-xdist's own scheduler ("3 passed"), so pytest-waves behaves as pytest-xdist does there.
- Correction: one sentence in the docstring and in item 27, and limit the first sentence to a worker that exits after the shutdown command.

**4. imprecise and missing — a session-finish hook that raises can cut the run short** (open items:138, architecture:98)
- Open items:138 says `-n 3` and `-n 4` gave "6 passed, 3 errors" and "6 passed, 4 errors", "where every test passed in every run". My runs of the described project (`proj/p5c`: two modules in wave first, one in wave second, instant tests, 3.9.0) do not support that for `-n 4`:

  | Runs of `-n 4` | "4 passed, 4 errors" | "6 passed, 4 errors" |
  | --- | --- | --- |
  | unpinned | 7 of 8 | 1 of 8 |
  | `taskset -c 0-1` | 8 of 8 | 0 |
  | `taskset -c 4-7` | 1 of 8 | 7 of 8 |

- The fourth worker has no group, ends at once and goes down, and the run is stopped before the second wave gets its verdict.
- `-n 3` on that project: "6 passed, 3 errors" in 24 of 24 runs. With one module of the first wave at 0.5 s a test (`proj/p5c_slow`): "4 passed, 3 errors" and "4 passed, 4 errors" in 4 of 4 runs each with `-n 3` and `-n 4`.
- With one module in the first wave (`proj/p5c_122`), all six pass in 6 of 6 runs each; that is probably the worker's layout.
- 3.8.0: "6 passed", exit code 0, every run.
- Architecture:98 says only "each such worker is reported as gone down, with the traceback, and the run fails". It leaves out that the first worker to end early stops the run, so later waves and unsent tests do not run (README line 76's rule).
- Correction: at :138 replace "where every test passed in every run" with what decides it (a worker with no group left while the current wave still runs); add the clause at :98.

**5. imprecise — architecture:419**, "each change fails the same 135 tests ..., which expect a configuration error from a parallel run and get pytest-xdist's internal error, exit code 3"
- Two of the six failing tests in `tests/test_parallel.py` fail differently under entries 117 and 119 with 3.8.0: `test_partial_selection_is_told_once_also_when_one_worker_alone_finds_it[gw0]` and `[gw1]`.
- Their run does not end, and the harness interrupts it: "conftest.Hung: the run did not end within 20 seconds", "no tests ran in 20.1s" to "20.3s".
- This is caused by the change, not by load. One worker alone ends before it sends its list, and the controller of 3.8.0 never calls schedule. It happened in 4 of 4 occurrences (two cells of two tests); I did not rerun them alone.
- Consequence: a 3.8.0 run of these entries by name takes at least 40 s longer, and a "Hung" there is no sign of load.

**6. nit, missing — two neighbors of item 27's condition "after the tests were handed out"**
- Earlier end, list already sent: `MODE=exit_cf:0 HOLD_gw0=1` on `proj/e1` gives "5 passed", exit code 0, with both versions. gw1's last event arrives first, it is sent nothing, and nothing is reported. The documents record this outcome only for the usage error with 3.8.0.
- End before the list is sent (pytest.exit in a tryfirst `pytest_collection_finish` of gw1): no end within 15 s with 3.9.0 and 3.8.0, and also with `--no-waves` (run with 3.9.0), so it is pytest-xdist's own hang.
- Both matter for item 27's "alternatives for later".

**7. observation, no correction — entry 119 detects nothing that 117 does not**
- Both fail the same tests in every cell below. A worker that raises in pytest-waves' tryfirst hook never sends its list, so what it wrote is never read.
- Only a raise after the list is sent differs (the late raise below), and the list has no entry for it. This follows the user's decision 2.11.

## Checked and found right

**Question 1: the new test**
- It pins the `-x`/`--maxfail` half of README line 64's parenthesis for an undeclared wave: exit code 2, no "ERROR:" line, no test, and pytest-xdist's own "xdist.dsession.Interrupted: stopping after N failures". Ctrl-C is not pinned, as decided.
- Passes with 3.9.0, with 3.8.0, and on Python 3.11.15 / pytest 9.0.0 / pytest-xdist 3.8.0 (6 of 6 runs; `tests/test_channel.py` and `tests/test_parallel.py` together: 72 passed).
- Stability: 25 of 25 with 3.9.0 and 25 of 25 with 3.8.0 on a quiet machine; 10 of 10 each while `tests/test_whole.py` ran beside it (load up to 5.4). No failure and no Hung.
- No order of the two workers' events can fail a case with the unchanged code:
  - A worker's failed collection reports reach the queue before its collection-finished event (same channel, `workermanage.py:397-399`).
  - The loop shuts down right after the event that reaches the limit (`dsession.py:144-148` in 3.9.0, `:137-141` in 3.8.0).
  - A collection-finished event is then dropped before the hook (`:302-303`, 3.8.0 `:285-286`).
- `--maxfail=2` is counted as 2 everywhere. One worker's two reports are different strings, and the message is formed when the count first reaches the limit, so it does not depend on merging. Measured in all three environments: `countfailures=2 distinct=2 types=['str']`, "2 errors". The three Windows jobs of CI run 49043297877 passed 592.

**Question 2: failing tests per cell** (`tests/test_channel.py` and `tests/test_parallel.py`, 72 tests; control 72 passed with both versions)

| Change | 3.9.0 | 3.8.0 |
| --- | --- | --- |
| (i) entry 117 | 4 failed | 10 failed |
| (ii) entry 119 | the same 4 | the same 10 |
| (iii) late raise | 3 failed | 72 passed |

- The 4: `test_configuration_error_of_a_worker_is_in_the_channel_when_its_collection_is_finished` and the new test's `[-x]`, `[--maxfail=1]`, `[--maxfail=2]` (exit code 4 in place of 2).
- The 10: in `tests/test_channel.py`, that channel test, `test_channel_is_gone_when_the_run_has_ended[configuration error]` and `[configuration error without a declaration]`, and `test_channel_is_still_there_when_the_workers_end`. In `tests/test_parallel.py`, the three cases of `test_configuration_error_is_told_once`, the new test's `[no stop option]`, and the two cases of finding 5. The three stop cases pass.
- Late raise with 3.9.0: only the three stop cases fail; the channel test passes.
- `tests/test_collection_errors.py` and `tests/test_node_ids.py` under 117 and 119: 69 passed with 3.9.0; 2 and 13 failed with 3.8.0, as architecture:419 records.

**Question 3: the list**
- 326 entries, each applies exactly once, all names distinct; every changed module parses and none keeps its syntax tree.
- Only "distribution left on for the plan" (114) is contained in another name (115).
- The list without entry 119 equals the list of e2d9689, so 177, 163 and 319/325/326 are right. Part 16/29 is entries 169 to 179; the `scheduler.py` entries are in parts 10 and 13 to 17.
- Entry 119 stands after 118 (line 219) and before 120 (line 223). The list as a whole is ordered by topic, not strictly by source line.

**Question 4**
- The syntax trees of `src/` equal e2d9689's with docstrings left out; only `scheduler.py` differs.
- The add_node_collection docstring is true (`dsession.py:310`, `remote.py:270-278`, `protocol.py:24-29`).
- The changed comments in `tests/` are true; the guard does check the project itself (`tests/test_node_ids.py:93`).
- pytest.exit(returncode=0) in a tryfirst `pytest_runtestloop` of gw1: no end within 40 s, both versions.
- Third layout (one wave, `proj/e3`): "2 passed", "Unexpectedly no active workers available", exit code 3, both versions.
- `--no-waves` on the first layout: AssertionError from pytest-xdist's check, exit code 3, 2 of 2 each.

**Question 5** (all supported except findings 2 and 4)
- Node id inside a failing module: sequential exit code 4 "found no collectors", with and without `-x`. `-n 2 -x` and `--maxfail=1`: exit code 4 with 3.9.0, 2 with 3.8.0, 5 of 5 each, also with `--no-waves`. Without a stop option: 4 with 3.9.0, 2 with pytest-waves' line with 3.8.0, 8 of 8 each.
- Ctrl-C to the process group during a 6 s import: sequential exit code 4 with the configuration error; `-n 2` exit code 2, "KeyboardInterrupt", no configuration error; 3 of 3 each version. The workers-only stand-in ends a parallel run with the configuration error, 3 of 3 each.
- Teardown error after `-x`: "1 failed, 1 passed, 1 error" with 3.9.0, "1 failed, 1 passed" with 3.8.0, exit code 2, 4 of 4 each. Without `-x`: "1 failed, 1 passed, 1 skipped, 1 error" with both.
- `-n 2 --maxfail=2` with a NameError module: exit code 4 in 20 of 20 with each version; held back 1.5 s: exit code 2 in 5 of 5 each; sequential: 1 error and the configuration error.
- Usage error in gw1's `pytest_collection_modifyitems`: with 3.8.0 "5 passed" and "4 passed", exit code 0, 8 of 8 each, never a hang; with 3.9.0 exit code 4, 3 of 3 each. In the traced 3.8.0 run, gw1's last event followed its test list by 1 ms; the receiver thread flags the worker as down at once (`workermanage.py:418-419`), which is why it is sent nothing. After pytest.exit the gap was about 150 ms.
- Sequential `-x`: failing module last gives pytest's own "1 error during collection", exit code 2, no test; pytest-waves' line appears only with `--continue-on-collection-errors`. Failing module first gives exit code 1 and no configuration error. An undeclared wave collected before the failing module gives exit code 4.

**Question 6**: the cited lines are right for both versions, including `remote.py:142-156` against `:141-149` and `load.py:252-255` against `:255-258`. `git diff da9a305 v3.9.0 -- src/` is empty, and HEAD (746b799) has no change under `src/`.

## Not checked
- Windows itself; only the CI log.
- `tests/test_configuration.py` and `tests/test_whole.py` under the changes (the 34 and 76 of the record), and the whole-suite counts, which are yours.
- The runs with v0.1.0 and 0.2.1, pytest 26a3e48, and the zero-base review's own projects.
- The late raise against the whole suite with 3.8.0; two files only.
- Timing-dependent outcomes have 3 to 24 runs each on this machine. The usage-error case never hung for me, though the zero-base review saw 4 of 6.
- `tests/mutation_part.py`, the plan's procedure, the CI job and CLAUDE.md are not my part.