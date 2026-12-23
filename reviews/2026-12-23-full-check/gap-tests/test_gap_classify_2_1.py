"""classify-2-1: the module and every class of the selected tests are checked together.  Belongs in test_whole.py."""
from __future__ import annotations

import pytest

BOTH = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)


@BOTH
@pytest.mark.parametrize(
    "selection, key, missing",
    [
        (["test_m.py::test_x", "test_m.py::TestA"], "test_m.py", "test_m.py::test_y"),
        (["test_m.py::TestA::test_1", "test_m.py::TestB"], "test_m.py::TestA", "test_m.py::TestA::test_2"),
        (["test_m.py::TestA", "test_m.py::TestB::test_1"], "test_m.py::TestB", "test_m.py::TestB::test_2"),
    ],
    ids=["part of the module beside a whole class", "part of the first class", "part of the last class"],
)
def test_partial_selection_of_one_group_is_an_error_beside_a_group_selected_whole(pytester, run, selection, key, missing):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    pytester.makepyfile(
        test_m="""
        import pytest

        pytestmark = pytest.mark.wave_group(by="class", no_partial_selection=True)


        def test_x():
            pass


        def test_y():
            pass


        class TestA:
            def test_1(self):
                pass

            def test_2(self):
                pass


        class TestB:
            def test_1(self):
                pass

            def test_2(self):
                pass
        """
    )

    # Each group is judged by its own tests: the one selected whole does not hide the part of the other.
    result = run(*selection)
    assert result.ret == pytest.ExitCode.USAGE_ERROR, (result.ret, result.outcomes)
    assert result.errors == [
        f"ERROR: group {key!r} of wave 'main' allows no partial selection (no_partial_selection=True), "
        f"but the run leaves out {missing}: select the whole group, as with: pytest {key}"
    ]
    assert result.outcomes == {}
