"""A worker that goes down before it has told the controller that it started (survivor plugin-3-3)."""
from __future__ import annotations

import os

import pytest

#: Ends every worker in its configuration.
IN_ITS_CONFIGURATION = """
    import os


    def pytest_configure(config):
        if hasattr(config, "workerinput"):
            os._exit(1)
"""

#: Ends every worker when it imports the conftest file, which the controller, the process TEST_PROCESS, imports as well.
IN_THE_IMPORT_OF_A_CONFTEST = """
    import os

    if os.getpid() != TEST_PROCESS:
        os._exit(1)
"""

#: Ends the worker gw1 in its configuration, once the controller is handling the test list of gw0.
AFTER_THE_TEST_LIST_OF_THE_OTHER = """
    import os
    import pathlib
    import time

    import pytest

    LISTED = pathlib.Path(__file__).with_name("listed")


    def pytest_configure(config):
        if hasattr(config, "workerinput") and config.workerinput["workerid"] == "gw1":
            while not LISTED.exists():
                time.sleep(0.01)
            os._exit(1)


    @pytest.hookimpl(optionalhook=True)
    def pytest_xdist_node_collection_finished(node, ids):
        LISTED.touch()
"""


@pytest.mark.parametrize(
    "conftest, down",
    [
        pytest.param(IN_ITS_CONFIGURATION, ["gw0", "gw1"], id="in its configuration"),
        pytest.param(IN_THE_IMPORT_OF_A_CONFTEST, ["gw0", "gw1"], id="in the import of a conftest file"),
        pytest.param(AFTER_THE_TEST_LIST_OF_THE_OTHER, ["gw1"], id="after the other one has sent its test list"),
    ],
)
def test_worker_that_goes_down_before_it_has_started_gets_an_error(pytester, run, conftest, down):
    pytester.makeini("[pytest]\nwaves = a\n")
    pytester.makeconftest(conftest.replace("TEST_PROCESS", str(os.getpid())))
    pytester.makepyfile(
        test_1="""
            import pytest


            @pytest.mark.wave("a")
            def test_a():
                pass
        """
    )

    result = run("-n", "2")

    # pytest-xdist gives a worker to the scheduler only once the worker has said that it started, at the start
    # of its session, so the scheduler does not know the worker that goes down here.  No test was running, so the
    # worker gets an error, and the run fails.  Without the error, the run would run no test and end with exit
    # code 5, or, when the other worker has sent its test list, with exit code 0.
    assert sorted(result.collection_errors) == down
    assert result.ret == pytest.ExitCode.TESTS_FAILED
    assert result.outcomes == {}
    assert len(result.workers) == 2
