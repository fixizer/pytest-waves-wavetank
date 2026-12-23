"""The plan and the stop for collection errors come at the very start of the run phase (architecture section 3)."""
from __future__ import annotations

import pytest

OPTION = "--continue-on-collection-errors"


@pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)
@pytest.mark.parametrize(
    "args, ret, line",
    [
        pytest.param(["--waves-plan", "test_ok.py"], pytest.ExitCode.OK, "wave main", id="plan"),
        pytest.param(
            ["--waves-plan", "--no-waves", "test_ok.py"], pytest.ExitCode.OK, "no plan: *", id="plan when turned off"
        ),
        pytest.param(["--waves-plan", OPTION], pytest.ExitCode.TESTS_FAILED, "wave main", id="plan with a collection error"),
        pytest.param([OPTION], pytest.ExitCode.INTERRUPTED, "*Interrupted: 1 error during collection*", id="collection error"),
    ],
)
def test_plan_and_stop_for_collection_errors_come_before_the_run_loop_of_a_conftest(pytester, run, args, ret, line):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    # pytest calls the implementation of a conftest before that of an installed plugin, unless the plugin asks
    # to be first.  This one runs the tests itself and ends the hook, so what comes after it never happens.
    pytester.makeconftest(
        """
        def pytest_runtestloop(session):
            for item, nextitem in zip(session.items, [*session.items[1:], None]):
                item.config.hook.pytest_runtest_protocol(item=item, nextitem=nextitem)
            return True
        """
    )
    pytester.makepyfile(
        test_ok="""
            import pathlib


            def test_ok():
                pathlib.Path(__file__).with_suffix(".ran").touch()
        """,
        test_broken="import module_that_does_not_exist\n",
    )

    result = run(*args)

    # Without --continue-on-collection-errors, the stop is pytest's own, which such a conftest skips: an accepted
    # limit (open item 18).
    assert result.order == []
    assert not (pytester.path / "test_ok.ran").exists()
    assert result.ret == ret
    result.stdout.fnmatch_lines([line])
