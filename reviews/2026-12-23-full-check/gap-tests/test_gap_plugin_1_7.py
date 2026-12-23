"""plugin-1-7: whole-group selection is left out only once the limit of --maxfail is reached.  Belongs in test_whole.py."""
from __future__ import annotations

import pytest

BOTH = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)


@BOTH
@pytest.mark.parametrize("errors, reached", [(1, False), (2, True)], ids=["below the limit", "at the limit"])
def test_partial_selection_is_left_to_pytest_only_when_collection_errors_reach_the_limit_of_maxfail(
    pytester, run, errors, reached
):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    # Each file fails with the same text in both workers, so pytest-xdist counts its error once (open item 18).
    bad = {f"test_bad{number}": f"import a_module_that_does_not_exist_{number}\n" for number in range(errors)}
    pytester.makepyfile(
        **bad,
        test_g="""
        import pytest

        pytestmark = pytest.mark.wave_group(by="module", no_partial_selection=True)


        def test_a():
            pass


        def test_b():
            pass
        """,
    )

    result = run("--maxfail=2", *(f"{name}.py" for name in bad), "test_g.py::test_a")

    assert result.outcomes == {}
    if reached:
        # The limit is reached: pytest ends the run for the collection errors, and no partial selection is reported.
        assert (result.ret, result.errors) == (pytest.ExitCode.INTERRUPTED, [])
    else:
        # One error is below the limit: the collection is whole, and the partial selection ends the run in place
        # of pytest's ending for the collection error (exit code 2).
        assert (result.ret, result.errors) == (
            pytest.ExitCode.USAGE_ERROR,
            [
                "ERROR: group 'test_g.py' of wave 'main' allows no partial selection (no_partial_selection=True), "
                "but the run leaves out test_g.py::test_b: select the whole group, as with: pytest test_g.py"
            ],
        )
