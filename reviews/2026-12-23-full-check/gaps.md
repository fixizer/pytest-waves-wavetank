# The 55 gaps

Each is a change of `src/` at 322bc21 that breaks a rule of the documents and that all 592 tests pass (53 with the suite at `-n 4`, variant-A and variant-F one by one; a third change of `variants.txt`, the scheduler not installed for `--dist loadgroup`, survives as well and breaks the rule of variant-F). `gap-tests/` holds a test for each that passes on the unchanged code and fails with the change. The severity is the reviewer's: what a user would lose if the rule broke unnoticed.

| Gap | Severity | Module | The rule that the change breaks | Covered together with |
|---|---|---|---|---|
| classify-1-2 | high | classify.py | only the markers written on the test itself make the run one to classify, not those of its class or module |  |
| classify-1-3 | high | classify.py | a run whose tests have "wave" or "wave_group" among their keywords is classified, also when that is the name of a directory, a class or a parametrized case |  |
| classify-1-8 | high | classify.py | class key made from the qualified name of the Python class, so a nested class inherited by two classes is one group | classify-1-7 |
| classify-2-1 | high | classify.py | whole-group selection: the tests of the last class that is checked replace those found before, of the module and of other classes | classify-2-2, if one case with a second module is added |
| classify-2-2 | high | classify.py | whole-group selection: only the tests of the last module that is checked are looked at | classify-2-1 (the same rule for classes; one test parametrized over two modules and two classes, partial one first, would cover both) |
| classify-2-4 | high | classify.py | whole-group selection: a package above the module taken for the module, so the keyword is refused in every module of a package |  |
| classify-2-7 | high | classify.py | whole-group selection: the first class directly in the module decides whether the module is checked |  |
| plugin-1-1 | high | plugin.py | worker restart limit not set when the user gives --max-worker-restart |  |
| plugin-1-2 | high | plugin.py | worker restart limit set also when turned off (--no-waves) | plugin-2-2, variant-A, and the parallel half of plugin-2-1 |
| plugin-2-4 | high | plugin.py | whole-group selection: a collector other than a class that fails to collect for the check ignored |  |
| plugin-2-6 | high | state.py | failure of a test with an xfail marker never counts, also when the test is reported as failed (strict, raises=, --runxfail) |  |
| plugin-2-7 | high | plugin.py | stop of a group: a report that a rerun plugin marks "rerun" taken for a failure of the group |  |
| plugin-3-2 | high | plugin.py | no error for a worker that goes down after every test has finished |  |
| plugin-3-3 | high | plugin.py | no error for a worker that goes down before it has told the controller that it started (a worker the scheduler does not know) | plugin-3-1 |
| readme-7 | high | plugin.py | no error for a worker that crashes before every worker has sent its test list (during collection) | scheduler-5, plugin-3-1, plugin-3-3 |
| readme-8 | high | classify.py | xdist_group marker taken as the group name of a test without a wave_group marker |  |
| scheduler-1 | high | scheduler.py | only the second worker's test list compared with the first, not those of the workers after it |  |
| scheduler-5 | high | plugin.py | no error for a worker that goes down before the tests are handed out or after the last test has finished | readme-7, plugin-3-1, plugin-3-2, plugin-3-3 |
| scheduler-7 | high | state.py | xfail test that passes counts as a failure |  |
| scheduler-8 | high | state.py | failure that a plugin reruns counts, although the test passes on its rerun |  |
| variant-A | high | plugin.py | worker that went down in a run that pytest-waves does not distribute gets an extra error (entry 144 without its crash) | plugin-1-2, plugin-2-2 |
| variant-F | high | plugin.py | scheduler installed only for --dist load and each |  |
| classify-1-1 | medium | classify.py | whole-group selection: a disagreement on no_partial_selection counts only in a group that has a selected test |  |
| classify-1-4 | medium | classify.py | an undeclared wave in waves_default accepted when every selected test has a wave marker |  |
| classify-1-5 | medium | classify.py | wave_group(by=None) accepted as the default grouping by module |  |
| classify-1-7 | medium | classify.py | function key made from the qualified name of the Python function, so a test method inherited by two classes is one group | classify-1-8 (one test of 'the group is the node as collected, not the Python object behind it', parametrized by by="function" and by="class", would cover both) |
| classify-2-10 | medium | classify.py | whole-group selection: no_partial_selection=None accepted as if the keyword were not given | classify-2-9 |
| classify-2-3 | medium | classify.py | whole-group selection: the place of the keyword checked only for by="module", not for by="class" outside a class |  |
| classify-2-5 | medium | classify.py | function key made from the __name__ of the function object, so decorated functions form one group |  |
| classify-2-6 | medium | classify.py | whole-group selection: only the functions directly in a class are its tests, not the items of another plugin |  |
| classify-2-9 | medium | classify.py | stop_on_failure=None accepted as if the keyword were not given | classify-2-10 |
| plugin-1-3 | medium | plugin.py | distribution turned off for the plan only for --dist load | plugin-1-9 |
| plugin-1-5 | medium | plugin.py | plan and stop for collection errors made after other run loop hooks (runtestloop without tryfirst) |  |
| plugin-1-7 | medium | plugin.py | whole-group selection: not checked after any collection error under --maxfail, also below its limit |  |
| plugin-1-8 | medium | plugin.py | collection errors: a run that collected no test is not stopped | plugin-3-8 (only if this test ran with -q) |
| plugin-2-1 | medium | plugin.py | attribute put on every report of a run that pytest-waves leaves alone, with the value None | plugin-2-2 |
| plugin-2-8 | medium | plugin.py | blocked or stopped test that has a skip marker of its own left to that marker |  |
| plugin-3-1 | medium | plugin.py | no error for a worker that goes down while it collects (the crash item asked for only once there is a classification) | plugin-3-3 |
| plugin-3-7 | medium | plugin.py | plan and its notices not printed with -q |  |
| plugin-3-8 | medium | plugin.py | collection errors: with -q, no line says why pytest-waves stops the run | plugin-1-8 (one test would cover both if that test ran with -q) |
| plugin-3-9 | medium | plugin.py | plan does not say that a class group allows no partial selection |  |
| readme-10 | medium | plugin.py | plan with -q leaves out the tests of the groups | plugin-3-7 |
| scheduler-2 | medium | scheduler.py | scheduler notes the stop of a group only after a failure of the call, not of setup or teardown |  |
| scheduler-3 | medium | scheduler.py | crash item looked up among the stops of the groups of the same kind and key in any wave |  |
| scheduler-4 | medium | state.py | error in a blocked wave takes over the cause of the block (failure of the previous wave looked at before its block) | scheduler-9 |
| classify-1-6 | low | classify.py | function key cut from the node id at the first "[", so the functions below a directory with a "[" in its name are one group |  |
| classify-2-8 | low | classify.py | whole-group selection: what asks in a class compared with the wave of the selected test |  |
| plugin-1-4 | low | plugin.py | worker does not put its tests in order (the ordering only in a sequential run) |  |
| plugin-1-6 | low | plugin.py | notice in place of the plan given despite collection errors when turned off or left alone |  |
| plugin-1-9 | low | plugin.py | distribution turned off for the plan only when -n is given | plugin-1-3 |
| plugin-2-2 | low | plugin.py | attribute put on the report of a worker crash in a run that pytest-waves does not distribute, with the value None | plugin-2-1, variant-A, plugin-1-2 |
| plugin-2-3 | low | plugin.py | skip of a blocked test reported at the location of the test, so -rs prints one line for each blocked test |  |
| plugin-2-5 | low | plugin.py | whole-group selection: the tests of a collector collected for the check passed to pytest_itemcollected |  |
| scheduler-6 | low | scheduler.py | barrier passed without a verdict while the run is ending, so a parked test gets its next item |  |
| scheduler-9 | low | state.py | block by a wave whose name is empty does not reach the waves after the next (cause tested for truth, not for None) | scheduler-4 |

## classify-1-2: only the markers written on the test itself make the run one to classify, not those of its class or module

* Severity: high. gap. Test: `gap-tests/test_gap_classify_1_2.py`.
* Rule: "pytest-waves leaves a run alone if the configuration contains none of its settings and none of the selected tests is assigned a wave or a group." (docs/design/pytest-waves-concept.md:109); also "If all three settings are empty and no selected test has a `wave` or `wave_group` marker, pytest-waves leaves the run alone" (docs/design/pytest-waves-architecture.md:29). README.md:28 shows the module's pytestmark as the usual way to assign: `pytestmark = pytest.mark.wave("install")  # every test in this module`.
* Runs: Unchanged code, no settings: exit code 4 with the marker in a module's pytestmark (single or list), on a class, in a class's pytestmark above a nested class, on a base class, on a pytest.param, on a unittest class, in a module read by --doctest-modules and on a directory collector; four of these were also tried with -n 2, with the same exit code 4. Changed copy: the module, class, nested-class and base-class cases give exit code 0 and '1 passed', so the waves are silently not applied; only the pytest.param case is still an error. The test passed on the unchanged copy and failed on the changed one in 4 of 4 runs (3 with pytest-xdist 3.9.0, 1 with 3.9.1.dev9), each time with ret OK where USAGE_ERROR is the rule.
* Note: Open item 5 (pytest-waves-architecture-open-items.md:70) accepts as a known cost only runs in which no selected test has a marker, so it does not cover this. In the project the cases fit as entries of UNDECLARED_WAVE and NO_WAVE in tests/test_configuration.py (those two tables have a marker only as a decorator on the test function). It is the same function as classify-1-3, but no single case catches both: this one must be an error, that one must not.

`src/pytest_waves/classify.py`, taken out:

```python
    return item.get_closest_marker("wave") is not None or item.get_closest_marker("wave_group") is not None
```

put in:

```python
    return any(mark.name in ("wave", "wave_group") for mark in item.own_markers)
```

## classify-1-3: a run whose tests have "wave" or "wave_group" among their keywords is classified, also when that is the name of a directory, a class or a parametrized case

* Severity: high. gap. Test: `gap-tests/test_gap_classify_1_3.py`.
* Rule: "pytest-waves does nothing in a project that uses none of its settings and markers. No option is needed there." (README.md:68)
* Runs: Unchanged code, no settings: tests in directories named wave/ and wave_group/, a case with the id "wave", a fixture parameter "wave_group" and a function with an attribute `wave` all pass sequentially and with -n 2, and --waves-plan says 'no plan: this run uses none of the pytest-waves settings and markers'. Changed copy: every one of them ends with exit code 4, 'the test has no wave marker and waves_default is not set'. The test passed on the unchanged copy and failed on the changed one in 4 of 4 runs (3 with pytest-xdist 3.9.0, 1 with 3.9.1.dev9).
* Note: The change would give a false error in a project that only has pytest-waves installed. The test has three faces (directory, parametrized case, attribute of the function), in both modes, and also asserts that no report has the attribute waves.

`src/pytest_waves/classify.py`, taken out:

```python
    return item.get_closest_marker("wave") is not None or item.get_closest_marker("wave_group") is not None
```

put in:

```python
    return "wave" in item.keywords or "wave_group" in item.keywords
```

## classify-1-8: class key made from the qualified name of the Python class, so a nested class inherited by two classes is one group

* Severity: high. gap. Test: `gap-tests/test_gap_classify_1_8.py`.
* Rule: README.md:59 "With `by="class"`, functions outside a class are grouped by module, and the tests of a nested class are grouped by the class that directly contains them."; README.md:83 "The key is the node id of the module or the class, ..."
* Runs: The unchanged copy gives TestPg::TestInner and TestSqlite::TestInner (nested class inherited from Base) as two groups, and a failure in the first stops only the first, sequentially and with -n 2. In the changed copy both are 'test_m.py::Base::TestInner', and with stop_on_failure=True a failure in TestPg skips the tests of TestSqlite (1 failed, 3 skipped instead of 1 failed, 1 skipped, 2 passed).
* Note: High because tests of another class are skipped wrongly. The change also merges top-level classes made by one factory function (TestPg = make(); TestSqlite = make()), which is the second case of the test. In the unchanged code no_partial_selection also works for each inherited nested class on its own: a partial TestPg::TestInner is an error, a whole TestSqlite::TestInner passes. The test has 4 cases and ran 3 times plus once with the development version of xdist: 4 passed on plain, 4 failed on changed each time. On the changed copy it fails at the plan assertion, which comes first; the assertions on the stop and on report.waves come after it. A known neighbour that another reviewer already wrote up (gapsuite/plugin-1-7/test_bug_class_block.py): a test in a plugin's collector inside a class is in the class's group but is not seen by the whole-group check.

`src/pytest_waves/classify.py`, taken out:

```python
        cls = item.getparent(pytest.Class)
        if cls is not None:
            return "class", cls.nodeid
```

put in:

```python
        cls = getattr(item, "cls", None)
        if cls is not None:
            return "class", "::".join([item.nodeid.split("::", 1)[0], *cls.__qualname__.split(".")])
```

## classify-2-1: whole-group selection: the tests of the last class that is checked replace those found before, of the module and of other classes

* Severity: high. real bug in the unchanged code. Test: `gap-tests/test_gap_classify_2_1.py`.
* Rule: README.md:43: "`no_partial_selection=True` (the default is `False`) means that a group may be selected only whole: a run that selects some but not all of its tests, whatever selects them (`-k`, `-m`, node ids, `--lf`, `--sw`, or a plugin that divides the tests among jobs, such as pytest-split), stops with a configuration error that names the group and tests left out, and how to run the whole group."
* Runs: The survivor is a real gap: part of the module's group, or of the first of two classes, beside a class selected whole ends the unchanged run with the error (exit 4) and passes with the change (exit 0), in both modes. Separately, the unchanged code lets a partial selection pass when a plugin makes a collector inside the class: --waves-plan lists TestK::test_1 and TestK::describe_block::it_works in one group '(no partial selection)', yet `-k test_1` and the node id of test_1 give '1 passed', exit 0. Seen with pytest-describe 3.2.0 itself and with a small conftest, sequentially and with -n 2.
* Note: TWO RESULTS. (1) Gap, severity high: 6 pass on plain; 4 fail on the changed copy, the other 2 ('part of the last class') are the control; 3 runs plus 1 with the development version of pytest-xdist. The last of the 3 runs overlapped with the development-version runs because it had moved to the background; its results are the same. (2) BUG, a partial selection passes silently; high in effect, rare set-up (a plugin that makes a collector inside a class). Place: src/pytest_waves/classify.py, _not_selected: `in_class = [child for child in collection.children(cls) if isinstance(child, pytest.Item)]` reads only tests directly in the class, while _group puts every test below it with no nearer class into the class's group (item.getparent(pytest.Class)). Smallest case: class TestK with wave_group(by="class", no_partial_selection=True), `def test_1(self)` and `def describe_block(): def it_works(): pass`. Two more faces, both exit 0: with the keyword only on the block and two tests in it, `-k it_works` runs one of them; and a test in the block that overrides the marker without the keyword is a disagreement in a whole run (exit 4) but not under `-k test_1`. The other direction, `-k it_works` with the keyword on the class, gives the error. It is not a recorded limit: architecture.md:38 and open items:388 rest on the premise that a group by class has its tests directly in its class, which is a missed condition; decision 16 treated plugin collectors only for groups keyed by the module. README.md:62 and decisions 13 and 14 say 'directly in the class', so a fix or an accepted limit needs the user's decision. Reproduction, fails on the unchanged code in both modes: $SP/chk/gapsuite/plugin-1-7/test_bug_class_block.py. unittest.TestCase classes were tried and follow the rule.

`src/pytest_waves/classify.py`, taken out:

```python
            tests += in_class
```

put in:

```python
            tests = in_class
```

## classify-2-2: whole-group selection: only the tests of the last module that is checked are looked at

* Severity: high. real bug in the unchanged code. Test: `gap-tests/test_gap_classify_2_2.py`.
* Rule: README.md:43 "`no_partial_selection=True` (the default is `False`) means that a group may be selected only whole: a run that selects some but not all of its tests, whatever selects them (...), stops with a configuration error that names the group and tests left out, and how to run the whole group."; docs/design/pytest-waves-architecture.md:40 "For each group that allows no partial selection and has a selected test, the tests of the group that are not selected make a configuration error ..."; for the bug also README.md:59 "Without `wave_group`, tests are grouped by module." and README.md:83 "The key is the node id of the module or the class"
* Runs: The survivor is a real gap: `pytest test_m.py::test_a test_n.py`, both modules asking, ends with the error (exit code 4) on the unchanged copy and passes on the changed one, sequentially and with -n 2. Separately, the unchanged code breaks the rule when a directory name holds "::": with a::b/test_m.py and a::b/test_n.py both asking, `-k test_a` gave '2 passed, 4 deselected'. With stop_on_failure=True in one module only, a plain run of two such modules ends with a false configuration error, 'are in one group, 'a' of wave 'main' ... must agree on it'.
* Note: TWO RESULTS. (1) GAP, high: the test above, 6 cases (partial module first, partial module last, -k; both ways of running), 3 runs plus one with the development version of xdist: 6 passed on plain, 4 failed and 2 passed on changed each time. The two that pass are 'partial one last', which the change does not break. Without "::" in a path the unchanged code was right in all 14 selections tried over 2 to 3 modules, another wave, and groups by class, each sequentially and with -n 2. (2) BUG IN THE UNCHANGED CODE, independent of the survivor, rare input, low likelihood: classify.py:210 takes the key of a module group as item.nodeid.split("::", 1)[0]. A directory below the root directory whose name holds "::" (allowed on Linux and macOS; pytest collects it, but cannot take it as an argument) cuts the key inside the path. All modules below it, and below other directories with the same beginning (a::b and a::c), become one group 'a'. Consequences seen by running: wrong plan and key; a false configuration error about stop_on_failure between two unrelated modules, also with -n 2; partial selections pass silently, because Collection.modules('a') finds no module. The comment at classify.py:198-199 gives this very reason for not splitting the node id for class and function keys. No document records it as a limit; the mentions of "::" are about names and parametrized ids. The reproduction fails on the unchanged code, 6 of 6 cases in 3 runs: $SP/chk/gapsuite/classify-1-7/test_bug_colons_in_a_directory.py. In a trial, the outermost module collector's own node id as the key (_module(item).nodeid) removed the false error, the wrong plan and the silent pass. _argument (classify.py:379, group.key.partition("::")) then also needs a change, since its hint read 'pytest a::b/test_m.py::b/test_m.py'. The key of a file group is made by the same split; I did not run that case.

`src/pytest_waves/classify.py`, taken out:

```python
            for module in modules:
                tests += _tests(module, collection)
```

put in:

```python
            tests = [test for module in modules for test in _tests(module, collection)]
```

## classify-2-4: whole-group selection: a package above the module taken for the module, so the keyword is refused in every module of a package

* Severity: high. gap. Test: `gap-tests/test_gap_classify_2_4.py`.
* Rule: README.md:43 "for a group keyed by the module, write it in the module's `pytestmark` or on a test function or a class directly in the module"; docs/design/pytest-waves-architecture-open-items.md:409 "the node that holds its closest `wave_group` marker with the keyword must be the module collector of the file (a `pytest.Module` with no `pytest.Module` above it ...), a test directly under it, or a `pytest.Class` directly under it."
* Runs: With pkg/__init__.py beside pkg/test_m.py, the unchanged copy accepts the keyword in every allowed place and reports a partial selection with the right path, sequentially and with -n 2. The changed copy ends even a whole run with the error of the place, exit code 4 ('... not on pkg/test_m.py').
* Note: High because it is a false error in a very common layout: any test directory with an __init__.py could not use the keyword for a group keyed by the module at all. The unchanged code was also right for nested packages, --doctest-modules in a package, --pyargs, tests in __init__.py itself (python_files=*.py), a package outside the root directory, and a marker that a hook adds to the Package node (refused, as the rule says; the changed copy accepts it). The test has 8 cases (pytestmark by module, pytestmark by class, on functions, on a class; both ways of running), each with a whole run and a partial one. 3 runs plus one with the development version of xdist: 8 passed on plain, 8 failed on changed each time, on the assertion that the whole run passes.

`src/pytest_waves/classify.py`, taken out:

```python
    return next(node for node in item.listchain() if isinstance(node, pytest.Module))
```

put in:

```python
    return next(node for node in item.listchain() if isinstance(node, (pytest.Module, pytest.Package)))
```

## classify-2-7: whole-group selection: the first class directly in the module decides whether the module is checked

* Severity: high. gap. Test: `gap-tests/test_gap_classify_2_7.py`.
* Rule: README.md:62: "Only the selected tests count, except where a selected test is grouped by its module and a `wave_group` marker that groups tests by the module, in the module's `pytestmark` or on a test function or a class directly in the module, has `no_partial_selection=True`, whatever its wave, or where ...: there all tests of the module, or all tests directly in the class, count as well"
* Runs: With test_top, then a class that does not ask (no marker, by="module" without the keyword, or the keyword by="class"), then a class or function that asks, the unchanged copy ends `test_m.py::test_top` and `-k test_top` with the disagreement error, sequentially and with -n 2. The changed copy passes with exit code 0 in all 12 cases.
* Note: Run 3 times with pytest-xdist 3.9.0 and once with 3.9.1.dev9, same result each time. No plugin is needed: an ordinary module with two classes is enough for the check to be skipped, so a step could be run alone unnoticed. Neighbours tried on the unchanged copy, all as the rule says: a unittest.TestCase that asks after two plain classes, a class that inherits the marker from its base after a class with __init__, a selected test in a nested class, only the asking class or only the asking function selected (partial selection), and a selected test by="class" (module not checked).

`src/pytest_waves/classify.py`, taken out:

```python
            if _asks(child, ("module",)):
                return True
```

put in:

```python
            return _asks(child, ("module",))
```

## plugin-1-1: worker restart limit not set when the user gives --max-worker-restart

* Severity: high. gap. Test: `gap-tests/test_gap_plugin_1_1.py`.
* Rule: README.md:76: "A worker crash ends the run. The running test is reported as failed and not run again, also with a plugin that reruns failed tests, such as pytest-rerunfailures; an error is reported for the worker if no test was running. No later wave starts, even after a `waves_continue_on_failure` wave." The option itself is only in docs/design/pytest-waves-architecture-open-items.md:83: "`--max-worker-restart` (2026-12-03, after the review of stage 5): it has no effect when `waves` is declared, because the limit is then 0 (concept §5.5). No error or warning is issued."
* Runs: Unchanged code: with --max-worker-restart=2 no third worker starts, wave b does not start and the exit code is 1, both when a test was running and when none was. Changed code: gw2 starts. With no test running, wave b then runs after the crash ("3 passed, 1 error"); with a test running, the run stops with the false line "a test that failed to collect has no known wave" and exit code 2. The test gave the same verdicts in 4 rounds with pytest-xdist 3.9.0, 1 with the development version and 1 with 3.8.0.
* Note: No accepted limit or rejected alternative allows the changed behaviour. The unchanged code also held in single runs with the values 0 and 3, the option in addopts, -n 1, a crash during collection, a parked worker, and the development version. The test orders events with a file that a controller plugin makes in pytest_testnodedown, with no fixed sleeps. In one of the 6 rounds a run of the changed copy reached the 20-second limit of conftest on the loaded machine; the test still failed on the assertion about the workers. I did not check whether that run was slow or hung.

`src/pytest_waves/plugin.py`, taken out:

```python
            if config.getini("waves"):
```

put in:

```python
            if config.getini("waves") and config.getoption("maxworkerrestart", None) is None:
```

## plugin-1-2: worker restart limit set also when turned off (--no-waves)

* Severity: high. gap. Test: `gap-tests/test_gap_plugin_1_2.py`.
* Rule: README.md:69: "In a project that uses it, `--no-waves` turns it off. Markers and settings stay registered; ordering, distribution, blocking, stopping, `report.waves` and configuration errors are off." Also docs/design/pytest-waves-concept.md:328: "When it is turned off, pytest-waves does not intervene in the order or the distribution of tests and leaves them to pytest's usual behavior."
* Runs: Unchanged code: with --no-waves in a project that declares waves, pytest-xdist replaces the crashed worker and the remaining tests run (-n 1: 1 failed, 3 passed). Changed code: "worker gw0 crashed and worker restarting disabled", 1 failed, and the other three tests never run. The test gave the same verdicts in 4 rounds with pytest-xdist 3.9.0, 1 with the development version and 1 with 3.8.0.
* Note: In the unchanged code a limit the user gives with --no-waves is also kept: 1 gives one replacement, 0 gives none. One test can cover the four ids: the existing test at tests/test_parallel.py:1944, parametrized over left alone and turned off, with the added assertions collection_errors == [], the exit code, and an attribute check that tells None from absent. I wrote it as gapsuite/plugin-1-1/alt/test_alt.py with a changed conftest.py beside it and ran it once per id: it passes on the unchanged copy and fails on plugin-1-2, plugin-2-1, plugin-2-2 and variant-A.

`src/pytest_waves/plugin.py`, taken out:

```python
    # When turned off, pytest-waves registers its markers and settings and does nothing else.
```

put in:

```python
    if config.getini("waves"):
        config.option.maxworkerrestart = "0"
    # When turned off, pytest-waves registers its markers and settings and does nothing else.
```

## plugin-2-4: whole-group selection: a collector other than a class that fails to collect for the check ignored

* Severity: high. real bug in the unchanged code. Test: `gap-tests/test_gap_plugin_2_4.py`.
* Rule: README.md:62: configuration errors that stop the run during collection include "a class or another collector that fails to collect when pytest-waves collects it to find the tests of such a group". docs/design/pytest-waves-architecture.md:38: "That is a configuration error that names the collector and the error (decision 4)".
* Runs: The survivor is a real gap: a plugin's collector that raises ends the unchanged run with the error (exit 4), and with the change `pytest test_m.py::test_a` gives '1 passed', exit 0, in both modes. Separately, the unchanged code breaks the same rule when the failing collector's report has no text: it ends with 'INTERNALERROR ... IndexError: list index out of range', exit 3, in place of the configuration error, exit 4. With -n 2 the output ends in pytest-xdist's 'KeyError: <WorkerController gw0>', exit 3, which hides the cause.
* Note: TWO RESULTS. (1) Gap, severity high (a partial selection passes silently): the test has a plain pytest.Collector and a pytest.Module inside the module, both modes; 4 pass on plain, 4 fail on the changed copy, 3 runs plus 1 with the development version of pytest-xdist. The real pytest-describe 3.2.0 with a block that raises ends the unchanged run with the error; with the change that block is ignored. (2) BUG, severity low (rare trigger), any failing collector, classes included. Place: src/pytest_waves/plugin.py, _Collection.children, `error = str(report.longrepr).strip().splitlines()[-1]`: an empty or blank text gives an empty list. Smallest case, public API only: a conftest with `def pytest_generate_tests(metafunc): if metafunc.cls is not None: pytest.fail(pytrace=False)`, a module with pytestmark wave_group(by="module", no_partial_selection=True), test_a and a class with one test; run `pytest test_m.py::test_a`. The same with a blank message (" "), with a collector that raises CollectError(""), and with --waves-plan. pytest itself, with the whole module, ends normally ('ERROR test_m.py::TestC - Failed', exit 2). Reproduction, fails on the unchanged code in both modes: $SP/chk/gapsuite/plugin-1-7/test_bug_empty_error.py. Other failures tried give the error correctly: raise, assert, fail with a message, collect returning None, a nested collector, --tb=no/line/native/long (with --tb=long the text is only 'conftest.py:10: ValueError', without the message).

`src/pytest_waves/plugin.py`, taken out:

```python
        if report.failed:
            error = str(report.longrepr)
```

put in:

```python
        if report.failed and isinstance(collector, pytest.Class):
            error = str(report.longrepr)
```

## plugin-2-6: failure of a test with an xfail marker never counts, also when the test is reported as failed (strict, raises=, --runxfail)

* Severity: high. gap. Test: `gap-tests/test_gap_plugin_2_6.py`.
* Rule: README.md:53: "A wave fails if one of its tests fails or errors, setup and teardown included. Skips and xfails do not count." Also docs/design/pytest-waves-concept.md:152: "The tests that count as failures are those whose final outcome is failed or error, including errors in setup and teardown. Skipped tests and expected failures (xfailed) do not count as failures."
* Runs: Unchanged: in 21 shapes of tests (strict, raises=, xfail with a condition or added at run time, failures in setup, call and teardown, unittest expectedFailure, subtests), each run sequentially and with -n 2, and each with and without --runxfail, the group stopped and the next wave was blocked exactly when pytest reported failed or error. Changed (the sequential matrix without --runxfail): in 8 of the 21 shapes a test reported as failed or error neither stopped its group nor blocked the next wave. The test passed 3 of 3 times on the unchanged copy (14 cases) and failed 3 of 3 times on the changed one (10 failed; the 4 control cases passed), with the same result once with the development version of pytest-xdist.
* Note: No accepted limit or rejected alternative allows the changed behaviour. The cases: an unexpected pass under strict=True; an exception other than raises= in call, setup and teardown; --runxfail; and two controls that must not count (the exception of raises=, an unexpected pass without strict). Each case checks the stop of the group and the block of the next wave, so it covers both users of counts_as_failure.

`src/pytest_waves/state.py`, taken out:

```python
    return report.failed
```

put in:

```python
    return report.failed and "xfail" not in getattr(report, "keywords", ())
```

## plugin-2-7: stop of a group: a report that a rerun plugin marks "rerun" taken for a failure of the group

* Severity: high. real bug in the unchanged code. Test: `gap-tests/test_gap_plugin_2_7.py`.
* Rule: docs/design/pytest-waves-concept.md:152: "The tests that count as failures are those whose final outcome is failed or error, including errors in setup and teardown." docs/design/pytest-waves-concept.md:195: "Once a test of such a group counts as a failure (§5.1), the remaining tests of the group do not run". docs/design/pytest-waves-architecture-open-items.md:509: "pytest-rerunfailures reruns a test that fails without a crash in the process that runs it, without the crash hook, so such reruns work in both modes (below)."
* Runs: The survivor is a gap: the test passed 3 of 3 times on the unchanged copy (8 cases), and all 8 cases failed 3 of 3 times on the changed one, where the rerun is skipped as stopped by its own first attempt; same result once with the development version of pytest-xdist. The bug is in the unchanged code at a neighbouring input: with the real pytest-rerunfailures 16.7, --reruns 1, and a test in a stop_on_failure group whose subtest (pytest's subtests fixture) fails on every attempt, the run ends '1 skipped, 1 rerun' with exit code 0, sequentially and with -n 2. With --no-waves the same kind of project ends with exit code 1.
* Note: TWO RESULTS. (1) The survivor itself is a gap whose rule stands only in the design documents. The unchanged code follows it for ordinary failures: with the real plugin (sequentially) and with the test's conftest stand-in (both modes), a flaky setup, call or teardown does not stop the group, and a test that fails again does. (2) THE BUG, reduced: tox.ini 'waves = a', 'waves_default = a'; test_a.py with pytestmark = pytest.mark.wave_group(by="module", stop_on_failure=True) and 'def test_1(subtests): with subtests.test("one"): assert False'; run 'pytest -p pytest_rerunfailures --reruns 1' (with or without -n 2). Output: SUBFAILED[one], RERUN, then test_1 SKIPPED with the reason "group 'test_a.py' is stopped: test_a.py::test_1 failed", exit code 0: a test that always fails is hidden, and it is named as the cause of its own skip. Cause: pytest logs the failed subtest at once as a failed report, so _Run.pytest_runtest_logreport (plugin.py:337) notes the group as stopped before pytest-rerunfailures decides to rerun; pytest_runtest_setup (plugin.py:291) then skips the rerun of the same test, and the plugin has already taken the first subtest failure out of the counts. A scratch copy that does not skip the test that stopped the group (`self._stopped[group] != item.nodeid`) makes the reproduction pass in both modes, which confirms the cause; it is not a complete fix. Release 0.2.1 has the bug too (run). A milder form without stop_on_failure: a subtest that fails once and passes on the rerun leaves its wave failed, so the next wave is skipped as blocked although no test failed in the end and the exit code is 0 (both modes); with --no-waves everything runs. unittest's subTest is not affected: pytest-rerunfailures does not rerun it and the exit code is 1. Reproduction: $SP/chk/gapsuite/plugin-2-3/bug_rerun_subtests.py (it needs .../plugin-2-3/ext, a copy of the real plugin, on PYTHONPATH beside the package; it fails on the unchanged copy with pytest-xdist 3.9.0 and the development version). FOR THE USER TO DECIDE: README.md says that pytest-waves does not guarantee compatibility with other plugins, and open item 5 says so for pytest-rerunfailures by name, so this could be recorded as a limit. I call it a bug because a failure is hidden behind exit code 0, a test is not one of its own group's 'remaining tests', and open item 22 (:509, :526) says that reruns of failures that are not crashes work. The documents do not mention subtests together with reruns.

`src/pytest_waves/plugin.py`, taken out:

```python
        if group in self.classification.stops and counts_as_failure(report):
```

put in:

```python
        if group in self.classification.stops and report.outcome not in ("passed", "skipped"):
```

## plugin-3-2: no error for a worker that goes down after every test has finished

* Severity: high. gap. Test: `gap-tests/test_gap_plugin_3_2.py`.
* Rule: README.md:76: "an error is reported for the worker if no test was running." docs/design/pytest-waves-architecture.md:75: "This is the case for a worker with no pending items; [...] In that case, one failed collection report is issued for that worker, so that the run fails." docs/design/pytest-waves-architecture-open-items.md:148: "Left as it is, the run would end with exit code 0 without running the later waves. Instead of changing the exit code directly, a failed collection report is issued for that worker"
* Runs: Unchanged: a worker that ends in pytest_sessionfinish after the last test of the run gives '1 passed, 1 error', exit code 1, with -n 1, -n 2, -n 2 -x and --tx 3*popen --dist loadgroup, and also when both workers end there. Changed: the same projects end '1 passed' or '2 passed' with exit code 0. A plain exception in a worker's pytest_sessionfinish (pytest-xdist 3.9.0) shows the same: exit 1 unchanged, exit 0 changed.
* Note: High because a lost worker would leave a green run. The accepted limit of open item 1 (a later wave may start before the worker's going down is handled) does not cover this: it says the run then fails with the error for that worker. The test has 2 cases (the only test; the test of the last wave). It does not depend on timing: a worker sends the end of its last test before it goes down, on the same channel. It gave the same result in 4 runs with 3.9.0 and once each with 3.8.0 and the development version. The tests of the other two survivors do not kill this change (run). A boundary outside this survivor, which I did not find recorded in the documents: a worker that ends in pytest_unconfigure or in an atexit handler, after pytest-xdist has taken it for finished, goes unnoticed (exit code 0, unchanged code). It is the same with --no-waves, because pytest-xdist sends no worker-down event for it, so I do not count it as a pytest-waves bug. README.md:76 taken literally covers it, so a sentence in the design documents may be worth deciding.

`src/pytest_waves/plugin.py`, taken out:

```python
        if error is None or self._scheduler is None or self._scheduler.crash_item(node) is not None:
```

put in:

```python
        if error is None or self._scheduler is None or self._scheduler.tests_finished or self._scheduler.crash_item(node) is not None:
```

## plugin-3-3: no error for a worker that goes down before it has told the controller that it started (a worker the scheduler does not know)

* Severity: high. gap. Test: `gap-tests/test_gap_plugin_3_3.py`.
* Rule: README.md:76: "an error is reported for the worker if no test was running." docs/design/pytest-waves-architecture.md:75: "If a worker that has no crash item to return goes down with an error, pytest-xdist reports no failure. This is the case for a worker with no pending items; [...] In that case, one failed collection report is issued for that worker, so that the run fails."
* Runs: Unchanged, -n 2: workers that end in pytest_configure (every worker, or gw1 alone), in the import of a conftest, or through a RuntimeError in the conftest, a UsageError or pytest.exit(returncode=0) in pytest_configure all give one error per lost worker and exit code 1. Changed: no error and exit code 5. When gw1 ends in its configuration after gw0 has sent its test list, the changed copy ends 'no tests ran' with exit code 0 (3 of 3 runs), where the unchanged one ends with exit code 1 (3 of 3).
* Note: High because of the exit code 0 of a run that ran no test, which the proposer did not mention. I found no accepted limit. The test has 3 cases: in the configuration, in the import of a conftest file, and after the other worker has sent its test list (order fixed by a file that the controller writes). It gave the same result in 4 runs with 3.9.0 and once each with 3.8.0 and the development version. It also kills plugin-3-1 through its first two cases (run), so this test and that of plugin-3-2 together cover all three survivors; the three could also be one parametrized test beside WITHOUT_A_CRASH_ITEM in tests/test_parallel.py. A crash at the import of a test module does not reliably kill this change: on the changed copy the project with two lost workers still showed an error for one of them and exit code 1.

`src/pytest_waves/plugin.py`, taken out:

```python
        if error is None or self._scheduler is None or self._scheduler.crash_item(node) is not None:
```

put in:

```python
        if error is None or self._scheduler is None or node not in self._scheduler.nodes:
            return
        if self._scheduler.crash_item(node) is not None:
```

## readme-7: no error for a worker that crashes before every worker has sent its test list (during collection)

* Severity: high. gap. Test: `gap-tests/test_gap_readme_7.py`.
* Rule: README.md:76: "an error is reported for the worker if no test was running"; docs/design/pytest-waves-architecture-open-items.md:148: "A worker with no pending items that goes down with an error also makes the run fail (2026-12-01)." ... "Left as it is, the run would end with exit code 0 without running the later waves."
* Runs: Unchanged: a worker that dies while it imports a conftest or a test module, before or after the other worker has sent its tests, gets "worker gw1 went down with no test running on it" and the run ends with exit code 1 (the runs of scheduler-5). Changed: no error; when the other worker had sent its tests, the run ends with "no tests ran" and exit code 0. A crash in the session finish is still reported with this change.
* Note: The test of scheduler-5 also fails on this change (3 of its 4 cases), so this file is not needed if that one is taken. It is the most natural form: the crash is in the import of a test module, before or after the other worker's list. 3 of 3 runs with 3.9.0, one each with 3.8.0 and the development version. With --no-waves, a restart limit of 0 and a crash at import without a delay, pytest-xdist itself reports no failure for the worker (exit code 5), so only the report of pytest-waves makes such a run fail with an error for the worker.

`src/pytest_waves/plugin.py`, taken out:

```python
        if error is None or self._scheduler is None or self._scheduler.crash_item(node) is not None:
            return
```

put in:

```python
        if error is None or self._scheduler is None or not self._scheduler.collection_is_completed:
            return
        if self._scheduler.crash_item(node) is not None:
            return
```

## readme-8: xdist_group marker taken as the group name of a test without a wave_group marker

* Severity: high. gap. Test: `gap-tests/test_gap_readme_8.py`.
* Rule: README.md:73: "pytest-waves distributes the tests. `--dist` and the `xdist_group` marker have no effect." README.md:59: "Without `wave_group`, tests are grouped by module."
* Runs: The test passes on the unchanged copy (sequential, -n 2, and -n 2 --dist loadgroup; 3 repeats). On the changed copy all 3 cases fail on report.waves: the group is {'kind': 'name', 'key': 'one'} instead of {'kind': 'module', 'key': 'test_a.py'}. On the unchanged code an 11-test project with the marker on functions, a class and a pytestmark, beside every form of wave_group, gave the same groups sequentially, with plain -n 2 and with --dist load, loadgroup, loadscope, loadfile, worksteal and each.
* Note: I rate it high because the change divides a module's group: its tests can then run on two workers at the same time, and tests of different modules are joined. The same rule is in docs/design/pytest-waves-concept.md:223 and open items line 81; no limit allows the broken behaviour. The test strips '@<name>' from node ids: pytest-xdist 3.8.0 adds it under --dist loadgroup with pytest before 9.2 (recorded in open items line 136), which matters for the 'lowest' CI jobs (pytest 9.0.0 + pytest-xdist 3.8.0). I ran it with pytest 9.1.1 + 3.8.0 and with pytest-xdist 3.9.1.dev9 (one run each): it passes on the unchanged copy and fails on the changed one. I did not run pytest 9.0.0. With 9.1.1 + 3.8.0 and loadgroup, no_partial_selection and stop_on_failure also worked on marked tests. The loadgroup case also covers one value of the known gap on the values of --dist. The parallel assertion does not depend on timing: with two groups and two workers, each worker first gets one group.

`src/pytest_waves/classify.py`, taken out:

```python
    if marker is None:
        by = "module"
```

put in:

```python
    if marker is None:
        label = item.get_closest_marker("xdist_group")
        if label is not None:
            return "name", str(label.args[0] if label.args else label.kwargs.get("name", "default"))
        by = "module"
```

## scheduler-1: only the second worker's test list compared with the first, not those of the workers after it

* Severity: high. gap. Test: `gap-tests/test_gap_scheduler_1.py`.
* Rule: README.md:74: "All workers must collect the same tests, otherwise the run stops with an error." Also docs/design/pytest-waves-architecture.md:70: "If a worker's test list differs from that of the first worker, the run ends with `pytest.UsageError`." and docs/design/pytest-waves-concept.md:225: "pytest-waves checks that all workers collected the same list of tests; if they did not, it runs no tests and reports an error."
* Runs: Unchanged: with -n 3, each of gw0, gw1 and gw2 in turn collected differently (a test missing, another order, no test at all, a test twice), with and without a delay; all 24 runs ended with exit code 4, one "collected different tests" error and no test run. Changed: when only the third list differs, the run goes on. In the test's project (test_3 always fails) it ends with "3 passed" or "2 passed" and test_3 never runs, so a failure is hidden; if the third list lacks a test, the run ends with an internal error (KeyError in _plan), exit code 3.
* Note: No accepted limit or rejected alternative allows it. The third list always arrives last: gw2 ends its collection only once the controller has written a note for the lists of gw0 and gw1. Two cases (a test more, another order). 3 of 3 runs with pytest-xdist 3.9.0, one each with 3.8.0 and the development version, all with the same result.

`src/pytest_waves/scheduler.py`, taken out:

```python
        if self._collections:
            first, first_tests
```

put in:

```python
        if len(self._collections) == 1:
            first, first_tests
```

## scheduler-5: no error for a worker that goes down before the tests are handed out or after the last test has finished

* Severity: high. gap. Test: `gap-tests/test_gap_scheduler_5.py`.
* Rule: README.md:76: "an error is reported for the worker if no test was running"; docs/design/pytest-waves-architecture.md:75: "If a worker that has no crash item to return goes down with an error, pytest-xdist reports no failure. This is the case for a worker with no pending items" ... "In that case, one failed collection report is issued for that worker, so that the run fails."
* Runs: Unchanged: gw0, gw1 or both died in the conftest import, pytest_configure, pytest_sessionstart, a module import, pytest_collection_modifyitems, after sending the test list, or in pytest_sessionfinish, early and late, with -n 2; and at three of these moments with -n 1, -n 3, -x, --maxfail=1, --dist each, --continue-on-collection-errors and --max-worker-restart=3. Each worker that died got its error and the exit code was 1. Changed: a crash at the conftest or module import after the other worker has sent its tests ends with "no tests ran" and exit code 0, and one in the session finish with "4 passed" and exit code 0.
* Note: This one test, with four cases (before the session starts; while collecting, before and after the other worker's list has arrived; after the last test of the run), covers all five survivors: I ran it against the changed copies of the other four and it fails on each of them. The order is fixed by notes that the controller writes and a worker waits for. 3 of 3 runs with 3.9.0, one each with 3.8.0 and the development version. Limit seen, not a bug of pytest-waves: a worker that dies in pytest_unconfigure, after pytest-xdist has heard that it finished, is not reported and the run passes; with --no-waves it is the same.

`src/pytest_waves/plugin.py`, taken out:

```python
        if error is None or self._scheduler is None or self._scheduler.crash_item(node) is not None:
```

put in:

```python
        if (
            error is None
            or self._scheduler is None
            or not self._scheduler.has_pending
            or self._scheduler.crash_item(node) is not None
        ):
```

## scheduler-7: xfail test that passes counts as a failure

* Severity: high. gap. Test: `gap-tests/test_gap_scheduler_7.py`.
* Rule: "The tests that count as failures are those whose final outcome is failed or error, including errors in setup and teardown." (docs/design/pytest-waves-concept.md:152); "A wave fails if one of its tests fails or errors, setup and teardown included. Skips and xfails do not count." (README.md:53; the same for the stop of a group at README.md:56)
* Runs: Unchanged copy: after a non-strict xfail test that passes, the rest of its stopping group and the next wave run, exit code 0; with strict=True the test is failed, its group stops and the next wave is blocked, in both modes. Changed copy: the non-strict case gives "2 skipped, 1 xpassed", so the group is stopped and the wave blocked although no test failed.
* Note: The documents never name xpassed; the rule follows from 'failed or error'. The strict=True cases pass on both copies: they guard the other side of the rule, which no test covers either; only the strict=False cases fail on the changed copy. I also ran 20 kinds of test against the unchanged copy, each sequentially and with -n 2 (dynamic xfail, run=False, raises= another error, xfail with a bad setup or teardown, unittest expectedFailure and unexpected success, pytest 9 subtests that fail, pass, skip or xfail, a warning as an error). In all 40 runs the group stopped and the wave blocked exactly when pytest ended with exit code 1. The test ran 4 times with pytest-xdist 3.9.0 and once each with the development version and 3.8.0. scheduler-8 changes the same line (counts_as_failure), but needs a conftest, so this project does not cover it.

`src/pytest_waves/state.py`, taken out:

```python
    return report.failed
```

put in:

```python
    return report.failed or (report.passed and hasattr(report, "wasxfail"))
```

## scheduler-8: failure that a plugin reruns counts, although the test passes on its rerun

* Severity: high. gap, rule only in the design documents. Test: `gap-tests/test_gap_scheduler_8.py`.
* Rule: "The tests that count as failures are those whose final outcome is failed or error, including errors in setup and teardown." (docs/design/pytest-waves-concept.md:152); "pytest-rerunfailures reruns a test that fails without a crash in the process that runs it, without the crash hook, so such reruns work in both modes (below)." (docs/design/pytest-waves-architecture-open-items.md:509; the run is recorded at :517)
* Runs: Real pytest-rerunfailures 16.7 with --reruns 1, unchanged copy, both modes: a failure in setup, call or teardown that passes on the rerun lets the group and the next wave go on (exit code 0); one that fails again stops the group and blocks the wave (exit code 1). Changed copy: the stop skips the test's own rerun, the rest of the group and the next wave are skipped, and the run ends with exit code 0 even when the test would have failed again.
* Note: The limit on the other side: compatibility with other plugins is not guaranteed (README, What it does not do; concept 7.1; open items 5 and 22), so the README promises nothing here. The basis is the concept's 'final outcome' and the recorded result that reruns without a crash work. High because the changed copy hides a real failure (exit code 0). The test uses a conftest that stands in for the plugin, as test_parallel.py does for the crash, and imports runtestprotocol from _pytest.runner, as I read the plugin to do. Both cases (passes on the rerun, fails again) fail on the changed copy. It ran 4 times with pytest-xdist 3.9.0 and once each with the development version and 3.8.0; after the first run I only swapped two assertions.

`src/pytest_waves/state.py`, taken out:

```python
    return report.failed
```

put in:

```python
    return report.failed or report.outcome == "rerun"
```

## variant-A: worker that went down in a run that pytest-waves does not distribute gets an extra error (entry 144 without its crash)

* Severity: high. gap. Test: `gap-tests/test_gap_variant_A.py`.
* Rule: README.md:68: "pytest-waves does nothing in a project that uses none of its settings and markers. No option is needed there." Also docs/design/pytest-waves-architecture.md:29: "If all three settings are empty and no selected test has a `wave` or `wave_group` marker, pytest-waves leaves the run alone, and the other components do nothing"
* Runs: Unchanged code: a run left alone gets no extra error. With a worker that ends badly after its last test it ends with "2 passed" and exit code 0, the same as with --no-waves. Changed code: "ERROR gw0 - worker gw0 went down with no test running on it", so the passing run ends with exit code 1, and a crash in a running test gets this false error on top of its failure. The test gave the same verdicts in 4 rounds with pytest-xdist 3.9.0, 1 with the development version and 1 with 3.8.0.
* Note: High because it would fail passing runs of projects that do not use pytest-waves at all. The smallest fix is `assert result.collection_errors == []` in the existing test at tests/test_parallel.py:1944. The case with no test running, which changes the exit code, needs the second parameter of the new test. A worker crash during collection in a run left alone also behaved the same as with --no-waves (2 passed, exit code 0). I found no bug in the unchanged code for any of the five ids. The new tests start up to three workers per run, and on the loaded slow cores some runs of the unchanged copy took about 18 of the 20 seconds that conftest allows.

`src/pytest_waves/plugin.py`, taken out:

```python
        if error is None or self._scheduler is None or self._scheduler.crash_item(node) is not None:
```

put in:

```python
        if error is None or (self._scheduler is not None and self._scheduler.crash_item(node) is not None):
```

## variant-F: scheduler installed only for --dist load and each

* Severity: high. gap. Test: `gap-tests/test_gap_variant_F.py`.
* Rule: "pytest-waves distributes the tests. `--dist` and the `xdist_group` marker have no effect." (README.md:73); also "While pytest-waves handles distribution, pytest-xdist's distribution modes (`--dist`) and the `xdist_group` marker have no effect." (docs/design/pytest-waves-concept.md:223)
* Runs: Unchanged: with --dist no, loadscope (also with --no-loadscope-reorder), loadfile, loadgroup and worksteal, with -d, and with --dist loadfile --tx 2*popen, pytest-xdist reports 'scheduling tests via WaveScheduling', and waves, groups and the block of a wave are the same, whatever xdist_group says. Changed: with loadscope, loadfile, loadgroup and worksteal, pytest-xdist's own scheduler takes the tests, and they end as errors 'wave ... has no verdict (pytest-waves malfunction)' or are not reported at all. All 4 cases of the test pass on the unchanged copy and fail on the changed one, with pytest-xdist 3.9.0 (3 runs), the development version (2) and 3.8.0 (1).
* Note: --dist loadscope, loadfile and loadgroup are common in addopts, and under the change every such run fails with false errors. The suite tries only load and each (tests/test_parallel.py:275), and the xdist_group marker has no test at all; the new test covers both and uses no sleeps. The least change is to add the four modes to the parametrization at tests/test_parallel.py:275, but that would leave the marker untested. plugin-1-3 also depends on the --dist mode, but it is about the plan and needs a run of its own. The @name suffix that pytest-xdist 3.8.0 adds to node ids with --dist loadgroup and a pytest before 9.2 is recorded in open item 9; I did not run that combination, since no environment here has such a pytest.

`src/pytest_waves/plugin.py`, taken out:

```python
        if not config.getini("waves"):
```

put in:

```python
        if not config.getini("waves") or config.getoption("dist") not in ("load", "each"):
```

## classify-1-1: whole-group selection: a disagreement on no_partial_selection counts only in a group that has a selected test

* Severity: medium. gap. Test: `gap-tests/test_gap_classify_1_1.py`.
* Rule: README.md:62: "there all tests of the module, or all tests directly in the class, count as well, for the errors of their own markers and the agreement on `no_partial_selection`, but not for the agreement on `stop_on_failure`." Also docs/design/pytest-waves-concept.md:322: "There every error of their own assignments counts as well, and so does their agreement on being selected only whole".
* Runs: For three kinds of group without a selected test, `-k test_a` ends the unchanged run with the disagreement of test_y and test_z (exit 4), sequentially and with -n 2, and so do node ids (tried sequentially). With the change each of the three `-k` runs passes (exit 0).
* Note: The three cases: the module's group in another wave, a group by class inside a checked module, and the class's group in another wave; both modes. 6 pass on plain, 6 fail on the changed copy, 3 runs plus 1 with the development version of pytest-xdist. No accepted limit covers it: decision 14 says the trigger does not look at the wave, and decision 18 counts the agreement on the keyword wherever tests are classified. Medium, not high: what is lost is an error about tests that this run does not select, and a run that selects them reports it. The agreement of tests that a plugin collects inside a class is not checked by the unchanged code either; see classify-2-1.

`src/pytest_waves/classify.py`, taken out:

```python
        if len(tests) > 1:
            raise _disagree(group, tests, _KEYWORD)
```

put in:

```python
        if len(tests) > 1 and group in groups.values():
            raise _disagree(group, tests, _KEYWORD)
```

## classify-1-4: an undeclared wave in waves_default accepted when every selected test has a wave marker

* Severity: medium. gap. Test: `gap-tests/test_gap_classify_1_4.py`.
* Rule: "Configuration errors stop the run during collection: a wave name declared twice, an undeclared wave name (in a marker, `waves_default` or `waves_continue_on_failure`), a test without a wave while `waves_default` is unset, ..." (README.md:62; the sentence goes on). Also "If even one setting or assignment is present, all the rules of §4 apply, unless pytest-waves is turned off (§8.3)." (docs/design/pytest-waves-concept.md:109)
* Runs: Unchanged code, waves_default = wbe and every test marked wave("web"): exit code 4 naming waves_default and 'wbe', also with -k that selects nothing, --collect-only, --waves-plan and -n 2 -k nothing; the same holds with waves_default but no waves, and with an undeclared waves_continue_on_failure (sequential). Changed copy: exit code 0 sequentially, with -n 2, --collect-only and --waves-plan, and exit code 5 when no test is selected. The test passed on the unchanged copy and failed on the changed one in 4 of 4 runs (3 with pytest-xdist 3.9.0, 1 with 3.9.1.dev9).
* Note: Open item 11 (pytest-waves-architecture-open-items.md:174) rejects "Not checking the wave names used in settings", so this is not an allowed behaviour. The user would lose an early message: the typo shows only once a test without a marker is added. The two faces are 'every test has a wave marker' and 'no test selected'.

`src/pytest_waves/classify.py`, taken out:

```python
    settings = {"waves_default": [default] if default else [], "waves_continue_on_failure": continue_on_failure}
```

put in:

```python
    needed = default and any(item.get_closest_marker("wave") is None for item in items)
    settings = {"waves_default": [default] if needed else [], "waves_continue_on_failure": continue_on_failure}
```

## classify-1-5: wave_group(by=None) accepted as the default grouping by module

* Severity: medium. gap. Test: `gap-tests/test_gap_classify_1_5.py`.
* Rule: "marker arguments in a form not shown above" is in the list of configuration errors (README.md:62), and the only values shown are `by="module"` (the default), "class" or "function" (README.md:36). Also "writing a marker in a form other than the one the README shows" (docs/design/pytest-waves-architecture.md:30).
* Runs: Unchanged code refuses by=None alone, with stop_on_failure True or False, with no_partial_selection=True and beside a name, and also by="", "Module", "file", "name", "package", "session", ["module"], ("module",), b"module", True, wave_group(None) and wave_group(name=None), each with 'wave_group marker must have the form' (sequential; the two by=None forms of the test in both modes). Changed copy: wave_group(by=None) and wave_group(by=None, stop_on_failure=True) run and pass with exit code 0. The test passed on the unchanged copy and failed on the changed one in 4 of 4 runs (3 with pytest-xdist 3.9.0, 1 with 3.9.1.dev9).
* Note: Open item 11 rejects treating a malformed wave_group as absent and grouping by module, which is what the change does for None. One entry 'wave_group(by=None)' in WRONG_FORM of tests/test_configuration.py would close the gap. Side remark, not a bug by the README: `pytest --markers` prints `wave_group(name=None, *, by=None, ...)` (plugin.py:91), so the help shows as defaults two values, name=None and by=None, that are errors when written out.

`src/pytest_waves/classify.py`, taken out:

```python
    elif not marker.args and keywords == {"by"} and marker.kwargs["by"] in ("module", "class", "function"):
        by = marker.kwargs["by"]
```

put in:

```python
    elif not marker.args and keywords == {"by"} and marker.kwargs["by"] in (None, "module", "class", "function"):
        by = marker.kwargs["by"] or "module"
```

## classify-1-7: function key made from the qualified name of the Python function, so a test method inherited by two classes is one group

* Severity: medium. gap. Test: `gap-tests/test_gap_classify_1_7.py`.
* Rule: README.md:59 "With `by="function"`, the parametrized cases of one function form one group."; README.md:83 "The key is the node id of the module or the class, that of the function without the parameters of its cases, the group's name, or, for a file group, ..."
* Runs: The unchanged copy gives test_m.py::TestPg::test_x and test_m.py::TestSqlite::test_x as two groups, in the plan and in report.waves, both sequentially and with -n 2. The changed copy puts both in 'test_m.py::Base::test_x'. It also puts two unrelated functions behind one decorator without functools.wraps into one group 'test_m.py::logged::<locals>::wrapper'.
* Note: No accepted limit or rejected alternative in the documents allows the changed behaviour. The unchanged code was also right for: unittest classes that inherit a method, classes made by a factory function, a function under a second name, static and class methods, and inherited static and class methods. The user would lose parallelism between such groups and get a key in report.waves that is not a node id. The test has 4 cases (inherited method, one decorator; sequential, parallel). It ran 3 times on pytest 9.2.0 with xdist 3.9.0 and once with the development version of xdist: 4 passed on plain and 4 failed on changed each time, on the assertion about the plan. It does not depend on timing.

`src/pytest_waves/classify.py`, taken out:

```python
            return "function", f"{item.parent.nodeid}::{item.originalname}"
```

put in:

```python
            return "function", "::".join([item.nodeid.split("::", 1)[0], *item.function.__qualname__.split(".")])
```

## classify-2-10: whole-group selection: no_partial_selection=None accepted as if the keyword were not given

* Severity: medium. gap. Test: `gap-tests/test_gap_classify_2_10.py`.
* Rule: docs/design/pytest-waves-architecture.md:34: "A value other than `True` or `False`, the keyword with a name or with `by="function"` (decision 5), on its own without a name or `by=` (decision 9), or on a test that no `pytest.Module` collected, which `by="module"` and `by="class"` give a file group (open item 23, decision 4), is a configuration error, whatever its value." README.md:62 lists as configuration errors "marker arguments in a form not shown above" and "`no_partial_selection` in a place not shown above"
* Runs: The test passes on the unchanged copy (10 cases: the pytestmark, a class by module, a class by class, a name, by=function; sequential and -n 2; 3 repeats). On the changed copy all 10 fail: the node id of one of two tests runs alone and passes with exit code 0 instead of 4. The unchanged code also gave the error for the value 0, for the keyword on its own, on a file group whose marker a hook adds, on a method in a group keyed by the module, and on a test that is not selected in a checked module.
* Note: One test parametrized over both keywords would cover this and classify-2-9. The smallest fix is the value None in test_keyword_with_a_value_other_than_true_or_false (tests/test_whole.py:835). Adding None to the parametrizations at lines 785 and 797 would need other expected messages: for None the real code gives the error of the marker's form before the error of the place, since it checks the value first. Both are configuration errors, so the rule holds. Decision 14 (open items) says a value other than True or False on a test that is not selected does not have its module checked; that is no exception for selected tests, which the test uses. Also passes on the unchanged copy and fails on the changed one with pytest-xdist 3.9.1.dev9 and with pytest 9.1.1 + 3.8.0 (one run each).

`src/pytest_waves/classify.py`, taken out:

```python
    if marker is None or _KEYWORD not in marker.kwargs:
```

put in:

```python
    if marker is None or marker.kwargs.get(_KEYWORD) is None:
```

## classify-2-3: whole-group selection: the place of the keyword checked only for by="module", not for by="class" outside a class

* Severity: medium. gap. Test: `gap-tests/test_gap_classify_2_3.py`.
* Rule: README.md:43 "for a group keyed by the module, write it in the module's `pytestmark` or on a test function or a class directly in the module, not on a method, a nested class or anything that a plugin collects inside the module."; docs/design/pytest-waves-architecture-open-items.md:409 "On any other node (a method, a nested class, a collector that another plugin makes inside the module, such as a describe block of pytest-describe, or a test under one) it is a configuration error whatever its value."
* Runs: With wave_group(by="class", no_partial_selection=True or False) on a describe block or on a test in it, the unchanged copy ends with the error of the place, exit code 4, sequentially and with -n 2. The changed copy runs the test and passes.
* Note: Decision 3 of open item 21 names "the functions outside a class under by=\"class\"" as part of a group keyed by the module, so the rule reaches this case. It needs a plugin that makes collectors inside a module (pytest-describe; I used the project's own stand-in, not the real plugin), so it is a rare set-up. The user would lose the error, and the keyword would be accepted in a place where it is not enforced for selections that leave the block out. If the module also has a test without the keyword, the changed copy ends with the disagreement error instead, a wrong message; the test therefore uses a module with only the block. The unchanged code was also right for a nested block, for a class inside a block (by="class" accepted, by="module" refused), and for by="class" in the pytestmark with a block. The test has 16 cases (block or test in it, by module or class, True or False, both ways of running), 3 runs plus one with the development version of xdist: 16 passed on plain, 8 failed (all by="class") and 8 passed on changed each time. The simplest place in the suite: by="class" cases added to test_collector_that_another_plugin_makes_inside_the_module (tests/test_whole.py).

`src/pytest_waves/classify.py`, taken out:

```python
    if kind == "module":
        holder, _ = next(
```

put in:

```python
    if marker.kwargs.get("by") == "module":
        holder, _ = next(
```

## classify-2-5: function key made from the __name__ of the function object, so decorated functions form one group

* Severity: medium. gap. Test: `gap-tests/test_gap_classify_2_5.py`.
* Rule: README.md:59: "With `by="function"`, the parametrized cases of one function form one group." README.md:83: "The key is the node id of the module or the class, that of the function without the parameters of its cases, the group's name, or, for a file group, the path in the test's node id, which is empty for a test that a hook adds directly under the session."
* Runs: The test passes on the unchanged copy (4 cases, 3 repeats). On the changed copy all 4 cases fail on the plan: test_1 and test_2 are in one group, keyed test_a.py::test_1 for a second name of the same function. A 38-test project on the unchanged code gave every function its own node id as key and kept parametrized cases together, in the plan; it also passed sequentially and with -n 2.
* Note: The 38-test project had decorators without functools.wraps, second names, a lambda, functools.partial, mock.patch, generated functions, static and class methods, inherited and unittest methods, class-level parametrization, ids with '::' or brackets, a module-scoped fixture parameter and functions imported into a second module. With the change it ends in an INTERNALERROR; I did not isolate which input causes it, but the functools.partial test is the likely one, since a partial has no __name__. The test therefore uses only the decorator and the second name, so it fails on the rule and not on a crash. No accepted limit or rejected alternative covers this. What a user would lose: separate functions run on one worker, and report.waves and the plan give a key that names another function or none. The test also passes on the unchanged copy and fails on the changed one with pytest-xdist 3.9.1.dev9 and with pytest 9.1.1 + pytest-xdist 3.8.0 (one run each). It would fit beside test_group_by_function in tests/test_classification.py.

`src/pytest_waves/classify.py`, taken out:

```python
{item.originalname}"
```

put in:

```python
{item.function.__name__}"
```

## classify-2-6: whole-group selection: only the functions directly in a class are its tests, not the items of another plugin

* Severity: medium. gap. Test: `gap-tests/test_gap_classify_2_6.py`.
* Rule: README.md:62: "there all tests of the module, or all tests directly in the class, count as well, for the errors of their own markers and the agreement on `no_partial_selection`, but not for the agreement on `stop_on_failure`." (end of the sentence "Only the selected tests count, except where ..."). Also README.md:43: "`no_partial_selection=True` (the default is `False`) means that a group may be selected only whole: a run that selects some but not all of its tests, whatever selects them (...), stops with a configuration error"
* Runs: For a plugin's pytest.Item directly in the class, the unchanged copy gives the right error in all four faces (left out, no keyword, alone with the keyword, undeclared wave), by node id and by -k, sequentially and with -n 2; the changed copy passes the run with exit code 0. The false in real_code_follows_the_rule is about a neighbouring input: for the tests of a collector that a plugin makes inside a class, the unchanged copy lets a partial selection pass (item classify-2-6-bug).
* Note: The survivor itself is a plain gap: 8 cases pass on plain and all 8 fail on the changed copy, on the exit code or error of the rule. Run 3 times with pytest-xdist 3.9.0 and once with 3.9.1.dev9. No accepted limit covers it: decisions 12 and 17 concern hooks that add markers or tests later, not items from pytest_pycollect_makeitem. Severity medium because it needs a plugin that puts items which are not pytest.Function into a class. The rule is broken in the unchanged code one step further on; see classify-2-6-bug.

`src/pytest_waves/classify.py`, taken out:

```python
        in_class = [child for child in collection.children(cls) if isinstance(child, pytest.Item)]
```

put in:

```python
        in_class = [child for child in collection.children(cls) if isinstance(child, pytest.Function)]
```

## classify-2-9: stop_on_failure=None accepted as if the keyword were not given

* Severity: medium. gap. Test: `gap-tests/test_gap_classify_2_9.py`.
* Rule: docs/design/pytest-waves-architecture.md:28: "A marker without the keyword, and a test without a `wave_group` marker, count as `False`; only `True` and `False` are accepted." docs/design/pytest-waves-architecture-open-items.md:282: "Only `True` and `False` are accepted; any other value is a marker in a form not shown in the README." README.md:62 lists as configuration errors "marker arguments in a form not shown above, `stop_on_failure` with `by="function"`"
* Runs: The test passes on the unchanged copy (8 cases: a name, by=module, by=class and by=function, sequential and -n 2; 3 repeats). On the changed copy all 8 fail because the run ends with exit code 0 instead of 4. The unchanged code also gave the error for the value 0, for the keyword on its own, and for None on a test that is not selected in a module that is checked (node id and -k).
* Note: One test parametrized over both keywords would cover this and classify-2-10. The smallest fix is to add 'wave_group("database", stop_on_failure=None)' and 'wave_group(by="function", stop_on_failure=None)' to WRONG_FORM in tests/test_configuration.py. The second cannot go into STOP_BY_FUNCTION: with None the real code gives the error of the marker's form, not the by="function" message, because the value is checked first. Both are configuration errors, so the rule holds. The README does not say in so many words that only True and False are accepted; the design documents do. With the change, a test that is not selected and has None in a checked module still ends in an error, but the wrong one (the disagreement on no_partial_selection). Also passes on the unchanged copy and fails on the changed one with pytest-xdist 3.9.1.dev9 and with pytest 9.1.1 + 3.8.0 (one run each).

`src/pytest_waves/classify.py`, taken out:

```python
    if marker is None or "stop_on_failure" not in marker.kwargs:
```

put in:

```python
    if marker is None or marker.kwargs.get("stop_on_failure") is None:
```

## plugin-1-3: distribution turned off for the plan only for --dist load

* Severity: medium. gap. Test: `gap-tests/test_gap_plugin_1_3.py`.
* Rule: "With pytest-xdist, distribution is turned off in the configuration phase, so the run takes the sequential path (verified by running)." docs/design/pytest-waves-architecture.md:101. Also README.md:48 "pytest --waves-plan  # print waves, groups and tests without running them" and README.md:73 "`--dist` and the `xdist_group` marker have no effect."
* Runs: The unchanged code printed the right plan with exit code 0 and ran no test for -n 2 with each of load, each, loadscope, loadfile, loadgroup, worksteal and no, for -n 0, -n auto and -n logical, for --dist/--tx without -n, for -d, and for both load orders of the two plugins. The changed copy gives the false notice "no plan: this run uses none of the pytest-waves settings and markers" for every mode but load. The test ran 3 times with pytest-xdist 3.9.0 and once each with 3.9.1.dev9 and 3.8.0: 8 passed on the unchanged copy, 6 failed and 2 passed on the changed one, every time.
* Note: No accepted limit covers it: open item 5 says only that --dist other than load has no effect. The change matters in practice because `addopts = -n auto --dist loadfile` is a plausible setting; no test runs in either copy. The test also asserts that no worker is started. Not counted as a bug: `--waves-plan -n 2 --pdb` ends with pytest-xdist's own usage error (exit code 4), because pytest-xdist raises it in pytest_cmdline_main, before the configuration phase in which pytest-waves turns distribution off; `-n auto --pdb` prints the plan. No document mentions this.

`src/pytest_waves/plugin.py`, taken out:

```python
config.getoption("dist", "no") != "no"
```

put in:

```python
config.getoption("dist", "no") == "load"
```

## plugin-1-5: plan and stop for collection errors made after other run loop hooks (runtestloop without tryfirst)

* Severity: medium. gap, rule only in the design documents. Test: `gap-tests/test_gap_plugin_1_5.py`.
* Rule: "At the very start of the run phase (`pytest_runtestloop`, tryfirst), a run with collection errors is stopped before any test runs" (docs/design/pytest-waves-architecture.md:88); "`--waves-plan` prints the plan at the very start of the run phase and runs no tests." (docs/design/pytest-waves-architecture.md:101); for a plain implementation in a conftest without --continue-on-collection-errors: "such a run goes on without the option and stops with it" (docs/design/pytest-waves-architecture-open-items.md:325)
* Runs: The project has a root conftest with a plain pytest_runtestloop that runs the tests and returns True. Unchanged: --waves-plan prints the plan or its notice and runs nothing, also with --no-waves, with -n 2 and with a collection error plus --continue-on-collection-errors, and that option without the plan stops with exit code 2. Changed: the conftest's loop runs the tests in 7 of the 8 cases. The eighth, a parallel run with a collection error, is stopped by the scheduler either way. Same result with pytest-xdist 3.9.0 (3 runs), the development version (2) and 3.8.0 (1).
* Note: I looked for an accepted limit: open-items.md:325 accepts only (1) a tryfirst implementation registered later and (2) a plain conftest implementation when --continue-on-collection-errors is not given. The changed code breaks neither of these but the case that the same paragraph promises. I confirmed limit (2) on the unchanged code: with a collection error and without the option, such a conftest runs the tests, also with --waves-plan. The test names that limit in a comment and does not assert it. The outcome would be serious (tests run although a plan was asked for, or despite a collection error), but it needs a conftest or plugin that takes over the run loop, so I rate it medium. The README's general rules (README.md:48 and :64) say the same without naming such a conftest.

`src/pytest_waves/plugin.py`, taken out:

```python
@pytest.hookimpl(tryfirst=True)
def pytest_runtestloop
```

put in:

```python
def pytest_runtestloop
```

## plugin-1-7: whole-group selection: not checked after any collection error under --maxfail, also below its limit

* Severity: medium. gap. Test: `gap-tests/test_gap_plugin_1_7.py`.
* Rule: README.md:64: "A configuration error ends the run with its own error instead, and so do, with pytest-xdist, workers that collected different tests, but when the collection does not complete, as when `-x` or `--maxfail` stops it or after Ctrl-C, a partial selection is not reported, and the run ends as pytest ends it unless another configuration error ends it (with pytest-xdist, when collection errors reach the limit of `-x` or `--maxfail`, or after Ctrl-C, pytest-xdist ends the run and no configuration error is reported)." Also docs/design/pytest-waves-concept.md:322: "when the collection is cut short, or collection errors reach the limit on failures that the user set (`-x`, `--maxfail`), the run ends as pytest ends it unless another configuration error ends it, and no test runs (§5.4)."
* Runs: Unchanged code, sequentially and with -n 2: --maxfail=2 with one import error, and --maxfail=3 with two, end with the partial-selection error (exit 4); --maxfail=1 with one and --maxfail=2 with two end as pytest ends them (exit 2, no partial selection). With the change, --maxfail=2 with one error ends in both modes with 'Interrupted: 1 error during collection' (exit 2), and the partial selection is not reported.
* Note: Cases: below the limit and at the limit, in both modes. The two below-the-limit cases fail on the changed copy; the two at-the-limit cases are the control and pass on both. Run 3 times with pytest-xdist 3.9.0 and once with the development version, always the same. No timing: each import error has the same text in both workers, so pytest-xdist counts it once. Open items line 321 records that an error with another text per worker (NameError) is counted twice and can end with exit 2 by event order; the test avoids that. No test runs either way, so the user loses only the right error and exit code.

`src/pytest_waves/plugin.py`, taken out:

```python
            and not session.shouldfail
```

put in:

```python
            and not (session.testsfailed and session.config.getoption("maxfail"))
```

## plugin-1-8: collection errors: a run that collected no test is not stopped

* Severity: medium. gap. Test: `gap-tests/test_gap_plugin_1_8.py`.
* Rule: "A collection error stops the run before any test runs, since a test that failed to collect has no known wave. The run ends as pytest ends it without `--continue-on-collection-errors`, also with that option." (README.md:64)
* Runs: Unchanged: when the only module fails to import, or -k deselects every collected test, the run ends with 'Interrupted: 1 error during collection', exit code 2 and the line that says why, sequentially with the option and with -n 2 with and without it. Changed: exit code 1, no 'Interrupted' and no line in those 6 cases; the 2 sequential cases without the option are pytest's own stop and still pass. Same result with pytest-xdist 3.9.0 (3 runs), the development version (2) and 3.8.0 (1).
* Note: The run still fails under the change (exit code 1), so no failure is hidden; the exit code and the message are wrong. Also tried on the unchanged code, all as documented: a NameError at import, a class whose parametrize fails, -n 0, --maxfail=5, -x, --no-waves, and -k that selects nothing without a collection error (exit code 5). One neighbour depends on the version, with a node id inside a module that fails to import (test_broken.py::test_x): exit code 4 with pytest's usage error in a sequential run and with -n 2 on pytest-xdist 3.9.0, but the stop of pytest-waves with exit code 2 on 3.8.0. No test runs in any of them. The documents record this version difference (architecture.md:93, open item 18), but for the runs that -x or --maxfail stops; I saw it without -x as well. I do not count it as a bug.

`src/pytest_waves/plugin.py`, taken out:

```python
    if not errors:
```

put in:

```python
    if not errors or not session.testscollected:
```

## plugin-2-1: attribute put on every report of a run that pytest-waves leaves alone, with the value None

* Severity: medium. gap. Test: `gap-tests/test_gap_plugin_2_1.py`.
* Rule: README.md:88: "Collection reports have no such attribute, and neither have the reports of a run in which pytest-waves does nothing or is turned off, so read it with `getattr(report, "waves", None)`." Also docs/design/pytest-waves-architecture.md:55: "In a run that pytest-waves leaves alone or that is turned off, it adds nothing (concept §4, §8.3), and no collection report carries the attribute."
* Runs: Unchanged code: no setup, call or teardown report of a run left alone has the attribute, sequentially or with -n 2. That includes a project whose only markers are on tests that -k leaves out. Changed code: every such report has waves=None. The test gave the same verdicts in 4 rounds with pytest-xdist 3.9.0, 1 with the development version and 1 with 3.8.0.
* Note: Users who read the attribute as the README says see no difference. Code that uses hasattr or writes every attribute, as pytest-reportlog does, would find "waves": null in projects that do not use pytest-waves; I read that from the README and did not run pytest-reportlog. The cause is in the helper: Run.attributes in tests/conftest.py uses getattr(report, "waves", None), so None and absent look the same. A distinct value for "absent" there, with the assertions at tests/test_reports.py:533 and tests/test_parallel.py:1971 changed to it, should close plugin-2-1 and plugin-2-2 without a new test; I ran this only for the parallel test (alt/test_alt.py). Run.collection_attributes uses the same getattr, so it has the same blind spot for collection reports.

`src/pytest_waves/plugin.py`, taken out:

```python
        if group is not None:
            report.waves = _attribute(group, self._skips.pop(item.nodeid, None))
        return report
```

put in:

```python
        report.waves = None if group is None else _attribute(group, self._skips.pop(item.nodeid, None))
        return report
```

## plugin-2-8: blocked or stopped test that has a skip marker of its own left to that marker

* Severity: medium. gap. Test: `gap-tests/test_gap_plugin_2_8.py`.
* Rule: README.md:54: "Blocked tests are reported as skipped; the reason names the failed wave that caused the block." README.md:56: "the group's remaining tests are reported as skipped; the reason names the test that failed." README.md:84: "`"skip"`: `None`, except on the setup report of a test that pytest-waves skips: `{"kind": "blocked", "cause": ...}` for a test of a blocked wave, or `{"kind": "stopped", "cause": ...}` for a test that the stop of its group skips."
* Runs: Unchanged: blocked and stopped tests with @skip, @skipif, xfail(run=False), xfail(strict=True), unittest.skip on a method or a class, expectedFailure or a fixture that skips all got the reason and the attribute of the block or the stop, sequentially and with -n 2 (not every marker was tried in both situations). Changed: a test with @skip shows its own reason 'mine' in place of the block or the stop. The test passed 3 of 3 times on the unchanged copy and all 4 cases failed 3 of 3 times on the changed one, on the skip reason, with the same result once with the development version of pytest-xdist.
* Note: No accepted limit covers it. Exit codes and which tests run stay the same; the reason and report.waves['skip'] are wrong. The test also has @skipif and xfail(run=False): the changed copy does not touch these two, but they pin the order that the code relies on. The rule holds only because the plugin's tryfirst pytest_runtest_setup is registered after that of pytest's skipping plugin, which is tryfirst as well. If that order turned, xfail(run=False) would give 'xfailed' for a blocked test (read in _pytest/skipping.py, not run).

`src/pytest_waves/plugin.py`, taken out:

```python
        if wave is None:
            return
```

put in:

```python
        if wave is None or item.get_closest_marker("skip") is not None:
            return
```

## plugin-3-1: no error for a worker that goes down while it collects (the crash item asked for only once there is a classification)

* Severity: medium. gap. Test: `gap-tests/test_gap_plugin_3_1.py`.
* Rule: README.md:76: "an error is reported for the worker if no test was running." docs/design/pytest-waves-architecture.md:75: "If a worker that has no crash item to return goes down with an error, pytest-xdist reports no failure. This is the case for a worker with no pending items; [...] In that case, one failed collection report is issued for that worker, so that the run fails." docs/design/pytest-waves-architecture-open-items.md:148: "A worker with no pending items that goes down with an error also makes the run fail (2026-12-01)."
* Runs: Unchanged, -n 2: a test module that ends every worker at import (os._exit or SIGSEGV), one that ends only gw1, and a worker that ends in pytest_sessionstart all give one error per lost worker and exit code 1. The same holds with -x, --maxfail=1 -n 4, --junitxml, and beside an ImportError in another module (also with --continue-on-collection-errors). Changed: both workers are lost, no error is shown, 'no tests ran', exit code 5.
* Note: Medium because the run still ends non-zero (5); what is lost is the error and the right exit code. The proposer is wrong on one point: this change never gives exit code 0. Once another worker has sent its list the classification is set, and the error comes (run: import_one and configure_one on the changed copy give exit 1). I found no accepted limit: open item 27 covers only workers that exit normally, not a crash. The test has 2 cases (every worker; gw1 while the other still collects) and its order is fixed by a file that the controller writes. It gave the same result in 4 runs with pytest-xdist 3.9.0 and once each with 3.8.0 and the development version. The test of plugin-3-3 also kills this change (2 of its 3 cases, run); this test does not kill plugin-3-3 or plugin-3-2 (run).

`src/pytest_waves/plugin.py`, taken out:

```python
        if error is None or self._scheduler is None or self._scheduler.crash_item(node) is not None:
```

put in:

```python
        if error is None or self._scheduler is None or self._scheduler.classification is None or self._scheduler.crash_item(node) is not None:
```

## plugin-3-7: plan and its notices not printed with -q

* Severity: medium. gap. Test: `gap-tests/test_gap_plugin_3_7.py`.
* Rule: "pytest --waves-plan  # print waves, groups and tests without running them" README.md:48. Also docs/design/pytest-waves-concept.md:309 "pytest-waves provides a way to print the plan of waves and groups without running any test." and, for the notices, docs/design/pytest-waves-architecture.md:101 "In those two cases there is no plan to show, so a single line says so instead (open item 5)."
* Runs: The unchanged code prints the whole plan with -q, -qq and -qqq, with -n 2, with --no-header, --no-summary, --color=yes and -s, with --collect-only -q, and without the terminal plugin in a real process; it prints both notices with -q as well. The changed copy prints nothing of the plan. The test ran 3 times with pytest-xdist 3.9.0 and once each with 3.9.1.dev9 and 3.8.0: 4 passed on the unchanged copy, 4 failed on the changed one, every time.
* Note: README.md:97 leaves the format of the plan unpromised, but that does not allow printing no plan at all. No document mentions the verbosity. `addopts = -q` would make --waves-plan show nothing. plugin-3-8 is the same kind of slip (a line hidden with -q) at another place, the stop for collection errors, so this test does not cover it. On the changed copy the test fails at its first assertion on the plan; the notices are checked after it.

`src/pytest_waves/plugin.py`, taken out:

```python
    for line in lines:
        write(line)
```

put in:

```python
    for line in lines:
        if reporter is None or config.get_verbosity() >= 0:
            write(line)
```

## plugin-3-8: collection errors: with -q, no line says why pytest-waves stops the run

* Severity: medium. gap, rule only in the design documents. Test: `gap-tests/test_gap_plugin_3_8.py`.
* Rule: "With the option, pytest-waves stops it the same way: a line that says why, and `session.Interrupted` with pytest's message, "N errors during collection", which ends the run with exit code 2" (docs/design/pytest-waves-architecture.md:88); also "a line before it that says why, "pytest-waves runs no test: a test that failed to collect has no known wave"" (docs/design/pytest-waves-architecture-open-items.md:315)
* Runs: Unchanged: the line comes once, before pytest's 'Interrupted', with -q, -qq, -v and -qqq --no-summary --tb=no sequentially, and with -q, -qq, -v and -qq --no-summary --tb=no with -n 2. Changed: with -q and quieter the line is missing, while pytest still prints 'Interrupted: 1 error during collection'. All 4 cases of the test pass on the unchanged copy and fail on the changed one, with pytest-xdist 3.9.0 (3 runs), the development version (2) and 3.8.0 (1).
* Note: No document ties the line to a verbosity, and I found no accepted limit. Open item 18 leaves only the wording unpromised, not that the line is there, and open-items.md:319 says that "the output is that of pytest's own stop with one line more". The README does not mention the line. The cheapest cover would be a -q case in the existing test_collection_error_stops_the_run_before_any_test_runs, whose assertion on the line already holds there.

`src/pytest_waves/plugin.py`, taken out:

```python
    if reporter is not None:
        reporter.write_line("pytest-waves runs no test
```

put in:

```python
    if reporter is not None and session.config.get_verbosity() >= 0:
        reporter.write_line("pytest-waves runs no test
```

## plugin-3-9: plan does not say that a class group allows no partial selection

* Severity: medium. gap, rule only in the design documents. Test: `gap-tests/test_gap_plugin_3_9.py`.
* Rule: "The groups of each wave, whether each group stops at its first failure (§5.6) and whether it may be selected only whole (§8.2), and the tests of each group" docs/design/pytest-waves-concept.md:314. Also docs/design/pytest-waves-architecture.md:101 "For each group, the plan shows whether it allows no partial selection (concept §8.1; open item 21, decision 10), and a group that does both shows both (decision 19)"
* Runs: In a project of 21 tests, sequentially and with -n 2, the unchanged code gave the right words for class groups with the keyword on the class, on a method, in the module's pytestmark, on a class with a nested class, on a derived class and in two waves, with stop_on_failure alone, with both keywords and with neither. The changed copy leaves out "no partial selection" for every class group. The test ran 3 times with pytest-xdist 3.9.0 and once each with 3.9.1.dev9 and 3.8.0: 2 passed on the unchanged copy, 2 failed on the changed one, every time.
* Note: The README does not say that the plan shows the keywords; CHANGELOG.md:7 and :16 do. The proposer's second claim concerns the same change for "stop on failure" on class groups: I made that change in a copy of my own (gapsuite/plugin-1-3/w/stops) and this test fails on it too, in both modes. I did not run the existing suite against that sibling change, so that it survives there rests on the proposer's reading. The words in the plan's line are unpromised (decision 10), but the existing tests in tests/test_plan.py and tests/test_whole.py assert them in the same way.

`src/pytest_waves/plugin.py`, taken out:

```python
("no partial selection", wholes)]
```

put in:

```python
("no partial selection", {group for group in wholes if group.kind == "module"})]
```

## readme-10: plan with -q leaves out the tests of the groups

* Severity: medium. gap. Test: `gap-tests/test_gap_readme_10.py`.
* Rule: README.md:48: "pytest --waves-plan  # print waves, groups and tests without running them". Also docs/design/pytest-waves-concept.md:314: "The groups of each wave, whether each group stops at its first failure (§5.6) and whether it may be selected only whole (§8.2), and the tests of each group"
* Runs: The unchanged copy prints the same waves, groups and tests with -q and -qq as without, sequentially and with -n 2. The changed copy prints the wave and group lines but no tests, so all 4 cases fail on the comparison of the plan.
* Note: Run 3 times with pytest-xdist 3.9.0 and once with 3.9.1.dev9. I also ran the test against the copy of plugin-3-7 (plan and notices not printed with -q) and it fails there too, 4 of 4; the "no plan: ..." notices under -q would need a case of their own. The README's limit "Promise the format of the plan output" does not allow the change: it leaves out content, not form. My searches found nothing about -q or verbosity in the documents. Neighbours tried on the unchanged copy, all complete: -q in addopts, that with a further -q, -n 2, -v or --collect-only, --quiet with --no-header and --no-summary, and the "no plan" line under -q with --no-waves and in a project without settings.

`src/pytest_waves/plugin.py`, taken out:

```python
    for line in lines:
        write(line)
```

put in:

```python
    for line in lines:
        if config.get_verbosity() >= 0 or not line.startswith("    "):
            write(line)
```

## scheduler-2: scheduler notes the stop of a group only after a failure of the call, not of setup or teardown

* Severity: medium. gap. Test: `gap-tests/test_gap_scheduler_2.py`.
* Rule: docs/design/pytest-waves-architecture.md:49: "The stop uses the test of a failure that the wave state uses (failed or error, setup and teardown included; skips and expected failures not), not a copy of it, and so does the scheduler's note of the first failed test (below)." In user terms README.md:56: "With `stop_on_failure=True`, once a test of the group fails or errors, setup and teardown included, the group's remaining tests are reported as skipped" with README.md:76: "an error is reported for the worker if no test was running"; docs/design/pytest-waves-concept.md:191: "if its worker crashes while pytest handles it, an error is reported for the worker, and the test is not reported as failed"
* Runs: Unchanged: with -n 1 and -n 2, a group was stopped by a failed call, an error in setup, in teardown, in a module fixture's setup or in a class fixture's teardown, or a strict xfail that passes, and its worker then died in the teardown or the logfinish hook of the skipped test. All 24 runs reported the error for the worker and the test only as skipped. Changed: after an error in setup or teardown, the skipped test is "skipped, failed" ("worker 'gw0' crashed while running test_stopped") and the worker gets no error.
* Note: Medium because the run fails either way; only what is reported is wrong. Two cases, setup and teardown; they could become two more entries of WITHOUT_A_CRASH_ITEM in tests/test_parallel.py. 3 of 3 runs with 3.9.0, one each with 3.8.0 and the development version. One corner of the UNCHANGED code does not follow concept 191: with `-n 2 --keep-duplicates test_a.py test_a.py` and a group with stop_on_failure=True whose test_fail fails, the second copy of test_fail is skipped by the stop; if the worker dies in that copy's teardown, test_fail is reported as failed ("crashed while running") and the worker gets no error. The cause is that crash_item compares node ids and both copies have the same one. It needs --keep-duplicates and a crash at that moment, and test_fail had failed anyway, so I do not call it a real bug; I found no record of it in the documents.

`src/pytest_waves/scheduler.py`, taken out:

```python
        if group in self.classification.stops and counts_as_failure(report):
```

put in:

```python
        if group in self.classification.stops and counts_as_failure(report) and report.when == "call":
```

## scheduler-3: crash item looked up among the stops of the groups of the same kind and key in any wave

* Severity: medium. gap. Test: `gap-tests/test_gap_scheduler_3.py`.
* Rule: README.md:56: "A group of the same name in another wave is a different group and does not stop." with README.md:76: "The running test is reported as failed and not run again"; docs/design/pytest-waves-concept.md:197: "A group is identified by its wave, its kind and its key (§4.3), so the stop never reaches a group with the same key in another wave, or a group of another kind with the same key."
* Runs: Unchanged: one class with tests in waves a and b, grouped by name, by module and by class, the group of wave a stopped, -n 1 and -n 2, with crashes in the setup or call of the first test of b, in the call or teardown of the test of b that fails, and in the teardown of a test of b that its own stop skips. All 30 runs reported the running test as failed, and the skipped test gave the worker an error. Changed: the crash of a running test of wave b is reported as "worker gw1 went down with no test running on it" and the test is not reported as failed.
* Note: Medium: the run fails either way, but the report no longer says which test crashed and says that none was running. Two cases: a named group, and a group by module whose tests carry two waves, which needs no name used twice. 3 of 3 runs with 3.9.0, one each with 3.8.0 and the development version.

`src/pytest_waves/scheduler.py`, taken out:

```python
        if self._stopped.get(self.classification.groups[test], test) != test:
```

put in:

```python
        same = self.classification.groups[test]
        if next((first for g, first in self._stopped.items() if (g.kind, g.key) == (same.kind, same.key)), test) != test:
```

## scheduler-4: error in a blocked wave takes over the cause of the block (failure of the previous wave looked at before its block)

* Severity: medium. gap. Test: `gap-tests/test_gap_scheduler_4.py`.
* Rule: "A block is caused by the wave that the skip reason names, the first failed wave among those not listed in `waves_continue_on_failure`, as in `{"wave": "install", "group": None, "test": None}`." (README.md:86); "Blocked tests are reported as skipped; the reason names the failed wave that caused the block." (README.md:54). A blocked wave is not a failed one: "A blocked wave did not run, so the waves after it are blocked too." (docs/design/pytest-waves-concept.md:174; outcomes at :148)
* Runs: Layout: test_a1 of wave a fails, and the fixture of its module raises in the teardown of the blocked test_b1. Unchanged copy: waves c and d are skipped with reason and report.waves cause 'a', sequentially and with -n 2, also with b in waves_continue_on_failure. Changed copy: both name wave 'b' ("wave 'c' is blocked: wave 'b' failed"), in both modes.
* Note: Which tests are blocked and the exit code stay right; only the reason and the attribute are wrong. No accepted limit covers it. The test ran 4 times with pytest-xdist 3.9.0 and once each with the development version and 3.8.0, with the same result each time. It uses the layout of tests/test_stop.py:316 plus a wave c, and does not depend on timing: the scheduler's send order fixes that test_b1 parks behind test_a1. A cheaper fix is to add a wave c to that test and its twin in test_reports.py. With the first wave named "" the same layout also catches scheduler-9: I tried it by hand, not as a test file, and both changed copies then name 'b'. With b listed in waves_continue_on_failure the change shows no difference.

`src/pytest_waves/state.py`, taken out:

```python
        if cause is not None:
            return cause  # a blocked wave blocks the next one, for the same cause
        if previous in self._failed and previous not in self._continue_on_failure:
            return previous
        return None
```

put in:

```python
        if previous in self._failed and previous not in self._continue_on_failure:
            return previous
        return cause  # a blocked wave blocks the next one, for the same cause
```

## classify-1-6: function key cut from the node id at the first "[", so the functions below a directory with a "[" in its name are one group

* Severity: low. gap. Test: `gap-tests/test_gap_classify_1_6.py`.
* Rule: "With `by=\"function\"`, the parametrized cases of one function form one group." (README.md:59) and "The key is the node id of the module or the class, that of the function without the parameters of its cases, the group's name, or, for a file group, the path in the test's node id" (README.md:83; the sentence goes on). Also "A group is identified by its wave, its kind and its key." (docs/design/pytest-waves-concept.md:138)
* Runs: Unchanged code gives each function its own group and the right key below a directory a[1], in a file test_y[1].py, for a method with cases there, for case ids 'a::b' and 'c[d]', and for generated functions and unittest methods whose own names hold '[' or '::' (plan). In the test, report.waves has the same keys in both modes, and with -n 2 the two functions go to different workers. Changed copy: all functions below shop[eu]/ form one group 'shop'. The test passed on the unchanged copy and failed on the changed one in 4 of 4 runs (3 with pytest-xdist 3.9.0, 1 with 3.9.1.dev9), on the assertion on the plan.
* Note: The function key is right in the unchanged code, but the neighbouring module key is not: see the extra item classify-1-6-extra. classify-1-7 is about the function key too, but this test does not cover it (it has no inherited method). A second, small defect of the unchanged code found on the way: for a module below a[1] with no_partial_selection=True, `-k test_1` ends with the right error, but its advice 'select the whole group, as with: pytest a[1]/test_p.py' does not work, because pytest 9.2.0 refuses such an argument ('path cannot contain [] parametrization', exit code 4). README.md:43 promises that the error says how to run the whole group; the recorded limits of that path (architecture.md:40) name quoting and chdir workers, not this.

`src/pytest_waves/classify.py`, taken out:

```python
            return "function", f"{item.parent.nodeid}::{item.originalname}"
```

put in:

```python
            return "function", item.nodeid.partition("[")[0]
```

## classify-2-8: whole-group selection: what asks in a class compared with the wave of the selected test

* Severity: low. gap, rule only in the design documents. Test: `gap-tests/test_gap_classify_2_8.py`.
* Rule: docs/design/pytest-waves-concept.md:322: "To know the tests of such a group, pytest-waves looks at the tests that are not selected in the module or the class of a selected test where a group of that test's kind, formed by module or by class, asks to be selected only whole, whatever its wave: the wave of a test that is not selected may not be known before its class is collected."
* Runs: In a class where only test_1 (main, by class) is selected and only test_2, in another or an undeclared wave, asks, the unchanged copy ends with the undeclared-wave error of the test that is not selected, by node id and by -k, sequentially and with -n 2. The changed copy runs test_1 and passes with exit code 0 in all 4 cases.
* Note: Run 3 times with pytest-xdist 3.9.0 and once with 3.9.1.dev9. README.md:62 says "whatever its wave" only in its module half; for the class it says without a restriction "the closest marker of one of the class's own tests groups it by its class and has it", so the README agrees but the explicit rule is in concept.md:322, architecture.md:37 and open-items.md decision 14. Severity low: tests of another wave are in another group, so in the cases tried only the errors of unselected tests' own markers are lost, not a partial selection. Neighbours tried on the unchanged copy, all right: one class with two waves that both ask (each wave's group judged apart), only the cleanup wave asking, and a unittest.TestCase with three waves. The test could be a second case of test_trigger_does_not_look_at_the_wave in tests/test_whole.py.

`src/pytest_waves/classify.py`, taken out:

```python
        if any(_asks(test, ("class",)) for test in in_class):
```

put in:

```python
        waves = [item.get_closest_marker("wave") for item in items if item.getparent(pytest.Class) is cls]
        if any(_asks(test, ("class",)) and test.get_closest_marker("wave") in waves for test in in_class):
```

## plugin-1-4: worker does not put its tests in order (the ordering only in a sequential run)

* Severity: low. gap, rule only in the design documents. Test: `gap-tests/test_gap_plugin_1_4.py`.
* Rule: "At the very end of collection, each worker writes its classification to the channel and applies the ordering." and, in the same step, "the order tests of stage 3 show that the list it sends is the reordered one" (docs/design/pytest-waves-architecture.md:92; repeated as a verified assumption in docs/design/pytest-waves-architecture-open-items.md:117: "that the test list a worker sends is the reordered one")
* Runs: Unchanged: both workers of -n 2 send the list in run order (waves, then groups), equal to the order of a sequential run. Changed: both send the collection order, and the reports are the same as before. The test failed on the changed copy and passed on the unchanged one in every run: with pytest-xdist 3.9.0 (3 times), the development version (2) and 3.8.0 (1).
* Note: The documents claim a verification that no test gives: architecture.md:92 and open-items.md:117 say that the stage 3 order tests show it, but every test passes with the change. The new test would make the statement true; otherwise the statement needs correcting. The scheduler arranges any list again, so the reports cannot show the order. One effect that a user can see, tried with two waves of one test each and a conftest that reverses the collection in gw1 only: unchanged, both lists are the same after the ordering and the run passes; changed, the run ends with 'workers gw0 and gw1 collected different tests', exit code 4. The documents do not promise that this case passes, so the test does not assert it.

`src/pytest_waves/plugin.py`, taken out:

```python
            _put_in_order(session.items, self.classification)
```

put in:

```python
            if self.worker is None:
                _put_in_order(session.items, self.classification)
```

## plugin-1-6: notice in place of the plan given despite collection errors when turned off or left alone

* Severity: low. gap, rule only in the design documents. Test: `gap-tests/test_gap_plugin_1_6.py`.
* Rule: "If collection errors make pytest stop the run (that is, without `--continue-on-collection-errors`), nothing is printed, and pytest is left to stop it (concept §8.1; verified by running)." docs/design/pytest-waves-architecture.md:101, right after the sentences on the runs that are turned off or left alone. Also docs/design/pytest-waves-concept.md:185 "without the option, pytest stops them as it stops any run with collection errors."
* Runs: The unchanged code, turned off and left alone, sequentially and with -n 2 (also with --dist loadfile), prints no notice and ends with "Interrupted: 1 error during collection" and exit code 2; with --continue-on-collection-errors it prints the right notice and ends with exit code 1. The variants with -x, -q and --collect-only also behaved as pytest does. The changed copy prints "no plan: ..." and ends with exit code 1. The test ran 3 times with pytest-xdist 3.9.0 and once each with 3.9.1.dev9 and 3.8.0: 4 passed on the unchanged copy, 4 failed on the changed one, every time.
* Note: README.md:64 speaks of --waves-plan with a collection error only for a run that takes part, so for these two states the rule is in the design documents alone. Severity low: it needs --waves-plan, a run turned off or left alone, and a collection error together, and even then the collection error is still shown and the exit code is still a failure (1 in place of 2). The test also pins the notice with --continue-on-collection-errors in these two states, which tests/test_plan.py checks only for a run that takes part.

`src/pytest_waves/plugin.py`, taken out:

```python
    if session.testsfailed and not config.getoption("continue_on_collection_errors"):
```

put in:

```python
    if run is not None and run.classification is not None and session.testsfailed and not config.getoption("continue_on_collection_errors"):
```

## plugin-1-9: distribution turned off for the plan only when -n is given

* Severity: low. gap. Test: `gap-tests/test_gap_plugin_1_9.py`.
* Rule: "With pytest-xdist, distribution is turned off in the configuration phase, so the run takes the sequential path (verified by running)." docs/design/pytest-waves-architecture.md:101. Also README.md:48 "pytest --waves-plan  # print waves, groups and tests without running them"
* Runs: The unchanged code prints the plan (exit code 0, no worker started) for `--dist load --tx 2*popen`, `--dist loadfile --tx 2*popen`, `--dist each --tx popen --tx popen` and `-d --tx 2*popen`. The changed copy gives the false notice "no plan: this run uses none of the pytest-waves settings and markers" for the two cases without -n. The test ran 3 times with pytest-xdist 3.9.0 and once each with 3.9.1.dev9 and 3.8.0: 8 passed on the unchanged copy, 2 failed and 6 passed on the changed one, every time.
* Note: The file is the test of plugin-1-3 again with another module docstring; one test in the suite is enough for both. The last two cases (--dist and --tx without -n) are the ones that detect this change, so they must stay if the list of modes is shortened. Severity low because asking for distribution without -n is a rare set-up; the wrong message itself is the same as in plugin-1-3.

`src/pytest_waves/plugin.py`, taken out:

```python
config.getoption("dist", "no") != "no"
```

put in:

```python
config.getoption("numprocesses", None)
```

## plugin-2-2: attribute put on the report of a worker crash in a run that pytest-waves does not distribute, with the value None

* Severity: low. gap. Test: `gap-tests/test_gap_plugin_2_2.py`.
* Rule: README.md:88: "Collection reports have no such attribute, and neither have the reports of a run in which pytest-waves does nothing or is turned off, so read it with `getattr(report, "waves", None)`." Also docs/design/pytest-waves-architecture.md:207: "The error for a worker without a crash item, a collection report, carries none, and neither does the report of a crash in a run that is left alone"
* Runs: Unchanged code: the crash report (phase ???) of a run left alone has no attribute waves with -n 1, with -n 2, and with --dist each and loadfile. Changed code: that one report has waves=None and all others have none. The test gave the same verdicts in 4 rounds with pytest-xdist 3.9.0, 1 with the development version and 1 with 3.8.0.
* Note: The existing test at tests/test_parallel.py:1944 means to check exactly this, but Run.attributes hides the difference between None and absent. The fix of the helper described under plugin-2-1 is enough. Low because it needs a worker crash, a project that does not use pytest-waves, and a reader that tells None from absent.

`src/pytest_waves/plugin.py`, taken out:

```python
        if self._scheduler is not None:
            report.waves = _attribute(self._scheduler.classification.groups[crashitem], None)
```

put in:

```python
        report.waves = None if self._scheduler is None else _attribute(self._scheduler.classification.groups[crashitem], None)
```

## plugin-2-3: skip of a blocked test reported at the location of the test, so -rs prints one line for each blocked test

* Severity: low. gap, rule only in the design documents. Test: `gap-tests/test_gap_plugin_2_3.py`.
* Rule: docs/design/pytest-waves-architecture-open-items.md:91: "Blocked tests are reported as skipped at the place where the plugin calls `pytest.skip`. pytest's `-rs` folds skips with the same location and reason into one line, so blocked tests with the same reason appear as one line (verified by running with pytest 9.2.0)." The changed behaviour is a rejected alternative at :97: "Reporting the skip at the location of the test (2026-12-01)." README.md states nothing about -rs or the location.
* Runs: Unchanged: a failed wave a, five blocked tests of wave b in two modules and two of wave c give exactly two SKIPPED lines ([5] and [2]), sequentially and with -n 2. Changed: six lines, one per test function, each at the test's own location. The test passed 3 of 3 times on the unchanged copy and failed 3 of 3 times on the changed one, both on the count of lines, and gave the same results once with the development version of pytest-xdist.
* Note: tests/test_stop.py:472 checks the same thing for the skips of a stop only. Neighbouring inputs show that the document sentence misses a condition; this is a document nit, not a fault of pytest-waves. When some blocked tests get a skip marker from their class (@pytest.mark.skip on a class) or from a hook (item.add_marker(pytest.mark.skip(...))), and neither they nor their module has a pytestmark, the unchanged code gives two lines for one reason: 'SKIPPED [2] .../plugin.py:288: wave 'b' is blocked...' and 'SKIPPED [3] .../plugin.py: wave 'b' is blocked...', in both modes. The cause is a workaround in pytest's _folded_skips (_pytest/terminal.py:1628), which drops the line number for reports with the keyword 'skip' and without 'pytestmark'. The sentence on the stop in the same open item relies on the same folding; I did not run that case. Tests with @skip or @skipif on the function, unittest.skip and xfail(run=False) folded into the one line.

`src/pytest_waves/plugin.py`, taken out:

```python
            pytest.skip(f"wave {wave!r} is blocked: wave {cause!r} failed")
```

put in:

```python
            raise pytest.skip.Exception(
                f"wave {wave!r} is blocked: wave {cause!r} failed", _use_item_location=item.reportinfo()[1] is not None
            )
```

## plugin-2-5: whole-group selection: the tests of a collector collected for the check passed to pytest_itemcollected

* Severity: low. gap, rule only in the design documents. Test: `gap-tests/test_gap_plugin_2_5.py`.
* Rule: docs/design/pytest-waves-architecture.md:38: "That calls `pytest_collectstart` and `pytest_make_collect_report` for the collector, so the hooks of other plugins that collect its tests run for them, such as `pytest_pycollect_makeitem` and `pytest_generate_tests`, but not `pytest_collectreport`, `pytest_itemcollected` or `pytest_collection_modifyitems`. Its tests are not added to `session.items`, so they are not run, counted or reported as tests."
* Runs: The test logs the hooks in each process while the check collects a class that the node id leaves out. On the unchanged copy pytest_itemcollected and pytest_collection_modifyitems hear only of test_m.py::test_a, in both modes; on the changed copy pytest_itemcollected also hears of test_m.py::TestC::test_c. Outcomes and exit code are the same on both.
* Note: The one test looks at all three hooks that must not be called, and first asserts that pytest_collectstart and pytest_make_collect_report did run for the class, so it cannot pass emptily. After I fixed a parsing mistake in the first draft: 3 runs plus 1 with the development version of pytest-xdist, the same each time. The README and the concept do not name pytest_itemcollected. Side finding, a missing word in the documents rather than a code bug: the accepted limit on markers that a hook adds (README.md:43, architecture.md:41, open item 21 decision 12) names only `pytest_collection_modifyitems`, but a marker added in `pytest_itemcollected` has the same limit. Tried: a conftest that gives test_b wave("cleanup") there; `pytest test_m.py::test_a`, the whole group of wave main, ends with the partial-selection error naming test_b (exit 4), while `-k test_a` passes.

`src/pytest_waves/plugin.py`, taken out:

```python
        report = collect_one_node(collector)
```

put in:

```python
        report = collect_one_node(collector)
        for child in report.result:
            if isinstance(child, pytest.Item):
                child.ihook.pytest_itemcollected(item=child)
```

## scheduler-6: barrier passed without a verdict while the run is ending, so a parked test gets its next item

* Severity: low. gap. Test: `gap-tests/test_gap_scheduler_6.py`.
* Rule: docs/design/pytest-waves-architecture.md:68: "Nothing is sent to a parked worker until the verdict for the wave of its parked test is written, because any item sent would make the worker run the parked test." Also docs/design/pytest-waves-concept.md:236: "If the run ends before that wave starts, the waiting test does not run (§5.4, §5.5)." and README.md:76: "No later wave starts, even after a `waves_continue_on_failure` wave."
* Runs: Unchanged: with -n 1 to 4 and groups of three tests waiting, the last test of wave a ended the run by -x, --maxfail=1, a crash, KeyboardInterrupt or pytest.exit. In all 20 runs no test of a later wave ran or was reported. With a parked worker killed before the controller handles the end of wave a (-n 2 and 3), only test_last is reported. Changed: every other worker that waits with a test whose group has another one is sent that one, and its waiting test is reported as an error, although nothing is wrong with it.
* Note: Low: false errors, but only in the short window between a parked worker going down and pytest-xdist handling it, in a run that fails anyway. The accepted limit of architecture:76 (a running worker can still be sent the next test of its group, a group to wait with or the shutdown command) does not cover it: it says that no later wave starts, and a worker that waits is to be sent nothing. The order is fixed by fault injection, as in tests/test_parallel.py:1791. The cheapest fix should be a second test in the module test_b2 of that existing test; I did not run that edit, but the case with 2 workers is nearly the same project. 5 of 5 runs with 3.9.0, one each with 3.8.0 and the development version. Seen beside it, not against a documented rule: with --sw, waves_continue_on_failure = a and the failure in the last test of wave a, a sequential run stops before wave b, while -n 2 runs wave b (3 of 3), because the controller hears of a worker's own stop only when its session ends, after the barrier.

`src/pytest_waves/scheduler.py`, taken out:

```python
            if self._stopping:
                return  # the run ends: a test released by the shutdown command is to find no verdict
            self._current += 1
            if self._current < len(self._unfinished):
```

put in:

```python
            stopping = self._stopping
            self._current += 1
            if self._current < len(self._unfinished) and not stopping:
```

## scheduler-9: block by a wave whose name is empty does not reach the waves after the next (cause tested for truth, not for None)

* Severity: low. gap. Test: `gap-tests/test_gap_scheduler_9.py`.
* Rule: "A failed wave blocks every later wave unless it is listed in `waves_continue_on_failure`." (README.md:54); "If the previous wave was blocked, the next wave is blocked too." (docs/design/pytest-waves-concept.md:156)
* Runs: waves = "" b c d with a failure in wave "": the unchanged copy skips b, c and d with cause '' in both modes, also with the empty name in the middle, and listing "" in waves_continue_on_failure lets them run. Changed copy: b is skipped, but c and d run, in both modes.
* Note: Low because an empty wave name is a rare set-up; the effect itself would be wrong blocking. I found no sentence in the README or the design documents that forbids or mentions an empty wave name, and the settings and the marker accept one. The test ran 4 times with pytest-xdist 3.9.0 and once each with the development version and 3.8.0. Small defect of the UNCHANGED code beside this rule: an empty name cannot be the default wave. With tox.ini `waves = "" b` and `waves_default =` (empty), a test without a marker ends the run with exit code 4 and "the test has no wave marker and waves_default is not set", in both modes. The cause is that classify.py tests the default for truth (`[default] if default else []` and `if not default`). An empty value may well be meant as unset, but no document says so. Forbidding an empty name as a configuration error would settle both, but that is new behaviour for the user to decide.

`src/pytest_waves/state.py`, taken out:

```python
        if cause is not None:
```

put in:

```python
        if cause:
```
