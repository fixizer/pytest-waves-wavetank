"""--dist and the xdist_group marker have no effect (README, With pytest-xdist; concept section 6.2)."""
from __future__ import annotations

import pytest


@pytest.mark.parametrize("dist", ["loadscope", "loadfile", "loadgroup", "worksteal"])
def test_pytest_waves_distributes_the_tests_whatever_dist_and_xdist_group_say(pytester, run, dist):
    pytester.makeini("[pytest]\nwaves = a b\n")
    # The two groups of wave a are in one module and in one xdist_group; the group of wave b is in two of each.
    pytester.makepyfile(
        test_1="""
            import pytest


            @pytest.mark.wave("b")
            @pytest.mark.wave_group("shared")
            @pytest.mark.xdist_group("y")
            def test_b1():
                pass


            @pytest.mark.wave("a")
            @pytest.mark.wave_group(by="function")
            @pytest.mark.xdist_group("x")
            def test_a1():
                pass


            @pytest.mark.wave("a")
            @pytest.mark.wave_group(by="function")
            @pytest.mark.xdist_group("x")
            def test_a2():
                pass
        """,
        test_2="""
            import pytest


            @pytest.mark.wave("b")
            @pytest.mark.wave_group("shared")
            @pytest.mark.xdist_group("z")
            def test_b2():
                pass
        """,
    )
    a1, a2, b1, b2 = "test_1.py::test_a1", "test_1.py::test_a2", "test_1.py::test_b1", "test_2.py::test_b2"

    result = run("-n", "2", "--dist", dist)

    # Every test runs in its wave: a wave that pytest-waves does not start has no verdict, and its tests are errors.
    assert result.outcomes == dict.fromkeys([a1, a2, b1, b2], "passed")
    assert result.ret == pytest.ExitCode.OK
    # The groups decide which tests share a worker, not the modules and not the marker.
    assert result.worker_of(a1) != result.worker_of(a2)
    assert result.ran_together(b1, b2)
    times = result.times
    assert max(times[a1][1], times[a2][1]) <= times[b1][0]
