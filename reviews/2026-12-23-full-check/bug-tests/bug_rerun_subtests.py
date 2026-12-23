"""Reproduction for the unchanged code: a failed subtest stops the group, and the rerun of its own test is skipped.

Needs the real pytest-rerunfailures (ext/pytest_rerunfailures.py, 16.7) on the PYTHONPATH of the outer
run, beside the copy of pytest_waves: pytest-xdist gives its workers the sys.path of the start.
"""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)


def test_test_that_always_fails_is_reported_as_failed_after_its_rerun(pytester, run):
    pytester.makeini("[pytest]\nwaves = a\nwaves_default = a\n")
    pytester.makepyfile(
        test_a="""
            import pytest

            pytestmark = pytest.mark.wave_group(by="module", stop_on_failure=True)


            def test_1(subtests):
                with subtests.test("one"):
                    assert False
        """
    )

    result = run("-p", "pytest_rerunfailures", "--reruns", "1")

    assert result.outcomes == {"test_a.py::test_1": "failed, rerun, failed, failed"}
    assert result.ret == pytest.ExitCode.TESTS_FAILED
