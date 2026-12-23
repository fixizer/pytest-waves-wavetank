"""classify-1-1: every group of a checked module or class must agree on the keyword.  Belongs in test_whole.py."""
from __future__ import annotations

import pytest

BOTH = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

#: For each case the file, whose test_a is the selection, and the two tests that disagree, their group and its wave.
#: In each, test_y and test_z are in a group that has no selected test.
CASES = {
    "the group of the module in another wave": (
        """
        import pytest

        pytestmark = pytest.mark.wave_group(by="module", no_partial_selection=True)


        def test_a():
            pass


        @pytest.mark.wave("cleanup")
        def test_y():
            pass


        @pytest.mark.wave("cleanup")
        @pytest.mark.wave_group(by="module")
        def test_z():
            pass
        """,
        ("test_m.py::test_y", "test_m.py::test_z", "test_m.py", "cleanup"),
    ),
    "a group by class in the module": (
        """
        import pytest

        pytestmark = pytest.mark.wave_group(by="module", no_partial_selection=True)


        def test_a():
            pass


        class TestK:
            @pytest.mark.wave_group(by="class", no_partial_selection=True)
            def test_y(self):
                pass

            @pytest.mark.wave_group(by="class")
            def test_z(self):
                pass
        """,
        ("test_m.py::TestK::test_y", "test_m.py::TestK::test_z", "test_m.py::TestK", "main"),
    ),
    "the group of the class in another wave": (
        """
        import pytest


        @pytest.mark.wave_group(by="class", no_partial_selection=True)
        class TestK:
            def test_a(self):
                pass

            @pytest.mark.wave("cleanup")
            def test_y(self):
                pass

            @pytest.mark.wave("cleanup")
            @pytest.mark.wave_group(by="class")
            def test_z(self):
                pass
        """,
        ("test_m.py::TestK::test_y", "test_m.py::TestK::test_z", "test_m.py::TestK", "cleanup"),
    ),
}


@BOTH
@pytest.mark.parametrize("case", list(CASES))
def test_tests_of_a_group_without_a_selected_test_must_agree_on_the_keyword_where_they_are_classified(pytester, run, case):
    source, (asks, does_not, key, wave) = CASES[case]
    pytester.makeini("[pytest]\nwaves = main cleanup\nwaves_default = main\n")
    pytester.makepyfile(test_m=source)

    # test_a is the whole of its own group, which asks, so its module or its class is checked.  There all the
    # tests count for the agreement on the keyword, also those of a group that the selection leaves out whole.
    result = run("-k", "test_a")
    assert result.ret == pytest.ExitCode.USAGE_ERROR, (result.ret, result.outcomes)
    assert result.errors == [
        f"ERROR: {asks} and {does_not} are in one group, {key!r} of wave {wave!r}, "
        "but only the first has no_partial_selection=True: the tests of a group must agree on it"
    ]
    assert result.outcomes == {}
