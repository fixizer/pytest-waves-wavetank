"""A block reaches every later wave whatever the name of the failed wave, also an empty one (README, Behavior).

It belongs in test_failure.py.  No document forbids an empty name, and the settings and the marker accept it.
"""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)


def test_failed_wave_with_an_empty_name_blocks_every_later_wave(pytester, run):
    pytester.makeini('[pytest]\nwaves = "" b c\n')
    pytester.makepyfile(
        test_a="""
            import pytest


            @pytest.mark.wave("")
            def test_1():
                assert False


            @pytest.mark.wave("b")
            def test_2():
                pass


            @pytest.mark.wave("c")
            def test_3():
                pass
        """
    )

    result = run()

    assert result.ret == pytest.ExitCode.TESTS_FAILED
    assert result.outcomes == {
        "test_a.py::test_1": "failed",
        "test_a.py::test_2": "skipped",
        "test_a.py::test_3": "skipped",
    }
    assert result.skip_reasons == {
        "test_a.py::test_2": "wave 'b' is blocked: wave '' failed",
        "test_a.py::test_3": "wave 'c' is blocked: wave '' failed",
    }
