"""The plan asked for where there is none, with a collection error (architecture section 3, Options; open item 5)."""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

NOTICES = {
    "turned off": "no plan: pytest-waves is turned off (--no-waves)",
    "left alone": "no plan: this run uses none of the pytest-waves settings and markers",
}


@pytest.mark.parametrize("case", ["turned off", "left alone"])
def test_collection_error_stops_the_run_in_place_of_the_line_that_there_is_no_plan(pytester, run, case):
    if case == "turned off":
        pytester.makeini("[pytest]\nwaves = web\nwaves_default = web\n")
        args = ["--waves-plan", "--no-waves"]
    else:
        pytester.makeini("[pytest]\n")
        args = ["--waves-plan"]
    pytester.makepyfile(test_ok="def test_ok(): pass", test_broken="import nothing_here")

    result = run(*args)

    # Nothing is printed, and pytest stops the run as it does without --waves-plan.
    assert result.no_plan == []
    assert result.ret == pytest.ExitCode.INTERRUPTED
    result.stdout.fnmatch_lines(["*Interrupted: 1 error during collection*"])

    # With the option, pytest does not stop the run, and the line says why there is no plan.
    result = run(*args, "--continue-on-collection-errors")
    assert result.no_plan == [NOTICES[case]]
    assert result.ret == pytest.ExitCode.TESTS_FAILED
    assert result.order == []
