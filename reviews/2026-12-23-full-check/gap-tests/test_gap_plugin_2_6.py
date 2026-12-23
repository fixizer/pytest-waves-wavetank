"""Tests with an xfail marker that pytest reports as failed (concept section 5.1)."""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

T1, T2, T3 = "test_a.py::test_1", "test_a.py::test_2", "test_b.py::test_3"


@pytest.mark.parametrize(
    "marker, phase, args, outcome",
    [
        pytest.param("strict=True", "", [], "failed", id="unexpected pass under strict"),
        pytest.param("raises=ValueError", "call", [], "failed", id="another exception than raises"),
        pytest.param("raises=ValueError", "setup", [], "error", id="another exception than raises in setup"),
        pytest.param("raises=ValueError", "teardown", [], "xpassed, error", id="another exception than raises in teardown"),
        pytest.param("strict=False", "call", ["--runxfail"], "failed", id="runxfail"),
        # The expected failure and the unexpected pass without strict are no failures.
        pytest.param("raises=KeyError", "call", [], "xfailed", id="the exception of raises"),
        pytest.param("strict=False", "", [], "xpassed", id="unexpected pass without strict"),
    ],
)
def test_test_with_an_xfail_marker_counts_as_a_failure_when_it_is_reported_as_failed(
    pytester, run, marker, phase, args, outcome
):
    pytester.makeini("[pytest]\nwaves = a b\n")
    pytester.makepyfile(
        test_a=f"""
            import pytest

            pytestmark = [pytest.mark.wave("a"), pytest.mark.wave_group(by="module", stop_on_failure=True)]


            def reach(phase):
                if phase == {phase!r}:
                    raise KeyError(phase)


            @pytest.fixture
            def resource():
                reach("setup")
                yield
                reach("teardown")


            @pytest.mark.xfail({marker})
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

    result = run(*args)

    # What counts is the final outcome that pytest gives the test, not its marker: a failed or errored
    # test stops its group, and its wave fails and blocks the next one.
    if outcome in ("xfailed", "xpassed"):
        assert result.outcomes == {T1: outcome, T2: "passed", T3: "passed"}
        assert result.ret == pytest.ExitCode.OK
    else:
        assert result.outcomes == {T1: outcome, T2: "skipped", T3: "skipped"}
        assert result.skip_reasons == {
            T2: f"group 'test_a.py' is stopped: {T1} failed",
            T3: "wave 'b' is blocked: wave 'a' failed",
        }
        assert result.ret == pytest.ExitCode.TESTS_FAILED
