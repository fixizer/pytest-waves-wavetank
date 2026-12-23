"""Gap variant-A: pytest-waves reports no error for a worker that goes down in a run that it leaves alone."""
from __future__ import annotations

import pytest

#: Ends the session of the first worker with an error, after its last test.
END_THE_FIRST_WORKER_AFTER_ITS_TESTS = """
    import os


    def pytest_sessionfinish(session):
        if getattr(session.config, "workerinput", {}).get("workerid") == "gw0":
            os._exit(1)
"""


@pytest.mark.parametrize(
    "conftest, body, outcome, ret",
    [
        pytest.param("", "os._exit(1)", "failed", pytest.ExitCode.TESTS_FAILED, id="a test running"),
        pytest.param(END_THE_FIRST_WORKER_AFTER_ITS_TESTS, "pass", "passed", pytest.ExitCode.OK, id="no test running"),
    ],
)
def test_worker_that_goes_down_in_a_run_that_is_left_alone_gets_no_error(pytester, run, conftest, body, outcome, ret):
    pytester.makeini("[pytest]\n")
    pytester.makeconftest(conftest)
    pytester.makepyfile(
        test_1=f"""
            import os


            def test_1():
                {body}
        """,
        test_2="""
            def test_2():
                pass
        """,
    )

    result = run("-n", "2")

    # pytest-xdist handles the worker alone: it reports the test that was running as failed, and a worker that goes
    # down with no test running on it is no failure.  The error for such a worker is that of a run in waves.
    assert result.collection_errors == []
    assert result.outcomes == {"test_1.py::test_1": outcome, "test_2.py::test_2": "passed"}
    assert result.ret == ret
