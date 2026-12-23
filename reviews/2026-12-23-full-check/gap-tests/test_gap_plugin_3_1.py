"""A worker that goes down while it collects, before any worker has sent its test list (survivor plugin-3-1)."""
from __future__ import annotations

import pytest

#: A module with a test, collected before the module that ends the worker.
A_TEST = """
    import pytest


    @pytest.mark.wave("a")
    def test_a():
        pass
"""

#: Ends every worker that imports the module.  The controller of a parallel run imports no test module.
END_EVERY_WORKER = """
    import os

    os._exit(1)
"""

#: Ends the worker gw1.  The other one goes on with its collection only once the controller has heard that gw1 went down.
END_GW1_WHILE_THE_OTHER_COLLECTS = """
    import os
    import pathlib
    import time

    if os.environ["PYTEST_XDIST_WORKER"] == "gw1":
        os._exit(1)
    while not pathlib.Path(__file__).with_name("down").exists():
        time.sleep(0.01)
"""

#: The controller leaves the file that the other worker waits for.
NOTE_A_WORKER_THAT_WENT_DOWN = """
    import pathlib

    import pytest


    @pytest.hookimpl(optionalhook=True)
    def pytest_testnodedown(node, error):
        pathlib.Path(__file__).with_name("down").touch()
"""


@pytest.mark.parametrize(
    "source, down",
    [
        pytest.param(END_EVERY_WORKER, ["gw0", "gw1"], id="every worker"),
        pytest.param(END_GW1_WHILE_THE_OTHER_COLLECTS, ["gw1"], id="one worker while the other one collects"),
    ],
)
def test_worker_that_goes_down_while_it_collects_gets_an_error(pytester, run, source, down):
    # A failure in wave a would not block a later wave: the error is no matter of the outcome of a wave.
    pytester.makeini("[pytest]\nwaves = a\nwaves_continue_on_failure = a\n")
    pytester.makeconftest(NOTE_A_WORKER_THAT_WENT_DOWN)
    pytester.makepyfile(test_1=A_TEST, test_2=source)

    result = run("-n", "2")

    # No worker has sent its test list when the worker goes down, so the controller has no classification
    # yet and no test was running.  The worker gets an error, and the run fails.  Without the error, the run
    # would end as one that collected no test, exit code 5.  No worker starts in its place, and no test runs.
    assert sorted(result.collection_errors) == down
    assert result.ret == pytest.ExitCode.TESTS_FAILED
    assert result.outcomes == {}
    assert len(result.workers) == 2
