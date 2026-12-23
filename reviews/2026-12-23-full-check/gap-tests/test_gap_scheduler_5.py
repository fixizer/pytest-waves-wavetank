"""Gap scheduler-5: a worker that goes down before any test is handed out or after the last one gets an error as well.

The four cases together also notice the changes readme-7, plugin-3-1, plugin-3-2 and plugin-3-3.
"""
import pytest

#: The controller notes the test list of a worker and a worker's going down when it handles them, and a worker can wait
#: for such a note.  So the order in which the controller handles the two is fixed, whatever the timing.
NOTES_OF_THE_CONTROLLER = """
    import os
    import pathlib
    import time

    import pytest

    WORKER = os.environ.get("PYTEST_XDIST_WORKER")
    NOTES = pathlib.Path(__file__).parent


    @pytest.hookimpl(optionalhook=True)
    def pytest_xdist_node_collection_finished(node, ids):
        NOTES.joinpath("list-of-" + node.workerinput["workerid"]).touch()


    @pytest.hookimpl(optionalhook=True)
    def pytest_testnodedown(node, error):
        NOTES.joinpath("down-" + node.workerinput["workerid"]).touch()


    def wait_for(note):
        deadline = time.monotonic() + 10
        while not NOTES.joinpath(note).exists():
            assert time.monotonic() < deadline, f"no note {note}"
            time.sleep(0.01)
"""


@pytest.mark.parametrize(
    "ends_a_worker, outcomes",
    [
        # pytest-xdist adds a worker to the scheduler only when the session of the worker has started.
        pytest.param(
            """

    if WORKER == "gw1":
        wait_for("list-of-gw0")
        os._exit(1)
            """,
            {},
            id="before its session starts",
        ),
        pytest.param(
            """

    def pytest_collection_modifyitems():
        if WORKER == "gw1":
            os._exit(1)
        wait_for("down-gw1")
            """,
            {},
            id="while it collects, before the other worker has sent its tests",
        ),
        # By now pytest-xdist has counted the tests of gw0 as collected, so without the error for gw1 the run, which
        # runs no test, would end with exit code 0.
        pytest.param(
            """

    def pytest_collection_modifyitems():
        if WORKER == "gw1":
            wait_for("list-of-gw0")
            os._exit(1)
            """,
            {},
            id="while it collects, after the other worker has sent its tests",
        ),
        # The worker that runs the only test ends with an error after it, when every test has finished.
        pytest.param(
            """

    RAN = []


    def pytest_runtest_logfinish(nodeid):
        RAN.append(nodeid)


    def pytest_sessionfinish():
        # The controller calls both hooks as well.
        if WORKER is not None and RAN:
            os._exit(1)
            """,
            {"test_a.py::test_a": "passed"},
            id="after the last test of the run",
        ),
    ],
)
def test_worker_that_goes_down_while_no_test_is_left_to_finish_gets_an_error(pytester, run, ends_a_worker, outcomes):
    pytester.makeini("[pytest]\nwaves = a\nwaves_default = a\n")
    pytester.makeconftest(NOTES_OF_THE_CONTROLLER + ends_a_worker)
    pytester.makepyfile(test_a="def test_a(): pass\n")

    result = run("-n", "2")

    # No test was running on the worker, so pytest-xdist has none to report as failed.  pytest-waves reports an error
    # for the worker, and the run fails.
    assert result.collection_errors == [result.worker_of("test_a.py::test_a") if outcomes else "gw1"]
    assert result.ret == pytest.ExitCode.TESTS_FAILED
    assert result.outcomes == outcomes
    assert len(result.workers) == 2
