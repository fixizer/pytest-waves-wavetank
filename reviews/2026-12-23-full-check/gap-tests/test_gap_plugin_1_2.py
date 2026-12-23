"""Gap plugin-1-2: with --no-waves, pytest-xdist replaces a crashed worker also in a project that declares waves."""
from __future__ import annotations

import pytest


@pytest.mark.parametrize("limit", [[], ["--max-worker-restart=1"]], ids=["no limit given", "limit given"])
def test_run_that_is_turned_off_keeps_pytest_xdist_replacing_crashed_workers(pytester, run, limit):
    pytester.makeini("[pytest]\nwaves = a b\n")
    pytester.makepyfile(
        test_a="""
            import os

            import pytest


            @pytest.mark.wave("a")
            def test_crash():
                os._exit(1)


            @pytest.mark.wave("a")
            def test_after():
                pass


            @pytest.mark.wave("b")
            def test_later():
                pass
        """
    )

    result = run("-n", "1", "--no-waves", *limit)

    # pytest-xdist reports the test as failed and starts a worker in place of the one that crashed, and that
    # worker runs the remaining tests.  Only a run that pytest-waves takes part in ends at a worker crash.
    assert result.workers == ["gw0", "gw1"]
    assert result.outcomes == {
        "test_a.py::test_crash": "failed",
        "test_a.py::test_after": "passed",
        "test_a.py::test_later": "passed",
    }
    assert result.ret == pytest.ExitCode.TESTS_FAILED
