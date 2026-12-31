# Trials for the documents of 0.4.0 (2026-12-31)

`blocks/stage-9-documents.txt` asks for the documents of two changes: subwaves (stage 9), decided by the user on 2026-12-22, and a
configuration error where another plugin gives pytest-xdist a scheduler of its own in a run with waves, decided on 2026-12-29. These
trials show what the rules of the block do. They ran on the code of 0.3.0 (8655840) with a prototype for each change. The prototypes
were written to try the design. They have had no review and no mutation check, and are not meant for `src/`.

## How to run them again

    git clone https://github.com/fixizer/pytest-waves && cd pytest-waves && git checkout 8655840
    git apply <this folder>/subwaves/prototype.patch      # or scheduler/prototype.patch, or both
    cd <this folder>/subwaves && python e9_policy.py PYTHON SRC

PYTHON is the interpreter of an environment that has pytest-waves and pytest-xdist, and for `e11_ends.py` pytest-rerunfailures as well. SRC
is the `src` directory of the clone. It goes first on the path, so the code comes from there, and each script stops if it does not, or if
pytest does not load the plugin. The projects go to `work/`, or to the directory that TRIALS_WORK names; `e13_forms.py` makes its own in the
temporary directory of the system. No script takes a minute.

## Subwaves (`subwaves/`)

`latest` is Python 3.15.2 (e11: 3.14.11) with pytest 9.2.0 and pytest-xdist 3.9.0, `lowest` is 3.11.15, 9.0.0 and 3.8.0. But for the line
with the versions, the two records of each script are the same.

| Script | What it tries | Result |
| --- | --- | --- |
| `e9_policy.py` | Thirteen cases of the policy and of selections, fifteen configuration errors, a comma after the last subwave; in one process and with `-n 3` | The same outcomes, reasons and `report.waves` in both modes, as the block says; with `-n 3` every test of a step had ended before the next step began |
| `e10_files.py` | The form from six kinds of configuration file, as one string in `[tool.pytest.ini_options]`, over several lines from TOML and ini, and with `-o`; one process and `-n 2` | The same run from all ten |
| `e11_ends.py` | A test that pytest-rerunfailures runs again, `-x`, `--maxfail=2`, the crash of a worker, a plugin that starts a later subwave first | A failure that is taken back blocks nothing; the others end as with waves, and the error for the order names the subwaves |
| `e12_groups.py` | A module and a name over several subwaves, the stop of a group, whole-group selection, two tests with one node id, a plugin that collects and runs one file after another, Ctrl-C | A group in each subwave; each rule goes by the subwave; the policy holds level by level also file by file |
| `e13_forms.py` | 44 ways to write an entry, from TOML and from ini | As the block says |

All 2,450 tests of 0.3.0 passed with the prototype in `src/` (Python 3.15.2, pytest 9.2.0, pytest-xdist 3.9.0; `all-tests.txt`).

Not tried: Windows.

## Another plugin's scheduler (`scheduler/`)

`python trials.py PYTHON SRC` puts `standin.py` into the run, once for each way in which a plugin can give a scheduler or look at one, and
then with other options and projects. The records are of pytest-xdist 3.9.0 (`latest`), 3.8.0 and its development version of that day
(3.9.1.dev21), each with Python 3.15.2 and pytest 9.2.0, and of the lowest versions. But for the line with the versions, the four are
the same. `records/0.3.0.txt` has the same runs with the code of 0.3.0 itself, without the prototype.

* A plugin whose scheduler is in use ends the run with the error, before any test and with exit code 4: a plain hook that is asked before
  that of pytest-waves, a `tryfirst` one, a wrapper, and a `tryfirst` wrapper registered later than pytest-waves.
* Nothing changes where the plugin only looks, gives none, is asked after pytest-waves, or hands everything on to the scheduler of
  pytest-waves; nor with `--no-waves`, with `--waves-plan`, without `-n`, or in a project without waves.
* The error comes before that for a wave which is not declared and before the stop for collection errors. With `-x` and a collection error
  pytest-xdist ends the run first, and nothing is said of the scheduler. So it does where a worker goes down before a test list has come.
* Where a worker goes down after the test list of the other one has come, 0.3.0 passes without a test (exit code 0, "no tests ran"). With the
  prototype it is the error.
* Not noticed: a scheduler that hands the workers on to that of pytest-waves and hands out the tests itself. The run fails all the same,
  with an internal error. No plugin is known that does so.

`wrapper_order.py` shows with pluggy why the rule does not rest on a wrapper of pytest-waves around the hook: a `tryfirst` wrapper of a
plugin that is registered later stands outside of it, and what that one gives it never sees.

`records/plugins.txt` has the real plugins, with Python 3.14.11, pytest 9.2.0 and pytest-xdist 3.9.0, and pytest-threadlanes with 3.8.0
(`python trials.py PYTHON SRC "-n 2 --timing-cpus 2" ...`). pytest-timing 0.4.0 and pytest-xdist-load-testing 0.2.4 end with the error where
they distribute the tests, and pass otherwise; pytest-rerunfailures 16.7, which only reads the scheduler, is left alone. pytest-threadlanes
0.2.0 with `--lanes` and `-n` ends with the internal error that it has with 0.3.0. With `--lanes` alone it takes the place of pytest-xdist and
ends with the new error in place of an internal one; no scheduler of pytest-xdist is there to name then, and the text names none.

With both prototypes in `src/`, 2,446 of the 2,450 tests of 0.3.0 passed on the lowest versions (`all-tests.txt`). The other four give a run
with waves another scheduler on purpose, to reach a worker that leaves out a test. The block names them and says what becomes of each.