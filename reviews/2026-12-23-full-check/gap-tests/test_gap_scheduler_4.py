"""An error in a blocked wave is not the cause of the block of the waves after it (README, Behavior and Reports).

It belongs beside test_test_of_a_blocked_wave_keeps_the_block_as_its_reason_when_its_group_has_stopped in
test_stop.py, whose layout it uses, or in test_failure.py.
"""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)


def test_error_in_a_blocked_wave_is_not_the_cause_of_the_later_blocks(pytester, run):
    pytester.makeini("[pytest]\nwaves = a b c\n")
    pytester.makepyfile(
        test_m0="""
            import pytest

            pytestmark = pytest.mark.wave("a")


            def test_x1():
                pass


            def test_x2():
                pass
        """,
        test_m1="""
            import pytest


            @pytest.fixture(scope="module")
            def resource():
                yield
                raise RuntimeError("teardown of the module")


            @pytest.mark.wave("a")
            def test_a1(resource):
                assert False


            @pytest.mark.wave("b")
            def test_b1():
                pass
        """,
        test_m2="""
            import pytest


            @pytest.mark.wave("c")
            def test_c1():
                pass
        """,
    )

    result = run()

    # test_a1 fails and blocks wave b.  test_b1 is skipped by the block, and the fixture of its module, which
    # test_a1 set up, is torn down in its teardown: a test of the blocked wave b has an error.  Wave b did not
    # run, so it did not fail: wave a stays the cause of the block of wave c, in the reason and in the
    # attribute.  The layout makes test_b1 come right after test_a1 in one process: in a sequential run test_a1
    # is the last test of wave a, and with -n 2 each worker first gets one group of wave a, the worker of
    # test_x1 gets test_x2 next, and the worker of test_a1, whose group has no test left, parks on test_b1.
    assert result.outcomes == {
        "test_m0.py::test_x1": "passed",
        "test_m0.py::test_x2": "passed",
        "test_m1.py::test_a1": "failed",
        "test_m1.py::test_b1": "skipped, error",
        "test_m2.py::test_c1": "skipped",
    }
    assert result.skip_reasons == {
        "test_m1.py::test_b1": "wave 'b' is blocked: wave 'a' failed",
        "test_m2.py::test_c1": "wave 'c' is blocked: wave 'a' failed",
    }
    assert result.attributes["test_m2.py::test_c1", "setup"]["skip"] == {
        "kind": "blocked",
        "cause": {"wave": "a", "group": None, "test": None},
    }
