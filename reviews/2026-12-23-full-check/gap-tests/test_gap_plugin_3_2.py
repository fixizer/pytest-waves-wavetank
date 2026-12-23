"""A worker that goes down after the last test of the run has finished (survivor plugin-3-2)."""
from __future__ import annotations

import pytest

#: Ends the session of the worker that ran test_last with an error.
END_THE_WORKER_OF_LAST = """
    import os

    RAN = []


    def pytest_runtest_logfinish(nodeid):
        RAN.append(nodeid.split("::")[1])


    def pytest_sessionfinish(session):
        # The controller calls this hook as well, and it hears of every test that ends.
        if hasattr(session.config, "workerinput") and "test_last" in RAN:
            os._exit(1)
"""

FIRST = """
    import pytest


    @pytest.mark.wave("a")
    def test_first():
        pass
"""

LAST = """
    import pytest


    @pytest.mark.wave("b")
    def test_last():
        pass
"""


@pytest.mark.parametrize(
    "files, outcomes",
    [
        pytest.param({"test_2": LAST}, {"test_2.py::test_last": "passed"}, id="the only test"),
        pytest.param(
            {"test_1": FIRST, "test_2": LAST},
            {"test_1.py::test_first": "passed", "test_2.py::test_last": "passed"},
            id="the test of the last wave",
        ),
    ],
)
def test_worker_that_goes_down_after_every_test_has_finished_gets_an_error(pytester, run, files, outcomes):
    pytester.makeini("[pytest]\nwaves = a b\n")
    pytester.makeconftest(END_THE_WORKER_OF_LAST)
    pytester.makepyfile(**files)

    result = run("-n", "2")

    # A worker sends the end of its last test before it goes down, so every test of the run has finished when
    # the controller handles the worker going down.  No test was running, so the worker gets an error, and the
    # run fails, although every test passed: without the error it would end with exit code 0.
    assert result.outcomes == outcomes
    assert result.collection_errors == [result.worker_of("test_2.py::test_last")]
    assert result.ret == pytest.ExitCode.TESTS_FAILED
    assert len(result.workers) == 2
