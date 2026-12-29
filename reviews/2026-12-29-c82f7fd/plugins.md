# The plugins that give pytest-xdist a scheduler of their own, and other claims of this kind

It belongs to `blocks/c82f7fd-documents.txt`. Linux 6.18; Python 3.15.2, pytest 9.2.0 and pytest-xdist 3.9.0 where nothing else is said. "0.2.1" is that of pytest-waves; the
code of d5ae790 is that of c82f7fd.

## 1. Plugins

Found with the search of code on GitHub (`pytest_xdist_make_scheduler` with other words) and on PyPI. Each was read.

| Plugin | How it gives the scheduler | With waves |
|---|---|---|
| pytest-timing 0.4.0 | `tryfirst`; with `--timing-cpus`, `--timing-memory`, or `--timing-schedule` once the file that it names holds a recorded run, or with the settings or the environment variables of these names; where the distribution is `load` or `worksteal` | fails (below) |
| pytest-xdist-load-testing 0.2.4 | `tryfirst`; with `--load-test` | fails: "2 errors" with exit code 3 or 1 on 0.2.1, and on d5ae790 "2 errors" with 3 or "4 errors" with 1 (found by the implementer) |
| pytest-threadlanes 0.2.0 | a wrapper, which puts its own around the one that it gets; with `--lanes` | an internal error before any test, exit code 3, with 0.2.1 as well (below) |
| pytest-smartpar (on GitHub, not on PyPI) | `tryfirst`; in some of its modes | not tried |
| athena-plugin (on GitHub, not on PyPI) | plain, registered in a `tryfirst` `pytest_configure`; with `--adaptive-split` | pytest-waves is asked first |
| pytest-smoke 0.12.0 | plain, registered in a `tryfirst` `pytest_configure` | pytest-waves is asked first |
| pytest-balance 0.1.0, pytest-xstress 1.0.1 | plain, in the module of the plugin | pytest-waves is asked first |
| pytest-persistence 0.1.12 | `trylast` | pytest-waves is asked first |
| pytest-boorst 0.1.6 | none where another plugin has the hook | pytest-waves distributes the tests |

pytest-timing with `-n 2`:

| | 0.2.1 | d5ae790 |
|---|---|---|
| 18 tests in three waves, all of which pass, `--timing-cpus 2` | 16 errors, two tests neither run nor reported, exit code 1 | 18 errors, exit code 1 |
| the same with `--timing-memory 1g`, or `--timing-schedule` with a file of an earlier run | 16 errors | 18 errors |
| the same with `--no-waves`, with each of the three; with `--timing` alone; with a schedule file that is not there; with `--dist loadfile --timing-cpus 2` | 18 passed, where it was tried | 18 passed |
| the same with `--dist worksteal --timing-cpus 2`, with the setting `timing_cpus`, with `PYTEST_TIMING_CPUS` or `PYTEST_TIMING_SCHEDULE` | not tried | 18 errors |
| two tests in two waves, the second of which fails, `--timing-cpus 2` or `--timing-memory 1g` | "no tests ran", exit code 0 | 2 errors, exit code 1 |
| the same with `--timing-cpus 2 --no-waves` | 1 failed, 1 passed | |

The error reads "wave 'setup' has no verdict, so the test was not run (pytest-waves malfunction)", and for the last test of a worker "worker gw0 did not run test_a.py::test_a: it did
not find the verdict for wave 'a' in ...".

pytest-threadlanes with `-n 2 --lanes 2` and `-p no:warnings`, or with `-X context_aware_warnings=1` of Python, without which it does not start here: "AttributeError: 'WaveScheduling' object has no attribute 'numnodes'". With
pytest-xdist 3.8.0 and `--no-waves` 18 passed; with 3.9.0 the plugin itself refuses to start. With `--lanes 2` alone it asks for the scheduler in one process: an AssertionError in
`src/pytest_waves/scheduler.py`, exit code 3 (3.8.0); with `--no-waves` 18 passed.

## 2. When a plain hook is asked before that of pytest-waves

Stand-ins that register an object with a plain `pytest_xdist_make_scheduler`, a project of six tests, `-n 2`, d5ae790:

| Registered in | |
|---|---|
| a plain `pytest_configure` of a plugin given with `-p`, pytest-waves by its entry point, or the two with `-p` in this order | 6 errors (0.2.1: 4, and two tests neither run nor reported) |
| the same, with the two `-p` the other way round | 6 passed |
| a `tryfirst` `pytest_configure` of a plugin given with `-p` | 6 passed |
| a `trylast` `pytest_configure` of a conftest | 6 errors |
| `pytest_sessionstart` of a conftest | 6 errors |

Two projects have a plugin of their own of the first kind, given with `-p`: `tools/verification_plugin.py` of quivers and `scripts/pr_data_shards.py` of LSMS_Library. By their source.

## 3. Other claims of this kind

* pytest-zebrunner 1.6.2 takes tests out in `pytest_collection_finish`: `session.items = self.service.filter_test_items(session.items)`, where the settings name an earlier run and its server
  names tests of it to run again. By its source.
* That no plugin makes the crash of a worker no failure without asking for the test to be run again holds for the 16 files of 15 repositories found with `pytest_handlecrashitem`: the only one
  that changes the outcome of that report is pytest-rerunfailures, which asks for a rerun.
* That a plugin that ends a run early by shutting down all its workers is known only in pytest-xdist-load-testing (item 4, line 73) holds for what the same search found.
* Several plugins end the process in `pytest_unconfigure` on purpose, with `os._exit` and the exit code of pytest, as `amd_ci_fast_exit.py` of the CI of vLLM. With pytest-xdist a worker
  has told all its results by then.
