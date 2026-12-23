"""The line that says why a run with collection errors stops (architecture section 3; open item 18)."""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

REASON = "pytest-waves runs no test: a test that failed to collect has no known wave"
OPTION = "--continue-on-collection-errors"


@pytest.mark.parametrize("quiet", ["-q", "-qq"])
def test_line_says_why_a_quiet_run_with_a_collection_error_stops(pytester, run, quiet):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    pytester.makepyfile(test_ok="def test_ok(): pass\n", test_broken="import module_that_does_not_exist\n")

    result = run(quiet, OPTION)

    # pytest says that it was interrupted also with -q, although the option asks it to go on.  So the line
    # that says why is there as well, once and before that.
    assert result.ret == pytest.ExitCode.INTERRUPTED
    result.stdout.fnmatch_lines(["*Interrupted: 1 error during collection*"])
    lines = result.stdout.lines
    assert lines.count(REASON) == 1
    assert lines.index(REASON) < next(number for number, line in enumerate(lines) if "Interrupted: " in line)
