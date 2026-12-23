"""The final outcome of a test counts, not a failure that a plugin reruns (concept section 5.1; open item 22).

It belongs in test_failure.py.  The conftest stands in for pytest-rerunfailures, as RERUN_PLUGIN in
test_parallel.py does for its handling of a crash.
"""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

T1, T2, T3 = "test_a.py::test_1", "test_a.py::test_2", "test_b.py::test_3"

#: Stands in for pytest-rerunfailures with --reruns 1, which the tests do not install.  Like its 16.7, it takes
#: over the protocol of a test in the process that runs it, gives the failed reports of the first run the
#: outcome "rerun", and runs the test again.
RERUNS_ONCE = """
    from _pytest.runner import runtestprotocol


    def pytest_runtest_protocol(item, nextitem):
        for reruns_left in (1, 0):
            item.ihook.pytest_runtest_logstart(nodeid=item.nodeid, location=item.location)
            reports = runtestprotocol(item, log=False, nextitem=nextitem)
            rerun = reruns_left and any(report.failed for report in reports)
            for report in reports:
                if rerun and report.failed:
                    report.outcome = "rerun"
                item.ihook.pytest_runtest_logreport(report=report)
            if not rerun:
                break
        item.ihook.pytest_runtest_logfinish(nodeid=item.nodeid, location=item.location)
        return True
"""


@pytest.mark.parametrize("failures", [1, 2])
def test_failure_that_a_plugin_reruns_counts_only_if_the_rerun_fails(pytester, run, failures):
    pytester.makeini("[pytest]\nwaves = a b\n")
    pytester.makeconftest(RERUNS_ONCE)
    pytester.makepyfile(
        test_a=f"""
            import pytest

            pytestmark = [pytest.mark.wave("a"), pytest.mark.wave_group(by="module", stop_on_failure=True)]

            runs = []


            def test_1():
                runs.append(1)
                assert len(runs) > {failures}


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

    if failures == 1:
        # test_1 fails and passes on its rerun: its final outcome is passed.  Neither does it stop its group,
        # which would skip its own rerun as well, nor does its wave fail.
        assert result.ret == pytest.ExitCode.OK
        assert result.outcomes == {T1: "rerun, passed", T2: "passed", T3: "passed"}
    else:
        assert result.outcomes == {T1: "rerun, failed", T2: "skipped", T3: "skipped"}
        assert result.ret == pytest.ExitCode.TESTS_FAILED
        assert result.skip_reasons == {
            T2: f"group 'test_a.py' is stopped: {T1} failed",
            T3: "wave 'b' is blocked: wave 'a' failed",
        }
