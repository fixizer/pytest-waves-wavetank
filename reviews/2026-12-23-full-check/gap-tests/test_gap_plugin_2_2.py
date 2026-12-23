"""Gap plugin-2-2: the report of a worker crash in a run left alone has no attribute waves, not even with None."""
from __future__ import annotations

import pytest


class WhichReportsHaveTheAttribute:
    """A plugin of the controller: it notes for each test report whether it has the attribute waves, whatever its value."""

    def __init__(self):
        self.found = {}

    def pytest_runtest_logreport(self, report):
        self.found[report.nodeid, report.when] = "waves" in vars(report)


def test_report_of_a_worker_crash_in_a_run_that_is_left_alone_does_not_have_the_attribute(pytester, run):
    pytester.makeini("[pytest]\n")
    pytester.makepyfile(
        test_a="""
            import os


            def test_crash():
                os._exit(1)


            def test_after():
                pass
        """
    )
    attribute = WhichReportsHaveTheAttribute()

    result = run("-n", "1", plugins=[attribute])

    # pytest-xdist makes the report of the crash in the controller, with "???" as its phase.
    assert result.outcomes == {"test_a.py::test_crash": "failed", "test_a.py::test_after": "passed"}
    assert attribute.found == {
        ("test_a.py::test_crash", "setup"): False,
        ("test_a.py::test_crash", "???"): False,
        ("test_a.py::test_after", "setup"): False,
        ("test_a.py::test_after", "call"): False,
        ("test_a.py::test_after", "teardown"): False,
    }
