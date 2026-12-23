"""BUG in 322bc21 (fails on the unchanged code): two modules below a directory with "::" in its name are one group."""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)


def test_modules_below_a_directory_with_colons_in_its_name_are_groups_of_their_own(pytester, run):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    stops = "import pytest\n\npytestmark = pytest.mark.wave_group(by='module', stop_on_failure=True)\n\n\n"
    pytester.makepyfile(
        **{
            "api::v1/test_a": stops + "def test_a1():\n    assert False\n",
            "api::v1/test_b": stops + "def test_b1():\n    pass\n",
        }
    )
    a1, b1 = "api::v1/test_a.py::test_a1", "api::v1/test_b.py::test_b1"

    result = run()

    # The tests are grouped by module, and the stop of a group does not reach another group.
    assert result.outcomes == {a1: "failed", b1: "passed"}
    assert result.attributes[a1, "call"]["group"] == {"kind": "module", "key": "api::v1/test_a.py"}
    assert result.attributes[b1, "call"]["group"] == {"kind": "module", "key": "api::v1/test_b.py"}


def test_partial_selection_below_a_directory_with_colons_in_its_name_is_an_error(pytester, run):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    pytester.makepyfile(
        **{
            "api::v1/test_a": """
            import pytest

            pytestmark = pytest.mark.wave_group(by="module", no_partial_selection=True)


            def test_a1():
                pass


            def test_a2():
                pass
            """
        }
    )

    result = run("-k", "test_a1")

    assert result.ret == pytest.ExitCode.USAGE_ERROR
    assert result.order == []
