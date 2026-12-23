"""Collection errors of a run that has no test to run (open item 18)."""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

REASON = "pytest-waves runs no test: a test that failed to collect has no known wave"
OPTION = "--continue-on-collection-errors"


@pytest.mark.parametrize("option", [[], [OPTION]], ids=["without the option", "with it"])
@pytest.mark.parametrize(
    "selection",
    [
        pytest.param(["test_setup_broken.py"], id="no test collected"),
        pytest.param(["-k", "no_test_has_this_name"], id="every test deselected"),
    ],
)
def test_collection_error_stops_a_run_that_has_no_test_to_run(pytester, run, selection, option):
    pytester.makeini("[pytest]\nwaves = setup deploy\n")
    pytester.makepyfile(
        test_setup_broken="""
            import pytest

            pytestmark = pytest.mark.wave("setup")

            import module_that_does_not_exist
        """,
        test_deploy="""
            import pytest


            @pytest.mark.wave("deploy")
            def test_deploy():
                pass
        """,
    )

    result = run(*selection, *option)

    # The run ends as one that has collected tests: as pytest ends it without the option, and with the line
    # that says why wherever pytest-waves stops it.  Left to go on, it would end with exit code 1.
    assert result.ret == pytest.ExitCode.INTERRUPTED
    result.stdout.fnmatch_lines(["*Interrupted: 1 error during collection*"])
    assert result.collection_errors == ["test_setup_broken.py"]
    assert (REASON in result.stdout.lines) is (run.parallel or bool(option))
