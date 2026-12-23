# What the reviewer ran itself

Python 3.15.2, pytest 9.2.0, execnet 2.1.2, pluggy 1.7.0, on the machine of the check. Times of the day are KST.

* The records: `tests/mutation_records.py` of a clean clone at 322bc21, exit code 0; the reviewer's reader, exit code
  0; `tools/rawparse.py`: every entry once in the 29 parts, 592 tests in every control, no mark, the states before
  and after the same, runs of 323 to 1045 s, 412 s on average, the longest gap between samples 15.1 s, the highest load
  3.49. Part 16 took 91.8 minutes, over the 90 that the plan aims at.
* The suite at 322bc21: 592 passed with pytest-xdist 3.9.0 (372.6 s) and with its master 71c6acadd (374.7 s), and at
  the priority of the check on cores 4 to 7 in 346.5 s.
* Why a run of the check took 411 s: the check sets `PYTHONDONTWRITEBYTECODE`, and its environment had never run
  pytest without it, so pytest rewrote the modules of pytest-xdist anew in every run (no `*-pytest-9.2.0.pyc` in it; a
  small run took 1544 ms against 1411 ms, with `-n 2` 3660 against 3143).
* The suite with an outer `-n`, all 592 passed each time: `-n 4` on all cores 119 s, `-n 6` 113 s, `-n 8` 114 s; on
  cores 4 to 7 at niceness -10 `-n 4` 137.5 s, `-n 6` 138.6 s, with pytest-xdist 3.8.0 148.6 s, in a new environment
  157.8 s (load at most 10.5).
* `tools/candidates.py` was doubted when the first 34 changes all survived. Checked: the workers of an outer run import
  the changed copy; entries 1, 38, 60, 130 and 204 die the same way; and four survivors behave differently from the
  unchanged code when run by hand (`tools/behave.sh`), which follows the documents.
* `--dist` load, each, loadscope, loadfile, loadgroup and worksteal with declared waves, with 3.9.0 and master: the order
  of the waves and the groups hold.
* The bugs, by hand on the unchanged code: B1 with pytest-rerunfailures 16.7, sequentially and with `-n 2`, and in
  0.2.0 and 0.2.1 from PyPI (its second form also in 0.1.0); B2, B3 and B4.
* The 55 gap tests together, 260 cases, with an outer `-n 4`: all pass on the unchanged code with 3.9.0, 3.8.0 and master
  but `test_gap_scheduler_5.py`, which reads PYTEST_XDIST_WORKER and passes only without an outer run.
