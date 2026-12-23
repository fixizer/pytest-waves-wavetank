"""plugin-2-5: the hooks that tell of collected tests hear nothing of the collection for the check.  Belongs in test_whole.py."""
from __future__ import annotations

import pytest

BOTH = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

#: Logs, for each process in a file of its own, what each hook of the collection is called with.
HOOKS = """
import pathlib

import pytest


def log(config, hook, nodeids):
    # A worker of the inner run has its input; the environment may name a worker of the run of this test suite.
    process = getattr(config, "workerinput", {}).get("workerid", "sequential")
    with pathlib.Path(__file__).with_name(f"hooks-{process}").open("a") as file:
        file.writelines(f"{hook} {nodeid}\\n" for nodeid in nodeids)


def pytest_collectstart(collector):
    log(collector.config, "pytest_collectstart", [collector.nodeid])


@pytest.hookimpl(wrapper=True)
def pytest_make_collect_report(collector):
    log(collector.config, "pytest_make_collect_report", [collector.nodeid])
    return (yield)


def pytest_itemcollected(item):
    log(item.config, "pytest_itemcollected", [item.nodeid])


def pytest_collection_modifyitems(config, items):
    log(config, "pytest_collection_modifyitems", [item.nodeid for item in items])


class Reports:
    # pytest_collectreport gets no config, and the controller of a parallel run gets the workers' reports as well.
    def __init__(self, config):
        self.config = config

    def pytest_collectreport(self, report):
        log(self.config, "pytest_collectreport", [report.nodeid, *(child.nodeid for child in report.result or [])])


def pytest_configure(config):
    config.pluginmanager.register(Reports(config))
"""


@BOTH
def test_hooks_that_tell_of_collected_tests_hear_nothing_of_the_collection_for_the_check(pytester, run):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    pytester.makeconftest(HOOKS)
    pytester.makepyfile(
        test_m="""
        import pytest

        pytestmark = pytest.mark.wave_group(by="module", no_partial_selection=True)


        def test_a():
            pass


        @pytest.mark.wave_group(by="class")
        class TestC:
            def test_c(self):
                pass
        """
    )

    # test_a is the whole group of the module.  The check collects TestC to know that, which starts its
    # collection and makes its report, but its test is no test of the run: no hook is told of it.
    result = run("test_m.py::test_a")
    assert result.ret == pytest.ExitCode.OK, result.errors
    assert result.outcomes == {"test_m.py::test_a": "passed"}
    for process in ["gw0", "gw1"] if run.parallel else ["sequential"]:
        lines = [line.split(" ", 1) for line in (pytester.path / f"hooks-{process}").read_text().splitlines()]
        heard = {hook: {nodeid for name, nodeid in lines if name == hook} for hook, _ in lines}
        assert "test_m.py::TestC" in heard["pytest_collectstart"] & heard["pytest_make_collect_report"], (process, heard)
        assert heard["pytest_itemcollected"] == {"test_m.py::test_a"}, (process, heard)
        assert heard["pytest_collection_modifyitems"] == {"test_m.py::test_a"}, (process, heard)
        assert "test_m.py::TestC::test_c" not in heard.get("pytest_collectreport", set()), (process, heard)
