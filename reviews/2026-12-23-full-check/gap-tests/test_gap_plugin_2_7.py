"""Reruns of a failed test in the process that runs it (concept section 5.1; open item 22)."""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

T1, T2, T3 = "test_a.py::test_1", "test_a.py::test_2", "test_b.py::test_3"

#: A conftest that stands in for pytest-rerunfailures, which the tests do not install.  Like that plugin
#: (16.7, with --reruns 1), it runs a test that failed once more in the same process, and gives the failed
#: reports of the first attempt the outcome "rerun" before it passes them on.
RERUNS_ONCE = """
    from _pytest.runner import runtestprotocol


    def pytest_runtest_protocol(item, nextitem):
        reruns = 1
        while True:
            item.ihook.pytest_runtest_logstart(nodeid=item.nodeid, location=item.location)
            reports = runtestprotocol(item, nextitem=nextitem, log=False)
            again = reruns > 0 and any(report.failed for report in reports)
            for report in reports:
                if again and report.failed:
                    report.outcome = "rerun"
                item.ihook.pytest_runtest_logreport(report=report)
            item.ihook.pytest_runtest_logfinish(nodeid=item.nodeid, location=item.location)
            if not again:
                return True
            reruns -= 1


    def pytest_report_teststatus(report):
        return ("rerun", "R", "RERUN") if report.outcome == "rerun" else None
"""


@pytest.mark.parametrize(
    "phase, failures, outcome",
    [
        ("setup", 1, "rerun, passed"),
        ("call", 1, "rerun, passed"),
        ("teardown", 1, "passed, rerun, passed"),
        ("call", 2, "rerun, failed"),
    ],
)
def test_final_outcome_of_a_test_that_is_rerun_decides_the_stop_of_its_group(
    pytester, run, phase, failures, outcome
):
    pytester.makeini("[pytest]\nwaves = a b\n")
    pytester.makeconftest(RERUNS_ONCE)
    pytester.makepyfile(
        test_a=f"""
            import pytest

            pytestmark = [pytest.mark.wave("a"), pytest.mark.wave_group(by="module", stop_on_failure=True)]

            #: The phases in which test_1 still fails, one for each failure.
            failures = [{phase!r}] * {failures}


            def reach(phase):
                if phase in failures:
                    failures.remove(phase)
                    assert False


            @pytest.fixture
            def resource():
                reach("setup")
                yield
                reach("teardown")


            def test_1(resource):
                reach("call")


            def test_2():
                pass
        """,
        test_b="""
            import pytest


            @pytest.mark.wave("b")
            def test_3():
                pass
        """,
    )

    result = run()

    # The tests that count as failures are those whose final outcome is failed or error.  A report of
    # the outcome "rerun" is neither: test_1 runs again, and only when it fails again does its group stop.
    if failures == 1:
        assert result.outcomes == {T1: outcome, T2: "passed", T3: "passed"}
        assert result.ret == pytest.ExitCode.OK
    else:
        assert result.outcomes == {T1: outcome, T2: "skipped", T3: "skipped"}
        assert result.skip_reasons == {
            T2: f"group 'test_a.py' is stopped: {T1} failed",
            T3: "wave 'b' is blocked: wave 'a' failed",
        }
        assert result.ret == pytest.ExitCode.TESTS_FAILED
