# Zero-base review B of README line 64 at e2d9689, with pytest-xdist 3.8.0 and 3.9.0

## 1. Verdict

- With the unchanged source, no cell of the matrix ends differently under 3.8.0 and 3.9.0, and no test ran in any run with a collection or configuration error.
- Beside the matrix, four things do not match the documents:
  1. **3.9.0 only:** when pytest itself ends a worker with a usage error after a failed collection report, a parallel run ends with exit code 4, also with `-x`. The README parenthesis says exit code 2.
  2. **3.9.0 only:** the kept difference ("no configuration error is reported") now holds only because the worker does not end with the error itself. No test pins it; a change that breaks it passes all 312 parallel tests.
  3. **Both versions:** after a real Ctrl-C in a parallel run, no configuration error is reported. The parenthesis names only `-x` and `--maxfail`.
  4. **Both versions:** with `--maxfail=N` above 1 and an error that pytest-xdist counts once per worker, the same command ends with exit 4 or exit 2 depending on the order of the workers' events.
- Nothing was changed in either repository; nothing was committed.

## 2. What was run

Environment: Python 3.15.2, pytest 9.2.0, pluggy 1.7.0, execnet 2.1.2. `PYTHONPATH` pointed at the copy's `src` (checked), and the installed xdist files equal the tags v3.8.0 and v3.9.0.

- **Matrix, unchanged source:** 8,180 runs over 2,082 cells; no timeout, no INTERNALERROR. Sequential cells ran once per version, parallel cells 5 times per version.
- **Beside the matrix, unchanged source:** 2,586 runs (node ids, Ctrl-C stand-in, real SIGINT, forced event orders, `-p no:waves` baseline).
- **Changed copies of `src/`:** 3,640 runs over five changes.
- **Repository tests:** only the 312 tests that start parallel runs, file by file. Not the whole suite, not `mutation_check.py`.

Kinds of configuration error (CE): undeclared wave in a marker, wave declared twice, test without a wave, partial selection by `-k` and by node id, two files with one node id, workers that collect different tests.
Kinds of collection error: ImportError module, NameError module, class with `__init__` under `-W error::pytest.PytestCollectionWarning`, sub-directory conftest that raises, two ImportError modules. Each was placed before the CE module, after it with a module following, and last.

## 3. Outcomes, unchanged source

Counts are runs per version. Both versions gave the same outcome wherever one is shown.

### Sequential (660 run cells, 1 run per version each)

| Situation | Outcome |
|---|---|
| No collection error, CE | exit 4, one `ERROR:` line |
| Collection error, no stop option, CE found | exit 4 (144/144) |
| Collection error, no stop option, no CE | exit 2 "N errors during collection"; with `--continue-on-collection-errors` plus the pytest-waves reason line (30 + 30) |
| `-x` / limit reached, a collector follows the failed one | wave declared twice: exit 4. Undeclared wave or test without a wave: exit 4 if collected before the stop, else exit 1. Partial selection: exit 1, not reported. One node id: exit 1 unless both files had reported |
| `-x` / limit reached by the last collector | exit 4 for every CE except a partial selection, which gives exit 2 and is not reported |
| `--maxfail=1` (32 cells) | same as `-x` |
| `pytest.importorskip` module | exit 0, tests ran; CE gives exit 4 |

### `--collect-only` and `--waves-plan` (840 cells sequential; 192 runs with `-n 2`)

- With `-n 2` no workers start, and each run ends like the same run without it.
- With the option: not stopped, exit 1 with the list or the plan. Without it: exit 2. A CE gives exit 4.
- When the collection is not whole, a partial selection is not reported; the plan then shows the partly selected group with "(no partial selection)".
- 12 cells (partial selection by node id × conftest error) are artifacts of my project and are excluded: pytest fails at startup on the conftest of an argument.

### Parallel, `-n 2` (366 cells) and `-n 3` (80 cells)

| Situation | 3.8.0 | 3.9.0 |
|---|---|---|
| No collection error, no CE (also importorskip) | exit 0 ×60 | exit 0 ×60 |
| No collection error, CE | exit 4 ×220 | exit 4 ×220 |
| Collection error, no stop option, no CE | exit 2 + reason line ×115 | same ×115 |
| Collection error, no stop option, CE (all 7 kinds) | exit 4 ×555 | exit 4 ×555 |
| `-x` or `--maxfail=1`, no CE | exit 2 "stopping after" ×155 | same ×155 |
| `-x` or `--maxfail=1`, CE | exit 2, no `ERROR:` line ×675 | same ×675 |
| `--maxfail=2`, two ImportError modules | exit 2 ×110 | same ×110 |
| `--maxfail` not reached, CE | exit 4 ×150 | exit 4 ×150 |
| `--maxfail=2` reached only by the per-worker count, no CE or different lists | exit 2 "stopping after 2 failures" ×110 | same ×110 |
| Same, another CE (`-n 2`) | exit 4 ×229, exit 2 ×1 | exit 4 ×230 |

- `--continue-on-collection-errors` changes nothing in parallel (36 cells).
- pytest-xdist counts a NameError, class or conftest error once per worker: "2 errors" with `-n 2`, where a sequential run has 1.

## 4. Contradictions and differences

### F1. 3.9.0: pytest's own usage error in a worker ends the run with exit 4, also with `-x`

Scenario: a node id inside a module that fails to import, in `zb/B/projects/none-import-z`:
`python -m pytest -p no:cacheprovider -n 2 [-x] m_cfg_test.py z_import_test.py::test_x`

| Run | 3.8.0 | 3.9.0 |
|---|---|---|
| Sequential | exit 4, "found no collectors for …" | same |
| `-n 2 -x` | exit 2 "stopping after 1 failures" (5/5) | exit 4, pytest's error (5/5) |
| `-n 3 -x` | exit 2 (5/5) | exit 4 (5/5) |
| `-n 2`, no stop option | exit 2, pytest-waves' stop with its reason line (5/5) | exit 4 (5/5) |
| `-n 2`/`-n 3`, no stop option, each worker held 1.5 s before it finishes | exit 2 (10/10) | exit 2 (10/10) |

- With `-p no:waves` and `-x` the result is the same, so this is pytest-xdist's behavior: `xdist/dsession.py:209-215` raises the worker's usage error, and the loop at `:144-150` keeps handling events after the stop has begun.
- A node id inside a class that fails to collect behaves the same (3/3 each).
- With a wave declared twice in that run and `-x`: sequential reports the CE; `-n 2` gives exit 2 on 3.8.0 and pytest's error (not the CE) with exit 4 on 3.9.0.
- Without a stop option the 3.9.0 outcome depends on event order (last row).
- Contradicted on 3.9.0:
  - `README.md:64`, "end the run with exit code 2";
  - architecture §3 step 3 (line 92), "it ends with exit code 2";
  - open item 18 (line 316), "with exit code 2, before it calls schedule".
- "No configuration error is reported" still holds there.

### F2. 3.9.0: the kept difference rests on pytest-waves' own worker code, and no test pins it

Open item 11 (line 164) gives one reason: pytest-xdist no longer calls the collection-finished hook. On 3.9.0 a second condition is needed: the worker must not end with the error (`plugin.py:213-220`). Evidence is in section 6.

### F3. Both versions: real Ctrl-C in a parallel run reports no configuration error

SIGINT was sent during a slow import that is collected after the CE (`drv/sigint.py`):

| Run | Outcome (both versions) |
|---|---|
| Sequential | exit 4 with the CE (undeclared wave, wave twice, one node id) |
| `-n 2`, SIGINT to the process group or to the controller | exit 2 "KeyboardInterrupt", no CE (3/3 each) |
| `-n 2`, SIGINT to the workers only | exit 4 with the CE (3/3) |

- The "workers only" case is what the stand-in of `tests/test_whole.py` (`CTRL_C`) reproduces in a parallel run.
- This is a missed condition in the README sentence rather than a strict contradiction: "unless another configuration error ends it" has a parenthesis for pytest-xdist that names only `-x` and `--maxfail`.
- Architecture line 97 already describes the controller's interrupt.

### F4. Both versions: `--maxfail=N` above 1 with a per-worker-counted error differs between runs

Scenario: `-n 2 --maxfail=2`, one NameError module (or class, or conftest error), plus a CE.

- Plain runs: exit 4 with the CE in 817 of 820, exit 2 "stopping after 2 failures" in 3 (one on 3.8.0, two on 3.9.0).
- Forced orders (`plugins/zb_delay.py`):
  - worker gw1 collecting 2 s later gives exit 4 (5/5 per cell and version);
  - every worker waiting 1.5 s before the end of its collection gives exit 2 (5/5).
- Sequential: exit 4 always.
- With different test lists as the CE: always exit 2.
- No sentence is strictly broken, but the documents give the per-worker count only for the number in the message (open item 18, line 314), not for the limit.

### F5. Other differences

- **Node id that is not found, no collection error, `-n 2`:** 3.8.0 exits 5 "no tests ran" with no error; 3.9.0 exits 4 with pytest's "not found" (5/5 each, same with `-p no:waves`). This is outside line 64.
- **Ctrl-C stand-in plus different test lists:** exit 4 or exit 2 between runs, both versions.
- **Wording, architecture line 87:** "the stop of pytest-waves comes first" holds only with the option. Without it, pytest's own "1 error during collection" ends the run, with the same exit code 2 and no test. Open item 18 line 316 does say "with the option".

Every other statement held in all runs. That covers the remaining clauses of line 64 and the counts of open item 18. Open item 11's result for a worker that raises is reproduced: exit 3 on 3.8.0, exit 4 with one error on 3.9.0.

## 5. Question 2: which tests pin what

"Both" means the test is parametrized sequential and parallel.

| Behavior | Tests | Missing |
|---|---|---|
| Collection error stops the run, ends as pytest ends it | `test_collection_errors.py`: `test_collection_error_stops_the_run_before_any_test_runs`, `test_blocking_wave_whose_only_module_fails_to_import_runs_nothing`, `test_run_stops_with_the_number_of_collection_errors`, `test_run_stops_after_the_end_of_collection`, `test_run_stops_without_the_terminal_plugin`, `test_setup_plan_is_stopped`, `test_exitfirst_runs_no_test_when_the_module_that_fails_to_import_is_collected_last` (all both); `test_parallel.py::test_collection_errors_are_counted_as_pytest_xdist_counts_them` (parallel) | Only modules that fail at import; no class or conftest error for the stop without `-x`, in either mode |
| Configuration error first | `test_collection_errors.py::test_configuration_error_comes_before_a_collection_error` (both), `test_node_ids.py::test_file_that_fails_to_collect_counts` (both), the run without `-x` in `test_whole.py::test_collection_that_x_stops_is_not_checked` (both) | A setting error or a test without a wave beside a collection error |
| Different test lists | `test_parallel.py::test_workers_that_collect_different_tests_end_the_run`, `::test_module_that_only_one_worker_fails_to_import_ends_the_run_with_the_difference` (parallel) | Different lists plus an error that every worker has |
| Collection not whole: partial selection not reported | `test_whole.py::test_collection_that_x_stops_is_not_checked`, `::test_collection_that_x_stops_in_the_middle_of_the_module_is_not_checked`, `::test_collection_that_ctrl_c_ends_is_not_checked` (both); `::test_collection_that_a_plugin_stops_is_not_checked`, `::test_hook_that_raises_after_its_yield_leaves_the_ending_to_pytest` (sequential) | `--maxfail` appears in no test; no real interrupt of the controller |
| "Unless another configuration error ends it" | `test_whole.py::test_other_configuration_error_keeps_its_priority_in_a_collection_that_is_not_whole`, `test_node_ids.py::test_collection_that_x_stops_gives_the_error_for_the_files_that_reported` (both sequential only) | Nothing in parallel |
| Parenthesis: exit 2, no configuration error | Exit 2 only: the parallel cases of the two `-x` tests of `test_whole.py` and of the `exitfirst` test. None has a configuration error that a worker finds | "No configuration error is reported" has no test in any mode |
| `--collect-only` / `--waves-plan` not stopped | `test_collection_errors.py::test_collect_only_is_not_stopped`, `test_plan.py::test_plan_is_shown_after_a_collection_error_with_continue_on_collection_errors`, `::test_plan_is_not_shown_after_a_collection_error` (both, but no workers start) | — |
| importorskip | `test_collection_errors.py::test_module_skipped_during_collection_does_not_stop_the_run` (both) | — |

## 6. Question 3: own code or pytest / pytest-xdist

Baseline with `-p no:waves` (`x-baseline-orig.jsonl`, 384 runs, versions identical):

- **pytest's own:** the sequential stop without the option; `-x` during collection (exit 1).
- **pytest-xdist's own:** exit 2 at the limit in a parallel run.
- **pytest-waves' own:** the sequential stop with the option (pytest alone runs the tests, or one test under `-x`); the parallel stop without a limit (pytest-xdist alone runs the tests, exit 1).

Changed copies of `src/` (`zb/B/mut/`), 148 cells each, 3 runs per parallel cell and version:

| Change | 3.8.0 | 3.9.0 |
|---|---|---|
| `raise`: worker raises instead of writing (`plugin.py:214`, the mutation-list entry "worker ends with the configuration error itself") | 40 cells give INTERNALERROR, exit 3; 8 racy `--maxfail=2` cells always give exit 2; `-x` cells unchanged | 16 limit-reached cells give exit 4 with the CE instead of exit 2; the rest unchanged |
| `writeraise`: writes, then raises | same as `raise` | same as `raise` |
| `lateraise`: writes as now, then ends with the error after pytest-xdist has sent the test list (worker-only second plugin) | no cell changes | the same 16 cells give exit 4 with the CE |
| `swallow` / `keep`: controller ignores the error / worker keeps it | 48 cells differ, identical in both versions: exit 2 with the collection-error stop instead of exit 4, or INTERNALERROR without a collection error; `-x` cells unchanged | same |

So "a configuration error ends the run with its own error" is pytest-waves' code on both sides. The `-x` outcome does not depend on the controller's code.

The 16 cells are: undeclared wave, wave twice and one node id, each with `-x` after a collection error the worker's collection had passed (13 cells), and with `--maxfail=2` after two modules (3 cells).

Repository tests under the changes (312 tests: `test_parallel.py` 46, `test_channel.py` 22, and `-k parallel` in ten other files, 244):

| Change, version | Result |
|---|---|
| `lateraise`, 3.9.0 | 312 passed |
| `lateraise`, 3.8.0 | 312 passed |
| `raise`, 3.9.0 | 311 passed; only `tests/test_channel.py::test_configuration_error_of_a_worker_is_in_the_channel_when_its_collection_is_finished` fails |
| `writeraise`, 3.9.0 | same single failure |
| `raise`, 3.8.0 | 58 of 138 fail in the five files run (`test_channel`, `test_parallel`, `test_configuration`, `test_collection_errors`, `test_node_ids`) |
| Unchanged, both versions | `test_channel.py` and `test_parallel.py` pass (controls) |

**The precise statement asked for:** under `lateraise` with pytest-xdist 3.9.0, in those 16 cells, the README parenthesis, architecture §3 step 3 and open item 11 become false, and none of the 312 parallel tests fails. The change touches only workers, so the 276 sequential tests cannot notice it; I did not run them.

Also, `test_parallel.py::test_configuration_error_is_told_once` says in a comment that "no worker exits with it", but it passes under `raise` on 3.9.0.

## 7. Question 4: options before 0.3.0

Everything below needs the user's decision. The sentences were approved, and a missed condition counts as wrong.

1. **F1, README parenthesis and its two source sentences.**
   - A: drop the exit code and say only that pytest-xdist ends the run and no configuration error is reported; record the 3.9.0 case in open items 11 and 18 and in architecture line 92.
   - B: keep "exit code 2" and add the exception.
   - C: leave the README and record it as a limit.
   - Recommendation: **A**. The exit code is pytest-xdist's, and "no configuration error is reported" held in all 765 limit-reached runs per version.

2. **F2, add a parallel-only test.**
   - Place: `tests/test_parallel.py`, after `test_configuration_error_is_told_once`, passing `-n 2` itself.
   - Content: an undeclared wave plus module(s) that fail to import, with `-x`, `--maxfail=1`, and `--maxfail=2` with two modules. Assert exit 2, `result.errors == []`, `result.order == []`, "stopping after N failures"; and exit 4 with the one error without the stop option.
   - Candidate: `zb/B/candidate/test_candidate.py`. It passes on e2d9689 with both versions and fails against `raise` and `lateraise` on 3.9.0. On 3.8.0 `lateraise` cannot be detected.
   - Also add a mutation entry for `lateraise`, and update open item 11 line 163 and open item 9 lines 135 and 138: "development version" is now 3.9.0, and the channel path also keeps the kept difference.
   - Alternative: keep it untested as an accepted limit, but then the README should not state it as fact.
   - Recommendation: **add the test**. It is the only thing that would notice this on 3.9.0, and CI's development job would warn of the next change.

3. **F3, Ctrl-C.**
   - A: name Ctrl-C in the parenthesis. An optional test is in the candidate file: a controller plugin that raises KeyboardInterrupt before the channel is read; it passes on both versions.
   - B: record it in open item 11 without a README change.
   - Recommendation: **A, without the test**. Architecture line 97 already says no test exercises the interrupts.

4. **F4, the `--maxfail` race.** Record in open item 18 that pytest-xdist's count also decides the limit, and that with a CE the order of events decides between exit 4 and exit 2. No test, no behavior change.

5. **Procedure.** Plan §6 line 164 asks to move the test environment to a new pytest-xdist and record it in architecture §7. That is due for 3.9.0, and the full mutation check should run there. On 3.9.0 the entry "worker ends with the configuration error itself" is killed by one test, not dozens. For reference, the CI log in the scratchpad (`x39/ci-48901301112.log`) shows 588 passed in all 9 jobs at e2d9689, 5 of them on 3.9.0; I read only the versions and pass counts from it.

6. **Behavior change.** None recommended. Letting workers end with the error would make `-x` runs match sequential ones on 3.9.0 but give INTERNALERROR on 3.8.0.

7. **Minor.** Architecture line 87: add "with the option".

## 8. Not checked

- The whole test suite and `tests/mutation_check.py`. For `raise` on 3.8.0 only five files were run.
- Any other Python, pytest or OS, and the development version of pytest-xdist.
- The full product of the matrix:
  - `--maxfail=1`, `-n 3`, and `--continue-on-collection-errors` in parallel ran on samples only;
  - "test without a wave" and partial selection by node id ran only with import and class errors;
  - the changed copies ran on 148 cells with 3 runs each;
  - no project without a `waves` declaration.
- A collection error that only one worker has.
- Ctrl-C from a real terminal: I sent SIGINT from a driver, 3 runs per case and version.
- Event orders other than the ones I forced.
- Mutation-list entries other than the one equal to `raise`. The copies `ignore`, `raise_ignore` and `raise_swallow` were built but not run.

## 9. Files

Everything is under `$SP/x39/zb/B/`:

- `drv/` — drivers and analysis (`matrix.py`, `runner.py`, `projects.py`, `analyze.py`, `pivot.py`, `extras.py`, `sigint.py`, `nodeid_in_broken.py`, `nodeid_in_broken2.py`, `baseline.py`, `mutdiff.py`, `run_tests.sh`)
- `logs/` — one JSON line per run with full output (`*-orig.jsonl`, `x-*.jsonl`, `mut-*.jsonl`), and `tests-*.log`
- `projects/` — the scratch projects
- `plugins/` — `zb_ctrlc.py`, `zb_delay.py`
- `mut/` — the changed copies of `src/`
- `candidate/test_candidate.py` — the candidate tests
- `repo/` — my copy of the repository, unchanged
