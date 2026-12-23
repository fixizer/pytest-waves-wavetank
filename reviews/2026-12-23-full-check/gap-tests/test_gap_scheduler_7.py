"""A test marked xfail that passes counts as a failure only if the mark is strict (concept section 5.1).

It belongs beside test_skip_and_xfail_do_not_fail_the_wave in test_failure.py and
test_skip_and_xfail_do_not_stop_the_group in test_stop.py: one project shows both rules.
"""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

T1, T2, T3 = "test_a.py::test_1", "test_a.py::test_2", "test_b.py::test_3"


@pytest.mark.parametrize("strict", [False, True])
def test_xfail_test_that_passes_counts_as_a_failure_only_if_it_is_strict(pytester, run, strict):
    pytester.makeini("[pytest]\nwaves = a b\n")
    pytester.makepyfile(
        test_a=f"""
            import pytest

            pytestmark = [pytest.mark.wave("a"), pytest.mark.wave_group(by="module", stop_on_failure=True)]


            @pytest.mark.xfail(reason="known", strict={strict})
            def test_1():
                pass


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

    if strict:
        # pytest reports the test as failed, so it stops its group, and its wave fails.
        assert result.ret == pytest.ExitCode.TESTS_FAILED
        assert result.outcomes == {T1: "failed", T2: "skipped", T3: "skipped"}
        assert result.skip_reasons == {
            T2: f"group 'test_a.py' is stopped: {T1} failed",
            T3: "wave 'b' is blocked: wave 'a' failed",
        }
    else:
        # Its outcome, xpassed, is neither failed nor error, and the run passes: nothing is skipped.
        assert result.ret == pytest.ExitCode.OK
        assert result.outcomes == {T1: "xpassed", T2: "passed", T3: "passed"}
