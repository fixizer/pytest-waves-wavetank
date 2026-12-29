# The README, read against the code

It belongs to sentences 32 to 45 of `blocks/c82f7fd-documents.txt` (second version, 2026-12-29). The README becomes the page of 0.3.0 on PyPI, which cannot be changed without a new version. So each of its sentences was read against the code of c82f7fd, its tests, the recorded limits and the sources of pytest and pytest-xdist. No sentence was false in what it says of pytest-waves in its main case. The sentences below complete it. Nothing ran for this, since the full check was running: "by reading" says that it has not been tried yet. Lines are those of c82f7fd; `_pytest` is that of pytest 9.2.0 (9.0.0 has the same).

| Sentence | What was missing | What shows it |
|---|---|---|
| 32 | The settings for a project that has `[tool.pytest.ini_options]`: with the example added beside that table, pytest ends with an error of its own | `_pytest/config/findpaths.py` 167 to 173; `docs/design/verify_interface.py` 113 to 115 reads the settings from each table alone. The error by reading |
| 33, 42 | The marker of a single case, in `pytest.param(..., marks=...)`, loses against the same marker on its function: pytest puts it after the function's and takes the first. It does come before those of the class and the module | `_pytest/python.py` 1726 to 1729, `_pytest/nodes.py` `get_closest_marker`; `src/pytest_waves/classify.py` 224 and 247. By reading |
| 34, 45 | A test that pytest-rerunfailures runs again: only its last result counts, for its wave and for the stop of its group | `src/pytest_waves/state.py` 29 to 78; `tests/test_reruns.py`; concept §5.1; architecture §2, Group stop, line 68 |
| 35 | What the README says of stopped tests and `--lf` holds for those of a blocked wave as well. And pytest takes a skipped test off its list of those that failed, so one that failed in an earlier run is forgotten | `_pytest/cacheprovider.py` 362 to 366. By reading |
| 36 | A text file with doctests is a group of the kind `"module"`, not `"file"` | `tests/test_files.py` 701 to 704. pytest also collects `test*.txt`, and a `.txt` or `.rst` file named on the command line, without the option: `_pytest/doctest.py` 149 to 153 |
| 37, 43 | `--sw` takes the tests before the failed one, in the order of the collection, for passed, before pytest-waves puts the tests in order. So a run with it can pass although tests of later waves have never run | `_pytest/stepwise.py` 153 to 174; `src/pytest_waves/plugin.py` 301 to 343 and 1530 to 1545. By reading |
| 38 | The workers have to collect the tests in the same order, too. A set of strings has another order in each process, so with it as the values of `parametrize` a parallel run ends with "collected different tests" | `src/pytest_waves/scheduler.py` 142 to 147; `tests/test_parallel.py` 546 and 547 ("another order") |
| 39 | The error where a test or a fixture empties the temporary directory. The error calls it a malfunction, and only the changelog says what to do | `src/pytest_waves/plugin.py` 588 and 1490; open items, lines 796 and 797 |
| 40 | `--max-worker-restart` has no effect | `src/pytest_waves/plugin.py` 135 to 139; `tests/test_parallel.py` 1361; open items, line 93 |
| 41 | "session fixtures exist once per worker" leads one to expect that one with `params` is set up once for each parameter. pytest puts the tests in an order for that, which the groups undo: with two parameters and three modules, 2 become 6 | `_pytest/fixtures.py` 316 and 2063 to 2065; `src/pytest_waves/plugin.py` 1530 to 1545; concept §7.2. By reading |
| 44 | The record of the above in the open items | |

Left as it is, though a reader could want it:
- That a configuration error ends with exit code 4: a plugin can make another one of it, as pytest-robotframework does (open items, line 747).
- The comment `by="module" (the default)` in the example, and the same words in `pytest --markers`: `wave_group(stop_on_failure=True)`, without `by=`, is a configuration error, and it names the right form. The words in `pytest --markers` are code.
- With pytest-xdist 3.8.0 and pytest before 9.2, `--dist loadgroup` adds `@name` to the node ids, also in `report.waves`: decided in item 9 of the open items (line 147).
