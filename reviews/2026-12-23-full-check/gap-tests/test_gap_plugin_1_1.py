"""Gap plugin-1-1: --max-worker-restart has no effect when waves is declared, since a worker crash ends the run."""
from __future__ import annotations

import pytest


class NoteThatAWorkerWentDown:
    """A plugin of the controller: it makes a file when pytest-xdist handles a worker that went down.

    pytest-xdist calls the hook before it decides whether a worker starts in the place of the one that went down,
    and it handles the end of a test that waits for the file only after that.
    """

    def __init__(self, path):
        self._path = path

    @pytest.hookimpl(optionalhook=True)
    def pytest_testnodedown(self):
        self._path.touch()


#: Ends the session of the worker that ran test_quick with an error, after its last test.
END_THE_WORKER_AFTER_QUICK = """
    import os

    RAN = []


    def pytest_runtest_logfinish(nodeid):
        RAN.append(nodeid)


    def pytest_sessionfinish(session):
        # The controller calls this hook as well, and it hears of every test that ends.
        if hasattr(session.config, "workerinput") and "test_2.py::test_quick" in RAN:
            os._exit(1)
"""


@pytest.mark.parametrize(
    "conftest, body, quick",
    [
        pytest.param("", "os._exit(1)", "failed", id="a test running"),
        pytest.param(END_THE_WORKER_AFTER_QUICK, "pass", "passed", id="no test running"),
    ],
)
def test_worker_crash_ends_the_run_also_when_max_worker_restart_allows_a_replacement(
    pytester, run, conftest, body, quick
):
    pytester.makeini("[pytest]\nwaves = a b\nwaves_continue_on_failure = a\n")
    pytester.makeconftest(conftest)
    pytester.makepyfile(
        test_1="""
            import pathlib
            import time

            import pytest


            @pytest.mark.wave("a")
            def test_slow():
                deadline = time.monotonic() + 10
                while not pathlib.Path(__file__).with_name("down").exists():
                    assert time.monotonic() < deadline, "the other worker has not gone down"
                    time.sleep(0.01)
        """,
        test_2=f"""
            import os

            import pytest


            @pytest.mark.wave("a")
            def test_quick():
                {body}
        """,
        test_3="""
            import pytest


            @pytest.mark.wave("b")
            def test_later():
                pass
        """,
    )

    result = run("-n", "2", "--max-worker-restart=2", plugins=[NoteThatAWorkerWentDown(pytester.path / "down")])

    # The worker of test_quick goes down while the other worker runs test_slow and waits with test_later for wave b.
    # The option would let pytest-xdist start a worker in its place.  With waves declared it has no effect: no worker
    # starts, the run ends with exit code 1, and wave b does not start, although a failure of wave a does not block it.
    assert result.workers == ["gw0", "gw1"]
    assert result.outcomes == {"test_1.py::test_slow": "passed", "test_2.py::test_quick": quick}
    assert result.ret == pytest.ExitCode.TESTS_FAILED
    down = [] if quick == "failed" else [result.worker_of("test_2.py::test_quick")]
    assert result.collection_errors == down
