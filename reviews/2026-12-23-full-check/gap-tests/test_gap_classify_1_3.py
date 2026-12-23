"""Gap classify-1-3: the names of the markers used for something else do not make a project one that uses pytest-waves."""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

#: Tests that have "wave" or "wave_group" among their keywords without a marker of that name.
NAMES = {
    "directory": ("wave/test_it", "def test_one():\n    pass\n", "wave/test_it.py::test_one"),
    "parametrized case": (
        "test_it",
        """
        import pytest


        @pytest.mark.parametrize("kind", ["wave_group"])
        def test_one(kind):
            pass
        """,
        "test_it.py::test_one[wave_group]",
    ),
    "attribute of the function": (
        "test_it",
        """
        def test_one():
            pass


        test_one.wave = "sine"
        """,
        "test_it.py::test_one",
    ),
}


@pytest.mark.parametrize("path, source, test", NAMES.values(), ids=list(NAMES))
def test_name_of_a_marker_used_for_something_else_leaves_the_run_alone(pytester, run, path, source, test):
    pytester.makeini("[pytest]\n")
    pytester.makepyfile(**{path: source})

    result = run()

    # The project uses no setting and no marker, so pytest-waves does nothing in it.
    assert result.errors == []
    assert result.ret == pytest.ExitCode.OK
    assert result.outcomes == {test: "passed"}
    assert set(result.attributes.values()) == {None}
