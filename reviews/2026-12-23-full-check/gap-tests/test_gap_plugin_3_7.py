"""The plan in a quiet run (README, Usage; architecture section 3, Options)."""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)


@pytest.mark.parametrize("quiet", ["-q", "-qq"])
def test_plan_and_the_line_that_there_is_none_are_printed_in_a_quiet_run(pytester, run, quiet):
    pytester.makeini("[pytest]\nwaves = install web\nwaves_default = web\n")
    pytester.makepyfile(test_a="def test_a1(): pass")

    # The plan is what the run was asked for, so it is printed whatever the verbosity.
    result = run("--waves-plan", quiet)
    assert result.ret == pytest.ExitCode.OK
    assert result.plan == {"install": [], "web": [("test_a.py", ["test_a.py::test_a1"])]}

    result = run("--waves-plan", quiet, "--no-waves")
    assert result.ret == pytest.ExitCode.OK
    assert result.no_plan == ["no plan: pytest-waves is turned off (--no-waves)"]

    pytester.makeini("[pytest]\n")
    result = run("--waves-plan", quiet)
    assert result.ret == pytest.ExitCode.OK
    assert result.no_plan == ["no plan: this run uses none of the pytest-waves settings and markers"]
