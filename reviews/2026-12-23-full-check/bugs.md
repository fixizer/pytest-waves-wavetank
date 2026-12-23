# The four bugs of the unchanged code (322bc21)

Found while the review verified the gaps (`gaps.md`): a rule that no test checks may hide a bug. The reviewer
reproduced each by hand with Python 3.15.2, pytest 9.2.0 and pytest-xdist 3.9.0. `bug-tests/` holds the
reproductions as tests, which fail on 322bc21; `bugs-as-found.json` holds the finders' full notes.

## B1. A failed subtest of an attempt that is run again counts, and a stopping group then skips the test's own rerun

In 0.2.0 and 0.2.1 (from PyPI) as well; its second form since 0.1.0. With pytest-rerunfailures 16.7.

```ini
[pytest]
waves = a
waves_default = a
```
```python
import pytest
pytestmark = pytest.mark.wave_group(by="module", stop_on_failure=True)
def test_1(subtests):
    with subtests.test("one"):
        assert False
```

| Command | 322bc21 | By the rule |
|---|---|---|
| `pytest --reruns 1`, also with `-n 2` | "1 skipped, 1 rerun", exit code 0; the skip reason: "group 'test_a.py' is stopped: test_a.py::test_1 failed" | the test runs again, fails, and is reported as failed; exit code 1 |
| `pytest --reruns 1 --no-waves` | "2 failed, 1 rerun", exit code 1 | the same |

Second form, without `stop_on_failure`: `waves = a b`, a test of wave a whose subtest fails the first time and passes
on the rerun, and a test of wave b. 322bc21 skips wave b as blocked by wave a, with exit code 0; by the rule wave b runs.

Cause: pytest logs the report of a failed subtest at once, as a failed report with the test's node id. pytest-waves
takes it as a failure of the test (`_Run.pytest_runtest_logreport`, `WaveState.add_report`, and in a parallel run the
scheduler) before pytest-rerunfailures decides to run the test again; the report of the attempt that is run again
then comes with the outcome "rerun". The rule is in the concept document (line 152: "those whose final outcome is
failed or error").

## B2. A collector that fails without a text ends the run with an internal error

New with `no_partial_selection` (unreleased). `_Collection.children` takes the last line of `str(report.longrepr)`,
and an empty or blank text has none: `IndexError`, INTERNALERROR, exit code 3, where the rule gives a configuration
error that names the collector, exit code 4 (README line 62; architecture line 38). With `-n 2` pytest-xdist adds a
`KeyError` that hides the cause.

```python
# conftest.py
import pytest
def pytest_generate_tests(metafunc):
    if metafunc.cls is not None:
        pytest.fail(pytrace=False)
```
```python
# test_m.py, with waves = a and waves_default = a; run: pytest test_m.py::test_a
import pytest
pytestmark = pytest.mark.wave_group(by="module", no_partial_selection=True)
def test_a(): pass
class TestC:
    def test_c(self): pass
```

The same with a blank message, with a collector that raises `CollectError("")`, and with `--waves-plan`.

## B3. A partial selection passes where a plugin makes a collector inside a class

New with `no_partial_selection` (unreleased). A test below a collector that is no class, inside a class, is in the
group of the class (`_group`: the nearest `pytest.Class` above it), but the check looks only at the tests that are
children of the class (`_not_selected`).

A class `TestK` with `wave_group(by="class", no_partial_selection=True)`, a method `test_1` and a `describe_block`
with a test `it_works` (pytest-describe 3.2.0, or a conftest that makes such a collector):

| Command | 322bc21 | By the rule |
|---|---|---|
| `--waves-plan` | both tests in "group test_m.py::TestK (no partial selection)" | the same |
| `-k test_1`, or the node id of `test_1`, also with `-n 2`, also through `--lf` | "1 passed", exit code 0 | the configuration error of a partial selection, exit code 4 |
| `-k it_works` | the error, exit code 4 | the same |

Further faces, all exit code 0 at 322bc21: the keyword only in the block, with two tests in it, one selected; a test
in the block that disagrees on the keyword, or has an undeclared wave, while only `test_1` is selected (a whole run
reports both); a class that holds blocks only. (By the user's decision of 2026-12-23 the first of these becomes a
configuration error: the keyword on such a collector, or on a test below one, belongs on the class.) Architecture line 38 and open item 21 rest on "its tests are directly
in its class", a missed condition.

## B4. A `::` in the name of a directory cuts the key of a module or file group

Since 0.1.0; a rare set-up (not possible on Windows, and pytest cannot take such a path as an argument). `_group`
takes the key of a module or file group as the node id up to its first `::`, so `api::v1/test_a.py` and
`api::v1/test_b.py` are both the group "api". Seen at 322bc21: a failure in one module with `stop_on_failure=True`
skips the tests of the other; two modules of which one stops give a false "must agree" configuration error; a partial
selection passes; two YAML files below such a directory are one file group; and the advice of the partial-selection
error (`_argument`) repeats a part of the path. By the rule each module is its own group, with the module's node id
as its key (README lines 59 and 83).
