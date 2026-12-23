"""Gap classify-1-2: a marker of a module or a class makes a run without settings one that pytest-waves takes part in."""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

#: Projects that lost their settings: the marker is not on a test function, and pytest-waves needs a setting for it.
LOST_SETTINGS = {
    "wave of the module": (
        """
        import pytest

        pytestmark = pytest.mark.wave("install")


        def test_one():
            pass
        """,
        ["test_it.py::test_one", "'install'"],
    ),
    "wave of the class": (
        """
        import pytest


        @pytest.mark.wave("install")
        class TestIt:
            def test_one(self):
                pass
        """,
        ["test_it.py::TestIt::test_one", "'install'"],
    ),
    "group of the module": (
        """
        import pytest

        pytestmark = pytest.mark.wave_group("database")


        def test_one():
            pass
        """,
        ["test_it.py::test_one", "waves_default"],
    ),
}


@pytest.mark.parametrize("source, message", LOST_SETTINGS.values(), ids=list(LOST_SETTINGS))
def test_marker_of_a_module_or_a_class_counts_in_a_run_without_settings(pytester, run, source, message):
    pytester.makeini("[pytest]\n")
    pytester.makepyfile(test_it=source)

    result = run()

    # The test is assigned a wave or a group by the marker above it, so the run is not left alone:
    # the missing setting is an error, and the test does not run outside its wave.
    assert result.ret == pytest.ExitCode.USAGE_ERROR
    assert result.order == []
    assert len(result.errors) == 1
    assert all(part in result.errors[0] for part in message), result.errors[0]
